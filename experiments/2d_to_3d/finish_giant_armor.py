"""Separate two giant robot finishes without changing their rig or mesh."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from compact_glb import compact
from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


SALVAGE = "enemy_giant_robot_13_salvage_warbot"
CLAW = "enemy_giant_robot_08_claw_demolisher"


def finish(source, destination):
    model = Glb(source)
    material, = model.doc["materials"]
    paint = material["pbrMetallicRoughness"]
    texture = model.doc["textures"][paint["baseColorTexture"]["index"]]
    image = model.doc["images"][texture["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as artwork:
        rgb = np.asarray(artwork.convert("RGB"), dtype=np.float32) / 255.0
    red, green, blue = rgb.transpose(2, 0, 1)
    warm = np.clip((red - blue - .07) / .22, 0, 1)
    if source.stem == SALVAGE:
        # Oxidized copper paint contrasts with the Claw's yellow armor.
        rgb *= 1 + warm[..., None] * np.array([.18, -.12, -.16], dtype=np.float32)
    else:
        # Keep warning yellow while reducing the pale baked highlights.
        highlight = np.clip((rgb.min(axis=2) - .56) / .38, 0, 1)
        rgb *= 1 - .16 * highlight[..., None]
    graded = Image.fromarray(np.rint(rgb.clip(0, 1) * 255).astype(np.uint8))
    store_image(model, graded, "Giant armor paint", replace_index=texture["source"])
    luma = np.asarray(graded.convert("L").filter(ImageFilter.GaussianBlur(1)), dtype=np.float32) / 255
    exposed = (1 - warm) * np.clip((luma - .16) / .5, 0, 1)
    rough = .83 - .25 * exposed
    metal = .21 + .43 * exposed
    packed = Image.fromarray(np.rint(np.stack((np.ones_like(rough), rough, metal), axis=2) * 255).astype(np.uint8))
    image_index = store_image(model, packed, "Paint and exposed metal response")
    textures = model.doc["textures"]
    paint.update(metallicFactor=1.0, roughnessFactor=1.0,
                 metallicRoughnessTexture={"index": len(textures)})
    textures.append({**texture, "source": image_index})
    model.save(destination)
    compacted, _ = compact(destination.read_bytes())
    destination.write_bytes(compacted)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    for key in (SALVAGE, CLAW):
        filename = key + ".glb"
        finish(args.source / filename, args.staging / filename)
