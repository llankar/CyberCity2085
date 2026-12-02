"""Transfer the upper-body recoil from a compatible agent to its own idle pose."""
import argparse
from pathlib import Path
import struct

from scipy.spatial.transform import Rotation

from glb_document import COMPONENTS, Glb


RECOIL_JOINTS = {"spine_01", "spine_02", "spine_03", "neck_01", "Head",
                 "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"}


def samples(model, accessor):
    return tuple(value[0] for value in struct.iter_unpack("<f", model.values(accessor)))


def clip_tracks(model, name):
    clip = next(clip for clip in model.doc["animations"] if clip["name"] == name)
    for channel in clip["channels"]:
        target = channel["target"]
        sampler = clip["samplers"][channel["sampler"]]
        yield target, sampler


def append_hit(donor, actor):
    if any(clip["name"] == "Hit" for clip in actor.doc["animations"]):
        return False
    donor_names = [node.get("name") for node in donor.doc["nodes"]]
    recoil = {}
    for target, sampler in clip_tracks(donor, "Hit"):
        name = donor_names[target["node"]]
        if target["path"] == "rotation" and name in RECOIL_JOINTS:
            values = tuple(struct.iter_unpack("<4f", donor.values(sampler["output"])))
            rotations = Rotation.from_quat(values)
            recoil[name] = (samples(donor, sampler["input"]), rotations[0].inv() * rotations)
    if recoil.keys() != RECOIL_JOINTS:
        raise ValueError("Missing source recoil joints")
    duration = max(times[-1] for times, _ in recoil.values()) + 0.1
    still_times = actor.add_floats((0.0, duration), 2)
    actor.doc["accessors"][still_times].update(min=[0.0], max=[duration])
    hit = {"name": "Hit", "channels": [], "samplers": []}
    moved = set()
    for target, sampler in clip_tracks(actor, "Idle"):
        output = sampler["output"]
        kind = actor.doc["accessors"][output]["type"]
        pose = samples(actor, output)[:COMPONENTS[kind]]
        name = actor.doc["nodes"][target["node"]].get("name")
        input_index, values, count = still_times, pose * 2, 2
        if target["path"] == "rotation" and name in recoil:
            times, rotations = recoil[name]
            count = len(times) + 1
            input_index = actor.add_floats((*times, duration), count)
            actor.doc["accessors"][input_index].update(min=[times[0]], max=[duration])
            rotated = (Rotation.from_quat(pose) * rotations).as_quat()
            values = (*rotated.ravel(), *pose)
            moved.add(name)
        hit["channels"].append({"target": target.copy(), "sampler": len(hit["samplers"])})
        hit["samplers"].append({"input": input_index, "output": actor.add_floats(values, count, kind)})
    if moved != RECOIL_JOINTS:
        raise ValueError("Target idle is missing compatible recoil joints")
    actor.doc["animations"].append(hit)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--enemies", action="store_true", help="Generate missing Hit clips for enemy rigs")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidate models on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    donor = Glb(args.actors / "agent_diverse_02_longcoat_gunner.glb")
    pattern = "enemy_*.glb" if args.enemies else "agent_diverse_*.glb"
    for path in sorted(args.actors.glob(pattern)):
        actor = Glb(path)
        if append_hit(donor, actor):
            actor.save(args.output / path.name)
            print(path.stem)


if __name__ == "__main__":
    main()
