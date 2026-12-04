"""Regrade Titan's baked yellow shell while preserving wear and recesses."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def finish(model: Glb) -> None:
    armor = model.doc["materials"][0]["pbrMetallicRoughness"]
    texture = model.doc["textures"][armor["baseColorTexture"]["index"]]
    image = model.doc["images"][texture["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    r, g, b = rgb.transpose(2, 0, 1)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
    mask = np.clip((np.minimum(r, g) - b - 12) / 65, 0, 1)
    steel = luminance[..., None] * np.array([0.73, 0.80, 0.93], dtype=np.float32)
    rgb += mask[..., None] * (steel - rgb)
    pixels[..., :3] = np.rint(np.clip(rgb, 0, 255)).astype(np.uint8)
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view.update(byteOffset=len(model.bin), byteLength=encoded.tell())
    model.bin.extend(encoded.getvalue())
    image["mimeType"] = "image/png"
    armor["baseColorFactor"] = [0.27, 0.29, 0.35, 1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate candidate path")
    model = Glb(args.source)
    finish(model)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
