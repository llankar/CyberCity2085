"""Adapt textured catalogue meshes for the remaining corporate specialist roles."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from scipy.spatial.transform import Rotation

from append_agent_psi import append_cast
from finish_playable_heavy_armor import finish
from glb_document import Glb


SPECIALISTS = {
    "enemy_corp_37_robot_psi": ("enemy_giant_robot_14_killer_medic", "corp-rail"),
    "enemy_corp_samurai_robot_psi": ("enemy_giant_robot_15_stealth_mech", "samurai-rail"),
    "enemy_corp_37_power_armor_psi": ("enemy_corp_37_power_armor_commander", "samurai-rail"),
    "enemy_corp_samurai_power_armor_psi": ("enemy_corp_samurai_power_armor_commander", "corp-rail"),
    "enemy_corp_37_power_armor_sniper": ("agent_diverse_11_rail_sniper", "corp-rail"),
    "enemy_corp_samurai_power_armor_sniper": ("agent_diverse_14_armored_vanguard", "samurai-rail"),
}


def build(source, output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as temporary:
        painted = Path(temporary) / "paint.glb"
        for key, (donor, profile) in SPECIALISTS.items():
            finish(source / f"{donor}.glb", painted, profile)
            actor = Glb(painted)
            if key.endswith("_psi"):
                gestures = {
                    "upper_arm.R": Rotation.from_euler("x", [0, -7, -18, -35, -31, -15, 0], degrees=True),
                    "forearm.R": Rotation.from_euler("x", [0, -10, -19, -25, -19, -12, 0], degrees=True),
                    "head": Rotation.from_euler("x", [0, 3, 5, 8, 6, 3, 0], degrees=True),
                }
                append_cast(actor, gestures)
            actor.save(output / f"{key}.glb")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write model files on E:")
    build(args.source, args.output)
