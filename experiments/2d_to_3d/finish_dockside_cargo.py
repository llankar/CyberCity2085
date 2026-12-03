"""Weather Dockside Terminal cargo surfaces and space the barge loads."""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageOps

from glb_document import Glb


def finish_cargo_surfaces(model):
    doc = model.doc
    materials = doc["materials"]
    steel = next(material["pbrMetallicRoughness"] for material in materials
                 if material["name"] == "Wall269 worn steel PBR")
    source_texture = doc["textures"][steel["baseColorTexture"]["index"]]
    source_image = doc["images"][source_texture["source"]]
    view = doc["bufferViews"][source_image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
        wear = ImageOps.autocontrast(image.convert("L"), cutoff=2)
    wear.thumbnail((512, 512), Image.Resampling.LANCZOS)
    encoded = BytesIO()
    wear.point(lambda value: round(150 + value * 105 / 255)).convert("RGB").save(encoded, "PNG")

    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    doc["images"].append({"name": "Dockside painted steel wear", "mimeType": "image/png",
                          "bufferView": len(doc["bufferViews"])})
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getvalue())
    texture = len(doc["textures"])
    doc["textures"].append({**source_texture, "source": len(doc["images"]) - 1})

    finishes = {}
    reviewed = set()
    for node in doc["nodes"]:
        name = node["name"]
        crane = name.startswith("Dockside loading crane")
        if not crane and not name.startswith("Warehouse shipping container"):
            continue
        mesh_id = node["mesh"]
        if mesh_id in reviewed:
            continue
        reviewed.add(mesh_id)
        for primitive in doc["meshes"][mesh_id]["primitives"]:
            index = primitive["material"]
            material = materials[index]
            if not crane and not material["name"].startswith("Dockside container "):
                continue
            if "TEXCOORD_0" not in primitive["attributes"]:
                raise ValueError(f"No UVs for {name}")
            if index not in finishes:
                finish = deepcopy(material)
                finish["name"] += " weathered"
                pbr = finish["pbrMetallicRoughness"]
                pbr["baseColorTexture"] = {"index": texture}
                pbr["metallicRoughnessTexture"] = steel["metallicRoughnessTexture"].copy()
                pbr["roughnessFactor"] = 1.0
                finishes[index] = len(materials)
                materials.append(finish)
            primitive["material"] = finishes[index]
    if len(finishes) != 5:
        raise ValueError(f"Expected two crane and three container materials, found {len(finishes)}")
    for material in materials:
        if material["name"] in {"Weathered cargo deckhouse", "Cargo hold anti-slip steel"}:
            pbr = material["pbrMetallicRoughness"]
            pbr["baseColorTexture"] = {"index": texture}
            pbr["metallicRoughnessTexture"] = steel["metallicRoughnessTexture"].copy()
    return len(reviewed)


def separate_barge_loads(model):
    nodes = model.doc["nodes"]
    vessels = [node for node in nodes if node["name"].endswith("moored cargo vessel")]
    if len(vessels) != 2:
        raise ValueError("Expected the north and south cargo vessels")
    for vessel in vessels:
        loads = [nodes[i] for i in vessel["children"] if nodes[i]["name"].startswith("Warehouse shipping container")]
        if len(loads) != 3 or any(load["scale"][0] != 1 for load in loads):
            raise ValueError(f"Unexpected deck loads on {vessel['name']}")
        for load in loads:
            # The 1.42 m shells overlap at the authored 1.22 m spacing.
            # Keep their anchors and height while allowing a gap on each deck.
            load["scale"][0] = 0.81


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.output.exists():
        parser.error("Choose a new candidate path on E:")
    model = Glb(args.source)
    count = finish_cargo_surfaces(model)
    separate_barge_loads(model)
    model.save(args.output)
    print(f"Reviewed {count} crane and container meshes")
