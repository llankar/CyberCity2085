"""Adapt textured catalogue meshes for the remaining corporate specialist roles."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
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
    "enemy_corp_samurai_power_armor_sniper": ("agent_diverse_16_heavy_breacher", "samurai-rail"),
}

SNIPER_WEAPONS = {
    "enemy_corp_37_power_armor_sniper": "RailSniperRifle",
    "enemy_corp_samurai_power_armor_sniper": "HeavyBreacherWeapon",
}


def attach_sniper_muzzle(actor, weapon_name):
    nodes = actor.doc["nodes"]
    weapon = next(node for node in nodes if node["name"] == weapon_name)
    primitive, = actor.doc["meshes"][weapon["mesh"]]["primitives"]
    positions = np.frombuffer(actor.values(primitive["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
    tip = positions[positions[:, 2] >= positions[:, 2].max() - .016].mean(axis=0)
    skin = actor.doc["skins"][weapon["skin"]]
    joint = next(index for index in skin["joints"] if nodes[index]["name"] == "hand_r")
    binds = np.frombuffer(actor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)
    local_tip = binds[skin["joints"].index(joint)].T @ np.append(tip, 1)
    nodes[joint].setdefault("children", []).append(len(nodes))
    nodes.append({"name": "WeaponMuzzle", "translation": local_tip[:3].tolist()})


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
            elif key in SNIPER_WEAPONS:
                attach_sniper_muzzle(actor, SNIPER_WEAPONS[key])
            actor.save(output / f"{key}.glb")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write model files on E:")
    build(args.source, args.output)
