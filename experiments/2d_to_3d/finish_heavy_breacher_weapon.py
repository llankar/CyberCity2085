"""Separate carried weapon finishes from their original clothing atlases."""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops

from finish_biological_albedo import dark_fabric_mask
from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


WEAPONS = {
    "agent_diverse_16_heavy_breacher": ("HeavyBreacherWeapon", "Heavy Breacher worn weapon steel", (1.14, 1.02, .87)),
    "agent_diverse_11_rail_sniper": ("RailSniperRifle", "Rail Sniper blue steel", (.73, .98, 1.20)),
}


def grade_weapon(image, gains=(1.14, 1.02, .87), *, include_midtones=False):
    base = image.convert("RGB")
    ramps = [min(255, round(255 * (value / 255) ** .68 * gain))
             for gain in gains for value in range(256)]
    mask = dark_fabric_mask(base)
    if include_midtones:
        _, saturation, value = base.convert("HSV").split()
        neutral = saturation.point([round(255 * min(1, max(0, (90 - s) / 55))) for s in range(256)])
        midtones = value.point([round(255 * max(0, min(1, (v - 24) / 35, (225 - v) / 47))) for v in range(256)])
        mask = ImageChops.multiply(neutral, midtones)
    return Image.composite(base.point(ramps), base, mask)


def finish_weapon(model, key="agent_diverse_16_heavy_breacher"):
    node_name, material_name, gains = WEAPONS[key]
    doc = model.doc
    node, = [node for node in doc["nodes"] if node.get("name") == node_name]
    weapon, = doc["meshes"][node["mesh"]]["primitives"]
    material = deepcopy(doc["materials"][weapon["material"]])
    pbr = material["pbrMetallicRoughness"]
    texture = deepcopy(doc["textures"][pbr["baseColorTexture"]["index"]])
    image = doc["images"][texture["source"]]
    source = doc["bufferViews"][image["bufferView"]]
    start = source.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + source["byteLength"]])) as image:
        graded = grade_weapon(image, gains, include_midtones=node_name == "RailSniperRifle")
    texture["source"] = store_image(model, graded, material_name)
    pbr.update(baseColorTexture={"index": len(doc["textures"])}, roughnessFactor=.78, metallicFactor=.25)
    doc["textures"].append(texture)
    material["name"] = material_name
    weapon["material"] = len(doc["materials"])
    doc["materials"].append(material)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem not in WEAPONS or args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose a supported weapon GLB and a new export path on E:")
    glb = Glb(args.source)
    finish_weapon(glb, args.source.stem)
    glb.save(args.output)
