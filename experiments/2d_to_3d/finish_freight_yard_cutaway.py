"""Extend Freight Yard paving under the three cutaway freight buildings."""

import argparse
import json
from pathlib import Path

from finish_holo_square_cutaway import update_texture
from glb_document import Glb
from prepare_floor248 import restore_donor_pavement


DONORS = {
    "north_building_far": (455, 176, 489, 214),
    "north_building_w": (370, 85, 413, 111),
    "north_building_e": (876, 89, 900, 118),
}


def finish_cutaway(model, survey):
    buildings = [wall for wall in survey["walls"] if wall["id"] in DONORS]
    if {wall["id"] for wall in buildings} != DONORS.keys():
        raise ValueError("Missing Freight Yard building footprints")
    if any(wall["rect"][3] >= 130 for wall in buildings):
        raise ValueError("The paving repair must stop before the northern track bed")
    update_texture(model, "floor", lambda floor: restore_donor_pavement(
        floor, floor, {**survey, "walls": buildings}, DONORS, opacity=1))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("survey", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.source.resolve() == args.output.resolve():
        parser.error("Write a separate candidate on E:")
    model = Glb(args.source)
    finish_cutaway(model, json.loads(args.survey.read_text()))
    model.save(args.output)
