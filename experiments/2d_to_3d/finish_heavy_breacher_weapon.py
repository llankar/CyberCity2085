"""Separate Heavy Breacher's weapon finish from his cold olive clothing."""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from PIL import Image

from finish_biological_albedo import dark_fabric_mask
from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


def grade_weapon(image):
    base = image.convert("RGB")
    ramps = [min(255, round(255 * (value / 255) ** .68 * gain))
             for gain in (1.14, 1.02, .87) for value in range(256)]
    return Image.composite(base.point(ramps), base, dark_fabric_mask(base))


def finish_weapon(model):
    doc = model.doc
    node, = [node for node in doc["nodes"] if node.get("name") == "HeavyBreacherWeapon"]
    weapon, = doc["meshes"][node["mesh"]]["primitives"]
    material = deepcopy(doc["materials"][weapon["material"]])
    pbr = material["pbrMetallicRoughness"]
    texture = deepcopy(doc["textures"][pbr["baseColorTexture"]["index"]])
    image = doc["images"][texture["source"]]
    source = doc["bufferViews"][image["bufferView"]]
    start = source.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + source["byteLength"]])) as image:
        graded = grade_weapon(image)
    texture["source"] = store_image(model, graded, "Heavy Breacher worn weapon steel")
    pbr.update(baseColorTexture={"index": len(doc["textures"])}, roughnessFactor=.78, metallicFactor=.25)
    doc["textures"].append(texture)
    material["name"] = "Heavy Breacher worn weapon steel"
    weapon["material"] = len(doc["materials"])
    doc["materials"].append(material)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "agent_diverse_16_heavy_breacher" or args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose the Heavy Breacher GLB and a new export path on E:")
    glb = Glb(args.source)
    finish_weapon(glb)
    glb.save(args.output)
