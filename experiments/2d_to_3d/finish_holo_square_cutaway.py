"""Extend Holo Square paving under the cutaway buildings of an existing GLB."""
import argparse
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image

from glb_document import Glb
from prepare_floor248 import restore_donor_pavement


def update_texture(model, name, edit):
    image, = (image for image in model.doc["images"] if image.get("name") == name)
    views = model.doc["bufferViews"]
    view = views[image["bufferView"]]
    start = view.get("byteOffset", 0)
    end = start + view["byteLength"]
    original = Image.open(BytesIO(model.bin[start:end])).convert("RGB")
    encoded = BytesIO()
    edit(original).save(encoded, format="PNG")
    raw = encoded.getvalue()
    padding = (view["byteLength"] - len(raw)) % 4
    change = len(raw) + padding - view["byteLength"]
    model.bin[start:end] = raw + bytes(padding)
    view["byteLength"] = len(raw)
    for other in views:
        if other.get("byteOffset", 0) >= end:
            other["byteOffset"] += change


def finish_floor(model, survey):
    donors = {
        wall["id"]: (634, 484, 768, 588)
        for wall in survey["walls"] if wall["id"].startswith("building_")
    }
    if len(donors) != 6:
        raise ValueError("Expected the six surveyed Holo Square buildings")
    update_texture(model, "floor", lambda floor: restore_donor_pavement(
        floor, floor, survey, donors, opacity=1))


def panel_facade(concrete):
    """Make panel courses readable at the existing facade UV scale."""
    pixels = np.asarray(concrete, dtype=np.float32)
    x = np.arange(concrete.width)[None, :] / concrete.width
    y = np.arange(concrete.height)[:, None] / concrete.height
    course = (y * 2) % 1
    stagger = np.floor(y * 2) * 0.5
    panel = (x + stagger) % 1
    joint = (course < 0.035) | (panel < 0.02)
    lip = ((course >= 0.035) & (course < 0.055)) | ((panel >= 0.02) & (panel < 0.034))
    runoff = np.exp(-panel * 26) * (1 - course)
    grade = 0.93 - 0.34 * joint + 0.13 * lip - 0.16 * runoff
    return Image.fromarray(np.uint8(np.clip(pixels * grade[..., None], 0, 255)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("survey", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--facades-only", action="store_true", help="Finish facades on a GLB with the revised floor")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.source.resolve() == args.output.resolve():
        parser.error("Write a separate candidate on E:")
    model = Glb(args.source)
    if args.facades_only:
        update_texture(model, "facade_concrete", panel_facade)
    else:
        finish_floor(model, json.loads(args.survey.read_text()))
    model.save(args.output)
