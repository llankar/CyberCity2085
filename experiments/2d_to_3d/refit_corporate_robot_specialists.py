"""Refit the chassis of corporate PSI and sniper specialists."""
import argparse
from pathlib import Path

import numpy as np

from glb_document import Glb
from reshape_allied_chassis import smooth_between


PROFILES = {
    # Shoulder width, sensor width and sensor height.
    ("corp_37", "psi"): (.30, .20, .09),
    ("corp_samurai", "psi"): (-.13, -.20, .23),
    ("corp_37", "sniper"): (.21, -.18, -.12),
    ("corp_samurai", "sniper"): (-.20, .15, .12),
}


def refit(actor, faction, role):
    attributes = actor.doc["meshes"][0]["primitives"][0]["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    names = [actor.doc["nodes"][index]["name"] for index in actor.doc["skins"][0]["joints"]]
    joint_index = attributes["JOINTS_0"]
    joint_type = actor.doc["accessors"][joint_index]["componentType"]
    joints = np.frombuffer(actor.values(joint_index), {5121: "u1", 5123: "<u2"}[joint_type]).reshape(-1, 4)
    weights = np.frombuffer(actor.values(attributes["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    cap = np.sum(weights * (joints == names.index("head")), axis=1)
    shoulder_indices = [names.index(name) for name in ("upper_arm.L", "upper_arm.R")]
    shoulder = np.sum(weights * np.isin(joints, shoulder_indices), axis=1)
    y = position[:, 1]
    # Keep the lower joints and integrated barrels fixed.
    cap *= smooth_between(y, 1.81, 2.26)
    shoulder *= smooth_between(y, 1.55, 2.06)
    shoulder *= 1 - smooth_between(np.abs(position[:, 2]), .32, .78)
    plate_width, cap_width, cap_height = PROFILES[faction, role]
    scale = 1 + plate_width * shoulder + cap_width * cap
    position[:, 0] *= scale
    y += cap_height * cap
    normal[:, 0] /= scale
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    for name, data in (("POSITION", position), ("NORMAL", normal)):
        index = actor.add_floats(data.ravel(), len(data), "VEC3")
        attributes[name] = index
        if name == "POSITION":
            actor.doc["accessors"][index].update(min=data.min(0).tolist(), max=data.max(0).tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for faction, role in PROFILES:
        filename = f"enemy_{faction}_robot_{role}.glb"
        actor = Glb(args.source / filename)
        refit(actor, faction, role)
        actor.save(args.output / filename)
