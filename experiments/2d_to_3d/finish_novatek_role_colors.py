"""Separate Novatek's heavy armour and PSI robes in the tactical palette."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def finish(model: Glb, role: str) -> None:
    material, = model.doc["materials"]
    texture = model.doc["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    image = model.doc["images"][texture["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[offset:offset + view["byteLength"]])) as source:
        pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    red, green, blue = rgb.transpose(2, 0, 1)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    if role == "heavy":
        mask = np.clip((green - red + 8) / 42, 0, 1)
        tint = [1.50, 0.95, 0.52]
    else:
        mask = np.clip((46 - (rgb.max(2) - rgb.min(2))) / 38, 0, 1)
        tint = [1.24, 0.65, 1.37]
    # Protect dark seams and the brightest highlights.
    mask *= np.clip((luminance - 24) / 55, 0, 1) * np.clip((236 - luminance) / 48, 0, 1)
    rgb += mask[..., None] * (luminance[..., None] * np.array(tint) - rgb)
    pixels[..., :3] = np.rint(np.clip(rgb, 0, 255)).astype(np.uint8)
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view.update(byteOffset=len(model.bin), byteLength=encoded.tell())
    model.bin.extend(encoded.getvalue())
    image["mimeType"] = "image/png"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    role = args.source.stem.removeprefix("enemy_novatek_hybrid_")
    if role not in {"heavy", "psi"} or args.source.resolve() == args.output.resolve():
        parser.error("Use a Novatek heavy or PSI input and a separate output")
    model = Glb(args.source)
    finish(model, role)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
