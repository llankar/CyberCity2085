"""Regrade the Hive Scarred atlas while retaining the skinned mesh and clips."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from compact_glb import compact
from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


def grade_atlas(source):
    pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    luminance = rgb @ np.array([.2126, .7152, .0722])
    # Keep the worn highlights on the skin and pull the dark ochre fabric
    # towards the desaturated green found in the original illustration.
    warmth = rgb[..., 0] - rgb[..., 1]
    cloth = np.clip((115 - luminance) / 75, 0, 1) * np.clip((26 - warmth) / 18, 0, 1)
    skin = np.clip((luminance - 50) / 90, 0, 1) * np.clip((warmth - 8) / 22, 0, 1)
    rgb = rgb * (1 - .60 * cloth[..., None]) + luminance[..., None] * cloth[..., None] * [.10, .50, .20]
    rgb = rgb * (1 + skin[..., None] * np.array([-.16, -.07, .08]))
    pixels[..., :3] = np.rint(rgb.clip(0, 255)).astype(np.uint8)
    return Image.fromarray(pixels)


def temper_skin_highlights(source):
    pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    red, green, blue = rgb.transpose(2, 0, 1)
    # Keep bright scar ridges visible but lower the large beige fields around
    # them. The dark olive cloth and any saturated highlights stay in place.
    warmth = np.clip((red - blue - 9) / 26, 0, 1)
    light = np.clip((green - 80) / 55, 0, 1) * np.clip((247 - green) / 37, 0, 1)
    weight = (warmth * light)[..., None]
    rgb *= 1 - weight * np.array([.25, .20, .15])
    pixels[..., :3] = np.rint(rgb).astype(np.uint8)
    return Image.fromarray(pixels)


def finish(source, output, *, skin_highlights=False):
    model = Glb(source)
    doc = model.doc
    material, = doc["materials"]
    texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image_index = doc["textures"][texture]["source"]
    view = doc["bufferViews"][doc["images"][image_index]["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
        graded = temper_skin_highlights(image) if skin_highlights else grade_atlas(image)
    store_image(model, graded, "Hive Scarred worn skin and fabric", replace_index=image_index)
    model.save(output)
    packed, _ = compact(output.read_bytes())
    output.write_bytes(packed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--skin-highlights", action="store_true")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new candidate output path")
    finish(args.source, args.output, skin_highlights=args.skin_highlights)
