"""Rebuild the flooded street surface below the reconstructed wrecks."""

import argparse
import json
from pathlib import Path

from finish_holo_square_cutaway import update_texture
from glb_document import Glb
from prepare_floor248 import FLOODED_CIVIC_WRECK_ART, restore_donor_pavement


DONORS = {
    "car_w": (48, 158, 95, 188),
    "car_e": (810, 119, 854, 150),
    "car_e2": (733, 267, 752, 302),
    "car_s": (539, 385, 566, 416),
    "wreck_n": (369, 51, 389, 86),
    "southwest_curb_wreck_art": (149, 374, 177, 402),
    "north_curb_wreck_art": (542, 123, 571, 145),
}


def finish_wreck_floor(model, survey):
    walls = [*survey["walls"], *FLOODED_CIVIC_WRECK_ART]
    if not DONORS.keys() <= {wall["id"] for wall in walls}:
        raise ValueError("Missing Flooded Civic Square wreck footprints")
    for name in ("floor", "floor.png"):
        update_texture(model, name, lambda floor: restore_donor_pavement(
            floor, floor, {**survey, "walls": walls}, DONORS, opacity=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("survey", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.source.resolve() == args.output.resolve():
        parser.error("Write a separate candidate on E:")
    model = Glb(args.source)
    finish_wreck_floor(model, json.loads(args.survey.read_text()))
    model.save(args.output)
