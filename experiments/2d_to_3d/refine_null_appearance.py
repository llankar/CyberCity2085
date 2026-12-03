"""Refine Null's hood profile and coat palette on the existing skinned mesh."""
import argparse
import io
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb


def refine(actor):
    primitive = actor.doc["meshes"][0]["primitives"][0]
    attributes = primitive["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    # Flare along the upper hood while leaving the neckline and shoulders attached.
    t = np.clip((position[:, 1] - 1.49) / 0.31, 0, 1)
    scale = 1 + .34 * t**2 * (3 - 2*t)
    slope = .34 * 6 * t * (1 - t) / .31
    normal[:, 0] /= scale
    normal[:, 1] -= normal[:, 0] * position[:, 0] * slope
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    position[:, 0] *= scale
    for name, data in (("POSITION", position), ("NORMAL", normal)):
        index = actor.add_floats(data.ravel(), len(data), "VEC3")
        attributes[name] = index
        if name == "POSITION":
            actor.doc["accessors"][index].update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())

    view = actor.doc["bufferViews"][actor.doc["images"][0]["bufferView"]]
    start = view.get("byteOffset", 0)
    image = Image.open(io.BytesIO(actor.bin[start:start + view["byteLength"]])).convert("RGBA")
    pixels = np.array(image)
    rgb = pixels[:, :, :3].astype(np.float32)
    # Bring the neutral surfaces toward the reference's charcoal-blue coat.
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    neutral = np.clip(1 - chroma / 45, 0, 1)[:, :, None]
    coat = rgb * [.49, .62, .78]
    pixels[:, :, :3] = np.round(rgb + (coat - rgb) * neutral).astype(np.uint8)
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
    refine(actor)
    actor.save(args.output)
