"""Regrade the reconstructed Convoy Crossing trucks' baked paint."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops

from finish_biological_albedo import olive_fabric_mask
from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


PROFILES = {
    "canvas truck": (.83, (.95, 1.08, .93)),
    "tanker": (.79, (1.15, .97, .80)),
    "cargo truck": (.84, (.84, .99, 1.15)),
    "stripped truck": (.86, (1.10, .95, .82)),
}


def grade_paint(image, profile):
    gamma, gains = profile
    rgb = image.convert("RGB")
    tables = [min(255, round(255 * (value / 255) ** gamma * gain))
              for gain in gains for value in range(256)]
    # Retain blue windows, dark tires, and neutral steel in the original atlas.
    mask = olive_fabric_mask(rgb)
    _, _, value = rgb.convert("HSV").split()
    midtones = value.point([round(255 * max(0, min(1, (v - 28) / 45))) for v in range(256)])
    result = Image.composite(rgb.point(tables), rgb, ImageChops.multiply(mask, midtones))
    if "A" in image.getbands() and image.getchannel("A").getextrema() != (255, 255):
        result.putalpha(image.getchannel("A"))
    return result


def finish_trucks(model):
    doc = model.doc
    result = {}
    for kind, profile in PROFILES.items():
        materials = {part["material"]
                     for node in doc["nodes"] if node.get("name", "").split(".")[0] == f"Convoy reconstructed {kind}"
                     for part in doc["meshes"][node["mesh"]]["primitives"]
                     if doc["materials"][part["material"]]["name"].startswith("Material_0")}
        material, = materials
        texture = doc["materials"][material]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        source = doc["textures"][texture]["source"]
        view = doc["bufferViews"][doc["images"][source]["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
            graded = grade_paint(image, profile)
        store_image(model, graded, f"Convoy {kind} graded paint", replace_index=source)
        result[kind] = source
    if len(set(result.values())) != len(PROFILES):
        raise ValueError("Convoy truck variants must use distinct paint atlases")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "wasteland_outdoor_11_convoy_crossing" or args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose Convoy Crossing and a new export path on E:")
    glb = Glb(args.source)
    print(finish_trucks(glb))
    glb.save(args.output)
