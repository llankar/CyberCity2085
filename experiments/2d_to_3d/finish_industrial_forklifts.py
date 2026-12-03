"""Apply the industrial maps' existing steel textures to their forklifts."""
import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb


def finish_forklifts(model):
    materials = model.doc["materials"]
    steel = next(material for material in materials if material["name"] == "Wall269 worn steel PBR")
    nodes = [node for node in model.doc["nodes"] if "mesh" in node]
    parts = [node for node in nodes if "forklift" in node["name"].lower()]
    mesh_ids = {node["mesh"] for node in parts}
    if not mesh_ids or any(node["mesh"] in mesh_ids for node in nodes if node not in parts):
        raise ValueError("Expected meshes used exclusively by forklifts")
    finishes = {}
    for node in parts:
        part = node["name"].split(" ", 1)[1]
        if part.split(".")[0] in {"wheel", "seat back", "seat cushion"}:
            continue
        paint = part.startswith(("counterweight", "wheel hub"))
        for primitive in model.doc["meshes"][node["mesh"]]["primitives"]:
            if "TEXCOORD_0" not in primitive["attributes"]:
                raise ValueError(f"No UVs for {node['name']}")
            finish = finishes.get(paint)
            if finish is None:
                material = deepcopy(steel)
                material["name"] = "Forklift worn safety paint" if paint else "Forklift worn frame steel"
                pbr = material["pbrMetallicRoughness"]
                pbr["baseColorFactor"] = [0.61, 0.66, 0.69, 1.0]
                if paint:
                    original = materials[primitive["material"]]["pbrMetallicRoughness"]["baseColorFactor"]
                    pbr.pop("baseColorTexture")
                    pbr["baseColorFactor"] = [0.8 * channel for channel in original[:3]] + [original[3]]
                pbr["metallicFactor"] = 0.25 if paint else 0.65
                finish = finishes[paint] = len(materials)
                materials.append(material)
            primitive["material"] = finish
    return len(mesh_ids)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.output.exists():
        parser.error("Choose a new candidate path on E:")
    model = Glb(args.source)
    count = finish_forklifts(model)
    model.save(args.output)
    print(f"Reviewed {count} forklift meshes")
