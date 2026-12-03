"""Regrade the Hooded Psion's atlas toward its charcoal and cyan concept art."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def finish(actor: Glb) -> None:
    doc = actor.doc
    material, = doc["materials"]
    texture = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][texture]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset", 0)
    with Image.open(BytesIO(actor.bin[offset:offset + view["byteLength"]])) as source:
        pixels = np.array(source.convert("RGBA"))
    rgb = pixels[..., :3].astype(np.float32)
    red, green, blue = rgb.transpose(2, 0, 1)
    cyan = np.clip((np.minimum(green, blue) - red - 12) / 42, 0, 1)
    # Leave existing cyan accents brighter than the cloth and its baked highlights.
    rgb *= (0.66 + 0.41 * cyan[..., None])
    pixels[..., :3] = np.rint(np.clip(rgb, 0, 255)).astype(np.uint8)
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
    model = Glb(args.source)
    finish(model)
    model.save(args.output)
