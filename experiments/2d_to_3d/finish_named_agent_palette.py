"""Align Longshot and Oracle's clothing colors with their operative portraits."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb

PROFILES = {
    "agent_diverse_04_trench_sniper": ((-1, 0.4, 0.6), (1.22, 0.74, 1.24)),
    "agent_psi": ((0.15, -1, 0.85), (1.04, 1.03, 0.76)),
}


def finish(actor: Glb, profile: str) -> None:
    weight, cloth_tint = PROFILES[profile]
    doc = actor.doc
    material, = doc["materials"]
    texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][texture]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset", 0)
    with Image.open(BytesIO(actor.bin[offset:offset + view["byteLength"]])) as source:
        pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    mask = np.clip((rgb @ np.array(weight) - 13) / 42, 0, 1)
    # Keep bright optics and skin outside the cloth grade.
    mask *= np.clip((212 - luminance) / 55, 0, 1)
    tint = luminance[..., None] * np.array(cloth_tint)
    corrected = rgb + 0.84 * mask[..., None] * (tint - rgb)
    pixels[..., :3] = np.rint(np.clip(corrected, 0, 255)).astype(np.uint8)
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view.update(byteOffset=len(actor.bin), byteLength=encoded.tell())
    actor.bin.extend(encoded.getvalue())
    image["mimeType"] = "image/png"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate candidate path")
    model = Glb(args.source)
    finish(model, args.source.stem)
    model.save(args.output)
