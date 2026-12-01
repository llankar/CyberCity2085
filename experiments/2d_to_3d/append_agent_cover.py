"""Fit the authored cover stance to agents with compatible humanoid rigs."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation, Slerp

from append_agent_hit import clip_tracks, samples
from glb_document import COMPONENTS, Glb
from gltf_pose import matrix_trs


def pose(model, clip):
    return {
        (target["node"], target["path"]): np.array(
            samples(model, sampler["output"])[:COMPONENTS[model.doc["accessors"][sampler["output"]]["type"]]]
        )
        for target, sampler in clip_tracks(model, clip)
    }


def append_cover(donor, actor, gear_brace=False):
    if any(clip["name"] == "CoverStudy" for clip in actor.doc["animations"]):
        return False
    nodes = actor.doc["nodes"]
    parents = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}
    joints = {nodes[index]["name"]: index for index in actor.doc["skins"][0]["joints"]}
    donor_names = {donor.doc["nodes"][index]["name"]: index for index in donor.doc["skins"][0]["joints"]}
    assert joints.keys() == donor_names.keys()
    idle, donor_idle, donor_cover = pose(actor, "Idle"), pose(donor, "Idle"), pose(donor, "CoverStudy")
    cover = idle.copy()
    for name, joint in joints.items():
        if name == "root":
            continue
        key = (joint, "rotation")
        source = (donor_names[name], "rotation")
        # Apply the authored joint excursion over this model's fitted idle.
        cover[key] = (Rotation.from_quat(idle[key]) * Rotation.from_quat(donor_idle[source]).inv()
                      * Rotation.from_quat(donor_cover[source])).as_quat()
        if gear_brace:
            # Keep the carried gear near its fitted idle orientation and limit the
            # leg movement that pulls these long coats across the raised knee.
            if name.startswith(("spine_", "neck_")) or name == "Head":
                excursion = 0.95
            elif name.startswith(("thigh_", "calf_", "foot_", "ball_")):
                excursion = 0.4
            else:
                excursion = 0.18
            cover[key] = Slerp([0, 1], Rotation.from_quat([idle[key], cover[key]]))(excursion).as_quat()
    pelvis_key = (joints["pelvis"], "translation")
    donor_pelvis = (donor_names["pelvis"], "translation")
    cover[pelvis_key] = idle[pelvis_key] + donor_cover[donor_pelvis] - donor_idle[donor_pelvis]

    def transform(index, state):
        if index not in joints.values():
            return np.eye(4)
        local = matrix_trs(*(state[index, key] for key in ("translation", "rotation", "scale")))
        return transform(parents[index], state) @ local

    def ground(state):
        return min(transform(joints[name], state)[1, 3] for name in ("ball_l", "ball_r"))

    keys = [0.0, 0.06, 0.12, 0.18, 0.24]
    states = []
    floor = ground(idle)
    root = transform(joints["root"], idle)
    up = np.linalg.solve(root[:3, :3], [0.0, 1.0, 0.0])
    for index in range(len(keys)):
        t = index / (len(keys) - 1)
        # A shallow stance avoids folding large coats and rigid armor into the thighs.
        blend = 0.32 * t * t * (3 - 2 * t)
        state = {}
        for key, start in idle.items():
            end = cover[key]
            if key[1] == "rotation":
                state[key] = Slerp([0, 1], Rotation.from_quat([start, end]))(blend).as_quat()
            else:
                state[key] = start + blend * (end - start)
        state[pelvis_key] += up * (floor - ground(state))
        states.append(state)
    head_drop = transform(joints["Head"], idle)[1, 3] - transform(joints["Head"], states[-1])[1, 3]
    assert head_drop > (0.03 if gear_brace else 0.08), head_drop
    time = actor.add_floats(keys, len(keys))
    actor.doc["accessors"][time].update(min=[keys[0]], max=[keys[-1]])
    clip = {"name": "CoverStudy", "channels": [], "samplers": []}
    for target, sampler in clip_tracks(actor, "Idle"):
        key = (target["node"], target["path"])
        kind = actor.doc["accessors"][sampler["output"]]["type"]
        values = np.concatenate([state[key] for state in states])
        output = actor.add_floats(values, len(keys), kind)
        clip["channels"].append({"target": target.copy(), "sampler": len(clip["samplers"])})
        clip["samplers"].append({"input": time, "output": output})
    actor.doc["animations"].append(clip)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("actors", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidate models on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    donor = Glb(args.actors / "agent_diverse_02_longcoat_gunner.glb")
    for path in sorted(args.actors.glob("agent_diverse_*.glb")):
        actor = Glb(path)
        gear_brace = path.stem in {
            "agent_diverse_01_neon_blade", "agent_diverse_05_psi_doctor", "agent_diverse_06_street_medic",
        }
        if append_cover(donor, actor, gear_brace):
            actor.save(args.output / path.name)
            print(path.stem)


if __name__ == "__main__":
    main()
