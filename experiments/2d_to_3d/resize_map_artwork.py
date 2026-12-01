"""Resize embedded map artwork and compact its single GLB buffer."""
import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image

from glb_document import Glb


def resize_artwork(source, destination, width):
    model = Glb(source)
    supported = {"KHR_materials_emissive_strength", "KHR_lights_punctual"}
    if set(model.doc.get("extensionsUsed", [])) - supported:
        raise ValueError("Unsupported extension may reference raw buffer offsets")
    views = model.doc["bufferViews"]
    replacements = {}
    for image in model.doc.get("images", []):
        index = image["bufferView"]
        view = views[index]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as artwork:
            if artwork.width <= width:
                continue
            height = round(artwork.height * width / artwork.width)
            resized = artwork.resize((width, height), Image.Resampling.LANCZOS)
            encoded = BytesIO()
            resized.save(encoded, "PNG")
        replacements[index] = encoded.getvalue()
        image["mimeType"] = "image/png"
    if not replacements:
        raise ValueError("No map artwork exceeds the requested width")

    compact = bytearray()
    for index, view in enumerate(views):
        start = view.get("byteOffset", 0)
        data = replacements.get(index)
        if data is None:
            data = model.bin[start:start + view["byteLength"]]
        compact.extend(b"\0" * (-len(compact) % 4))
        view["byteOffset"] = len(compact)
        view["byteLength"] = len(data)
        compact.extend(data)
    model.bin = compact
    model.save(destination)
    return len(replacements)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--width", type=int, default=5120)
    args = parser.parse_args()
    if args.width < 1:
        parser.error("--width must be positive")
    print("Resized embedded textures:", resize_artwork(args.source, args.destination, args.width))
