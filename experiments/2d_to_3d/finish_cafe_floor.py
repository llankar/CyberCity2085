"""Restore aisle tilework in the selected Cyber Cafe GLB without remeshing."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from PIL import Image, ImageDraw

from glb_document import Glb
from prepare_floor248 import CAFE_FLOOR_DONORS, restore_cafe_gaming_floor


def finish_floor(model, original, survey, map_name="city_interior_cyber_cafe"):
    doc = model.doc
    floor, = [material for material in doc["materials"]
              if material["name"] == "Original interior floor"]
    texture = doc["textures"][floor["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    stop = start + view["byteLength"]
    with Image.open(BytesIO(model.bin[start:stop])) as embedded:
        artwork = embedded.convert("RGB")
    if artwork.size != original.size:
        raise ValueError("Floor and donor artwork must share the same canvas")
    mask = Image.new("L", artwork.size, 0)
    draw = ImageDraw.Draw(mask)
    width, height = survey["canvas_size"]
    for row in survey["walls"]:
        if row["id"] in CAFE_FLOOR_DONORS[map_name]:
            x1, y1, x2, y2 = row["rect"]
            draw.rectangle((round(x1 * artwork.width / width), round(y1 * artwork.height / height),
                            round(x2 * artwork.width / width) - 1,
                            round(y2 * artwork.height / height) - 1), fill=255)
    restored = restore_cafe_gaming_floor(artwork, original, survey, mask, map_name)
    replace_floor_image(model, image, restored)


def replace_floor_image(model, image, restored):
    doc = model.doc
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    stop = start + view["byteLength"]
    encoded = BytesIO()
    restored.save(encoded, "PNG")
    data = encoded.getvalue()
    padding = -(len(data) - view["byteLength"]) % 4
    shift = len(data) + padding - view["byteLength"]
    for other in doc["bufferViews"]:
        if other is view:
            continue
        offset = other.get("byteOffset", 0)
        if offset >= stop:
            other["byteOffset"] = offset + shift
        elif offset + other["byteLength"] > start:
            raise ValueError("Floor image overlaps another buffer view")
    model.bin[start:stop] = data + b"\0" * padding
    view["byteLength"] = len(data)
    image["mimeType"] = "image/png"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("artwork", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    layout = json.loads(args.artwork.with_suffix(".wall-traces.json").read_text(encoding="utf-8"))
    glb = Glb(args.source)
    with Image.open(args.artwork) as artwork:
        finish_floor(glb, artwork, layout, args.artwork.stem)
    glb.save(args.output)
