"""Adapt the retained red-haired Rook animation names for Godot combat review."""

import argparse
from pathlib import Path

from glb_document import Glb

CLIPS = {
    "Hard stand": "Idle",
    "Walk (1_24)": "Walk",
    "ShootStudy": "Shoot",
    "MeleeStudy": "Melee",
    "DeathStudy": "Death",
    "HitStudy": "Hit",
    "CoverStudy": "CoverStudy",
    "PsiCast": "PsiCast",
    "MedicalAidPrototype": "MedicalAid",
}


def prepare(actor: Glb) -> None:
    animations = {clip["name"]: clip for clip in actor.doc["animations"]}
    if not CLIPS.keys() <= animations.keys():
        raise ValueError(f"Missing authored Rook clips: {CLIPS.keys() - animations.keys()}")
    actor.doc["animations"] = [{**animations[old], "name": name} for old, name in CLIPS.items()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    actor = Glb(args.source)
    prepare(actor)
    actor.save(args.output)
