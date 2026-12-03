"""Separate corporate PSI armor silhouettes from the shared commander chassis."""
import argparse
import io
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def refine_psi_armor(actor):
    primitive = actor.doc["meshes"][0]["primitives"][0]
    attributes = primitive["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    # A tapered upper profile leaves the feet, stance and weapon grips in place.
    height = float(position[:, 1].max())
    band = np.clip((position[:, 1] / height - .64) / .36, 0, 1)
    scale = 1 - .18 * band**2 * (3 - 2*band)
    slope = -.18 * 6 * band * (1 - band) / (.36 * height)
    normal[:, 0] /= scale
    normal[:, 1] -= normal[:, 0] * position[:, 0] * slope
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    position[:, 0] *= scale
    for name, data in (("POSITION", position), ("NORMAL", normal)):
        index = actor.add_floats(data.ravel(), len(data), "VEC3")
        attributes[name] = index
        if name == "POSITION":
            actor.doc["accessors"][index].update(min=data.min(0).tolist(), max=data.max(0).tolist())

    view = actor.doc["bufferViews"][actor.doc["images"][0]["bufferView"]]
    start = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(actor.bin[start:start + view["byteLength"]])).convert("RGBA")
    pixels = np.array(image)
    rgb = pixels[:, :, :3].astype(np.float32)
    # Preserve the highlights and painted wear while shifting the plating to violet.
    brightness = rgb @ np.array([.2126, .7152, .0722], dtype=np.float32)
    violet = brightness[:, :, None] * [1.32, .62, 1.57]
    pixels[:, :, :3] = np.round(np.clip(.23 * rgb + .77 * violet, 0, 255)).astype(np.uint8)
    encoded = io.BytesIO()
    Image.fromarray(pixels).save(encoded, format="PNG")
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view.update(byteOffset=len(actor.bin), byteLength=len(encoded.getbuffer()))
    actor.bin.extend(encoded.getbuffer())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    actor = Glb(args.source)
    refine_psi_armor(actor)
    actor.save(args.output)
