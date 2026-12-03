"""Fit a launcher recoil and recovery to the K-9 and Titan rigs."""
import argparse
from pathlib import Path

import numpy as np

from append_agent_cover import pose
from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb
from gltf_pose import sample


JOINTS = {"robot_k9_breacher": {"Turret"}, "robot_titan_combat": {"chest", "head"}}


def append_salvo(actor, recoil_joints):
    animations = actor.doc["animations"]
    if any(clip["name"] == "MissileSalvo" for clip in animations):
        raise ValueError("MissileSalvo already exists")
    idle = pose(actor, "Idle")
    recoil = {}
    for target, sampler in clip_tracks(actor, "Shoot"):
        key = (target["node"], target["path"])
        if actor.doc["nodes"][key[0]]["name"] not in recoil_joints or key[1] == "scale":
            continue
        values = np.asarray(samples(actor, sampler["output"])).reshape(-1, len(idle[key]))
        distance = np.linalg.norm(values - values[0], axis=1)
        if distance.max() > 0.001:
            recoil[key] = values[distance.argmax()]
    if not recoil:
        raise ValueError("The fitted shoot clip has no usable launcher recoil")

    times = (0.0, 0.07, 0.15, 0.27, 0.40, 0.55)
    weights = (0.0, 1.0, 0.78, 0.23, 0.09, 0.0)
    time = actor.add_floats(times, len(times))
    actor.doc["accessors"][time].update(min=[times[0]], max=[times[-1]])
    clip = {"name": "MissileSalvo", "channels": [], "samplers": []}
    for target, sampler in clip_tracks(actor, "Idle"):
        key = (target["node"], target["path"])
        start = idle[key]
        end = recoil.get(key, start)
        if key[1] == "rotation":
            values = [sample([0, 1], [start, end], weight, quaternion=True) for weight in weights]
        else:
            values = [start + (end - start) * weight for weight in weights]
        kind = actor.doc["accessors"][sampler["output"]]["type"]
        assert len(start) == COMPONENTS[kind]
        output = actor.add_floats(np.concatenate(values), len(times), kind)
        clip["channels"].append({"target": target.copy(), "sampler": len(clip["samplers"])})
        clip["samplers"].append({"input": time, "output": output})
    animations.append(clip)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidates on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    for identifier, joints in JOINTS.items():
        name = f"{identifier}.glb"
        actor = Glb(args.actors / name)
        append_salvo(actor, joints)
        actor.save(args.output / name)


if __name__ == "__main__":
    main()
