"""Fit guard stances to the playable support chassis."""
import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from append_agent_cover import pose
from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb
from gltf_pose import sample


ARMOR_GUARD_JOINTS = {"chest", "head", "upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R"}


def append_cover(actor, source_clip="Shoot", *, guard_rotations=ARMOR_GUARD_JOINTS):
    if any(clip["name"] == "CoverStudy" for clip in actor.doc["animations"]):
        raise ValueError("CoverStudy already exists")
    idle = pose(actor, "Idle")
    ready = {}
    for target, sampler in clip_tracks(actor, source_clip):
        if target["path"] == "rotation":
            times = samples(actor, sampler["input"])
            values = np.asarray(samples(actor, sampler["output"])).reshape(-1, 4)
            ready[target["node"]] = sample(times, values, min(0.35, times[-1]), quaternion=True)
    # Keep the feet and the integrated weapon on their fitted rig.
    time = actor.add_floats([0.0, 0.26], 2)
    actor.doc["accessors"][time].update(min=[0.0], max=[0.26])
    cover = {"name": "CoverStudy", "channels": [], "samplers": []}
    for (node, path), start in idle.items():
        name = actor.doc["nodes"][node]["name"]
        end = start
        if path == "rotation" and name in guard_rotations:
            end = sample([0, 1], [start, ready[node]], 0.8, quaternion=True)
        value_type = next(kind for kind, width in COMPONENTS.items() if width == len(start))
        value = actor.add_floats([*start, *end], 2, value_type)
        cover["channels"].append({"target": {"node": node, "path": path}, "sampler": len(cover["samplers"])})
        cover["samplers"].append({"input": time, "output": value})
    actor.doc["animations"].append(cover)


def append_drone_cover(actor):
    animations = actor.doc["animations"]
    if any(clip["name"] == "CoverStudyRotor" for clip in animations):
        raise ValueError("CoverStudyRotor already exists")
    rotor = next(clip for clip in animations if clip["name"] == "Rotor_Spin")
    cover = deepcopy(rotor)
    cover["name"] = "CoverStudyRotor"
    hull = next(index for index, node in enumerate(actor.doc["nodes"]) if node.get("name") == "TreatmentFlight")
    # Pair the lowered guard hover with an explicit neutral hover on release.
    for clip, height in ((rotor, 0.0), (cover, -0.10)):
        time = clip["samplers"][0]["input"]
        count = actor.doc["accessors"][time]["count"]
        clip["channels"].append({
            "target": {"node": hull, "path": "translation"}, "sampler": len(clip["samplers"]),
        })
        clip["samplers"].append({"input": time, "output": actor.add_floats([0.0, height, 0.0] * count, count, "VEC3")})
    animations.append(cover)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", type=Path)
    parser.add_argument("output", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--robots", action="store_true", help="Generate the original robot guard clips")
    group.add_argument("--robot-variants", action="store_true", help="Generate K-9 and Titan guard clips")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidate models on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    if args.robot_variants:
        names = ("robot_k9_breacher.glb", "robot_titan_combat.glb")
    elif args.robots:
        names = ("robot_combat.glb", "robot_support.glb")
    else:
        names = ("power_armor.glb", "power_armor_heavy.glb")
    for name in names:
        actor = Glb(args.actors / name)
        if name == "robot_support.glb":
            append_drone_cover(actor)
        elif name == "robot_k9_breacher.glb":
            append_cover(actor, "Melee", guard_rotations={"Turret"})
        else:
            append_cover(actor, "Melee" if name.startswith("robot_") else "Shoot")
        actor.save(args.output / name)
