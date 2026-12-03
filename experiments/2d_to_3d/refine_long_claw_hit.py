"""Sharpen the Long Claw's upper torso recoil without moving its feet."""

import argparse
from pathlib import Path
import struct

from scipy.spatial.transform import Rotation

from append_agent_hit import clip_tracks, samples
from glb_document import Glb


def refine_hit(actor):
    spine = {"spine_01", "spine_02", "spine_03"}
    for target, sampler in clip_tracks(actor, "Hit"):
        if target["path"] != "rotation" or actor.doc["nodes"][target["node"]]["name"] not in spine:
            continue
        times = samples(actor, sampler["input"])
        poses = Rotation.from_quat(tuple(struct.iter_unpack("<4f", actor.values(sampler["output"]))))
        relative = (poses[0].inv() * poses).as_rotvec()
        sharpened = (poses[0] * Rotation.from_rotvec(relative * 1.25)).as_quat()
        # Bring recoil forward, then give the return to idle the rest of the clip.
        mapped = tuple(time * 0.6 if time <= 0.25 else 0.15 + (time - 0.25) *
                       (times[-1] - 0.15) / (times[-1] - 0.25) for time in times)
        input_index = actor.add_floats(mapped, len(times))
        actor.doc["accessors"][input_index].update(min=[mapped[0]], max=[mapped[-1]])
        sampler.update(input=input_index, output=actor.add_floats(sharpened.ravel(), len(times), "VEC4"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.source.resolve() == args.output.resolve():
        parser.error("Write a separate candidate on E:")
    actor = Glb(args.source)
    refine_hit(actor)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    actor.save(args.output)
