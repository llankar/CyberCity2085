"""Tint the Raider Heavy's neutral armor panels without recoloring his visor."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


def finish(model: Glb) -> int:
    doc = model.doc
    primitive, = doc["meshes"][0]["primitives"]
    attrs = primitive["attributes"]
    points = np.frombuffer(model.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    uv = np.frombuffer(model.values(attrs["TEXCOORD_0"]), "<f4").reshape(-1, 2)
    faces = np.frombuffer(model.values(primitive["indices"]), "<u2").reshape(-1, 3)
    x, y, _ = points[faces].mean(axis=1).T
    plates = ((abs(x) < .44) & (y > 1.15) & (y < 1.92)) | ((y > .20) & (y < .85))
    material = doc["materials"][primitive["material"]]["pbrMetallicRoughness"]
    texture = doc["textures"][material["baseColorTexture"]["index"]]
    source_id = texture["source"]
    view = doc["bufferViews"][doc["images"][source_id]["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
        pixels = np.array(image.convert("RGBA"))
    height, width = pixels.shape[:2]
    mask = Image.new("L", (width, height))
    brush = ImageDraw.Draw(mask)
    for triangle in uv[faces[plates]]:
        brush.polygon([tuple(point * [width - 1, height - 1]) for point in triangle], fill=255)
    region = np.asarray(mask.filter(ImageFilter.GaussianBlur(2)), dtype=np.float32) / 255
    rgb = pixels[..., :3].astype(np.float32)
    luminance = rgb @ np.array([.2126, .7152, .0722])
    # Keep warm skin, red signals and the darkest joints in their original palette.
    neutral = np.clip((44 - np.ptp(rgb, axis=2)) / 34, 0, 1)
    midtones = np.clip((luminance - 24) / 42, 0, 1) * np.clip((210 - luminance) / 55, 0, 1)
    paint = (luminance * .89 + 16)[..., None] * np.array([.73, 1.06, 1.30])
    result = rgb + (region * neutral * midtones)[..., None] * (paint - rgb)
    pixels[..., :3] = np.rint(result.clip(0, 255)).astype(np.uint8)
    store_image(model, Image.fromarray(pixels), "Raider heavy blue-gray plated armor", replace_index=source_id)
    return int(plates.sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "enemy_raider_heavy" or args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose the Raider Heavy source and a new export path on E:")
    model = Glb(args.source)
    print("Selected armor triangles:", finish(model))
    model.save(args.output)
