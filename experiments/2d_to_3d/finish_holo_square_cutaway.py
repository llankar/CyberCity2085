"""Extend Holo Square paving under the cutaway buildings of an existing GLB."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from PIL import Image

from glb_document import Glb
from prepare_floor248 import restore_donor_pavement


def finish_floor(model, survey):
    floor_image, = (image for image in model.doc["images"] if image.get("name") == "floor")
    views = model.doc["bufferViews"]
    view = views[floor_image["bufferView"]]
    start = view.get("byteOffset", 0)
    end = start + view["byteLength"]
    floor = Image.open(BytesIO(model.bin[start:end])).convert("RGB")
    donors = {
        wall["id"]: (634, 484, 768, 588)
        for wall in survey["walls"] if wall["id"].startswith("building_")
    }
    if len(donors) != 6:
        raise ValueError("Expected the six surveyed Holo Square buildings")
    paved = restore_donor_pavement(floor, floor, survey, donors, opacity=1)
    encoded = BytesIO()
    paved.save(encoded, format="PNG")
    raw = encoded.getvalue()
    padding = (view["byteLength"] - len(raw)) % 4
    change = len(raw) + padding - view["byteLength"]
    model.bin[start:end] = raw + bytes(padding)
    view["byteLength"] = len(raw)
    for other in views:
        if other.get("byteOffset", 0) >= end:
            other["byteOffset"] += change


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("survey", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.source.resolve() == args.output.resolve():
        parser.error("Write a separate candidate on E:")
    model = Glb(args.source)
    finish_floor(model, json.loads(args.survey.read_text()))
    model.save(args.output)
