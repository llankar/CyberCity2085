"""Adapt two bipedal catalogue chassis for roster robot deployments."""
import argparse
from pathlib import Path

from append_armor_cover import append_cover
from compact_glb import compact
from finish_faction_human_psi import grade_uniform
from glb_document import Glb


CHASSIS = {
    "robot_recruit_assault": ("enemy_giant_robot_01_assault_mech", (.72, 1.16, 1.31)),
    "robot_recruit_sentinel": ("enemy_giant_robot_16_twin_cannon", (1.25, 1.05, .69)),
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    for key, (source, finish) in CHASSIS.items():
        actor = Glb(args.source / (source + ".glb"))
        grade_uniform(actor, finish)
        append_cover(actor, "Melee")
        path = args.staging / (key + ".glb")
        actor.save(path)
        path.write_bytes(compact(path.read_bytes())[0])
        print(path.name)
