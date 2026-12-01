"""Fit a compact treatment gesture over each target's grounded idle pose."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb


def append_aid(donor, actor):
    animations = actor.doc["animations"]
    if any("medicalaid" in clip["name"].lower() for clip in animations):
        raise ValueError("Treatment clip already present")
    timings = (0.0, 0.06, 0.13, 0.22, 0.33, 0.45, 0.59, 0.73, 0.82)
    sample_times = (0.0, 0.3, 0.6, 1.0, 1.5, 2.0, 4.0, 5.0, 0.0)
    timing = actor.add_floats(timings, len(timings))
    actor.doc["accessors"][timing].update(min=[0.0], max=[timings[-1]])
    gestures = {}
    for target, sampler in clip_tracks(donor, "MedicalAidPrototype"):
        name = donor.doc["nodes"][target["node"]].get("name", "")
        if target["path"] != "rotation":
            continue
        if name != "Head" and not name.startswith(("spine_", "neck_", "upperarm_", "lowerarm_", "hand_")):
            continue
        times = samples(donor, sampler["input"])
        rotations = Rotation.from_quat(np.array(samples(donor, sampler["output"])).reshape(-1, 4))
        window = Slerp(times, rotations)(sample_times)
        delta = window[0].inv() * window
        gestures[name] = Rotation.from_rotvec(delta.as_rotvec() * 0.48)
    clip = {"name": "MedicalAid", "channels": [], "samplers": []}
    for target, sampler in clip_tracks(actor, "Idle"):
        output = sampler["output"]
        kind = actor.doc["accessors"][output]["type"]
        start = samples(actor, output)[:COMPONENTS[kind]]
        name = actor.doc["nodes"][target["node"]].get("name")
        if target["path"] == "rotation" and name in gestures:
            values = (Rotation.from_quat(start) * gestures[name]).as_quat().ravel()
        else:
            values = start * len(timings)
        clip["channels"].append({"target": target.copy(), "sampler": len(clip["samplers"])})
        clip["samplers"].append({"input": timing, "output": actor.add_floats(values, len(timings), kind)})
    animations.append(clip)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("donor", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write the candidate GLB on E:")
    actor = Glb(args.source)
    append_aid(Glb(args.donor), actor)
    actor.save(args.output)
