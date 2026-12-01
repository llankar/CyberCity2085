"""Regrade the playable heavy suit's amber plates for tactical visibility."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def finish(source, output):
    model = Glb(source)
    material, = model.doc["materials"]
    pbr = material["pbrMetallicRoughness"]
    texture = model.doc["textures"][pbr["baseColorTexture"]["index"]]
    image = model.doc["images"][texture["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as original:
        pixels = np.array(original.convert("RGBA"))

    rgb = pixels[:, :, :3].astype(np.float32) / 255.0
    red, green, blue = np.moveaxis(rgb, -1, 0)
    # Feather the color selection to preserve chipped edges and painted wear.
    amber = np.clip((red - green - .035) * 7, 0, 1)
    amber *= np.clip((green - blue - .045) * 7, 0, 1)
    graded = np.clip(rgb * [1.32, 1.09, .90], 0, 1)
    pixels[:, :, :3] = np.rint(255 * (rgb + (graded - rgb) * amber[:, :, None]))
    encoded = BytesIO()
    Image.fromarray(pixels).save(encoded, "PNG")
    data = encoded.getvalue()
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view["byteOffset"] = len(model.bin)
    view["byteLength"] = len(data)
    model.bin.extend(data)
    pbr["metallicFactor"] = .55
    model.save(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    finish(args.source, args.output)
