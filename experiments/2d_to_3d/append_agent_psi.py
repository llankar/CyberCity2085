"""Fit the authored Oracle cast gesture to humanoids that can equip PSI gear."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb


TIMINGS = (0.0, 0.08, 0.16, 0.26, 0.36, 0.48, 0.62)


def casting_gesture(donor):
    gestures = {}
    for target, sampler in clip_tracks(donor, "PsiCast"):
        name = donor.doc["nodes"][target["node"]].get("name", "")
        if target["path"] != "rotation" or not name.startswith(
            ("Head", "spine_", "neck_", "clavicle_", "upperarm_", "lowerarm_", "hand_")
        ):
            continue
        times = samples(donor, sampler["input"])
        rotations = Rotation.from_quat(np.array(samples(donor, sampler["output"])).reshape(-1, 4))
        window = Slerp(times, rotations)(times[0] + np.array(
            (0.0, 0.15, 0.32, 0.52, 0.72, 0.95, 0.0)
        ) * (times[-1] - times[0]))
        gestures[name] = Rotation.from_rotvec((window[0].inv() * window).as_rotvec() * 0.75)
    return gestures


def append_cast(actor, gestures):
    timing = actor.add_floats(TIMINGS, len(TIMINGS))
    actor.doc["accessors"][timing].update(min=[0.0], max=[TIMINGS[-1]])
    clip = {"name": "PsiCast", "channels": [], "samplers": []}
    for target, sampler in clip_tracks(actor, "Idle"):
        output = sampler["output"]
        kind = actor.doc["accessors"][output]["type"]
        start = samples(actor, output)[:COMPONENTS[kind]]
        name = actor.doc["nodes"][target["node"]].get("name")
        values = start * len(TIMINGS)
        if target["path"] == "rotation" and name in gestures:
            values = (Rotation.from_quat(start) * gestures[name]).as_quat().ravel()
        clip["channels"].append({"target": target.copy(), "sampler": len(clip["samplers"])})
        clip["samplers"].append({"input": timing, "output": actor.add_floats(values, len(TIMINGS), kind)})
    actor.doc["animations"].append(clip)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.output.resolve() == args.source.resolve():
        parser.error("Use a separate candidate directory on E:")
    gestures = casting_gesture(Glb(args.source / "agent_psi.glb"))
    args.output.mkdir(parents=True, exist_ok=True)
    for path in sorted(args.source.glob("agent_*.glb")):
        actor = Glb(path)
        if any("psicast" in clip["name"].lower() for clip in actor.doc["animations"]):
            continue
        append_cast(actor, gestures)
        actor.save(args.output / path.name)
        print(path.stem)


if __name__ == "__main__":
    main()
