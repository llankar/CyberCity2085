"""Stage PBR surface candidates for the three tactical faction vehicles."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

from glb_document import Glb


VEHICLES = (
    "vehicle_terrestrial_military_03_apc",
    "vehicle_terrestrial_military_01_battle_tank",
    "vehicle_terrestrial_civil_07_cargo_hauler",
)


def surface_map(albedo):
    """Derive a conservative material mask from the baked paint colours."""
    rgb = np.asarray(albedo.convert("RGB").filter(ImageFilter.GaussianBlur(1)), dtype=np.float32) / 255
    red, green, blue = rgb.transpose(2, 0, 1)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    saturation = rgb.max(axis=2) - rgb.min(axis=2)
    dark = np.clip((0.23 - luminance) / 0.16, 0, 1)
    coating = np.maximum(np.clip((blue - red) / 0.13, 0, 1), np.clip(saturation * 3, 0, 1))
    exposed = (1 - coating) * (1 - dark)
    rough = 0.68 + 0.23 * dark - 0.12 * exposed - 0.12 * np.clip((blue - green) * 4, 0, 1)
    metal = 0.12 + 0.45 * exposed
    packed = np.stack((np.ones_like(rough), rough, metal), axis=2)
    return Image.fromarray(np.rint(packed * 255).astype(np.uint8))


def finish(source, destination):
    model = Glb(source)
    document = model.doc
    paint = document["materials"][0]["pbrMetallicRoughness"]
    if "metallicRoughnessTexture" in paint:
        raise ValueError(f"{source.name} already has a material map")
    base = paint["baseColorTexture"]
    texture = document["textures"][base["index"]]
    image = document["images"][texture["source"]]
    view = document["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as albedo:
        encoded = BytesIO()
        surface_map(albedo).save(encoded, format="PNG")
    new_image = {"name": "Weathered vehicle surface", "mimeType": "image/png",
                 "bufferView": len(document["bufferViews"])}
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    document["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getbuffer())
    new_texture = {"source": len(document["images"])}
    if "sampler" in texture:
        new_texture["sampler"] = texture["sampler"]
    paint["metallicRoughnessTexture"] = {"index": len(document["textures"]), "texCoord": base.get("texCoord", 0)}
    paint.update(metallicFactor=1.0, roughnessFactor=1.0)
    document["images"].append(new_image)
    document["textures"].append(new_texture)
    model.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    for vehicle in VEHICLES:
        filename = vehicle + ".glb"
        finish(args.source / filename, args.staging / filename)
