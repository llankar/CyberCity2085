"""Fit a planted guard stance to the two playable powered-armor rigs."""
import argparse
from pathlib import Path

import numpy as np

from append_agent_cover import pose
from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb
from gltf_pose import sample


def append_cover(actor):
    if any(clip["name"] == "CoverStudy" for clip in actor.doc["animations"]):
        raise ValueError("CoverStudy already exists")
    idle = pose(actor, "Idle")
    ready = {}
    for target, sampler in clip_tracks(actor, "Shoot"):
        if target["path"] == "rotation":
            times = samples(actor, sampler["input"])
            values = np.asarray(samples(actor, sampler["output"])).reshape(-1, 4)
            ready[target["node"]] = sample(times, values, min(0.35, times[-1]), quaternion=True)
    # Keep the feet and the integrated weapon on their fitted rig.
    guard_rotations = {"chest", "head", "upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R"}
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidate models on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    for name in ("power_armor.glb", "power_armor_heavy.glb"):
        actor = Glb(args.actors / name)
        append_cover(actor)
        actor.save(args.output / name)
