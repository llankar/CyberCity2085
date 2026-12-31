"""Differentiate allied chassis without moving their rigs or weapon anchors."""
import argparse
from pathlib import Path

import numpy as np

from glb_document import Glb


def smooth_between(values, start, end):
    t = np.clip((values - start) / (end - start), 0, 1)
    return t * t * (3 - 2 * t)


def reshape(actor, chassis):
    attributes = actor.doc["meshes"][0]["primitives"][0]["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    skin_joints = actor.doc["skins"][0]["joints"]
    joint_names = [actor.doc["nodes"][index]["name"] for index in skin_joints]
    joint_index = attributes["JOINTS_0"]
    joint_type = actor.doc["accessors"][joint_index]["componentType"]
    joints = np.frombuffer(actor.values(joint_index), {5121: "u1", 5123: "<u2"}[joint_type]).reshape(-1, 4)
    weights = np.frombuffer(actor.values(attributes["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    x, y, z = position.T
    scale = np.ones_like(position)
    if chassis == "k9":
        hull = np.sum(weights * (joints == joint_names.index("Hull")), axis=1)
        # Clear the legs and leave the rotating gun cradle at its original width.
        skirt = hull * smooth_between(y, .82, 1.27) * (1 - smooth_between(np.abs(z), 1.10, 1.70))
        scale[:, 0] += .28 * skirt
    elif chassis == "titan":
        head = np.sum(weights * (joints == joint_names.index("head")), axis=1)
        chest = np.sum(weights * (joints == joint_names.index("chest")), axis=1)
        cap = head * smooth_between(y, 1.94, 2.40)
        plate = chest * smooth_between(y, 1.40, 1.82) * (1 - smooth_between(z, -.34, -.08))
        y -= .24 * cap
        scale[:, 0] += .26 * plate + .16 * cap
        scale[:, 1] -= .20 * cap
    elif chassis == "aegis" and "mixamorig:Spine2" in joint_names:
        # The Tripo rig is shorter in mesh coordinates than the legacy armor.
        height = float(np.ptp(y))
        torso_height = (y - y.min()) / height
        chest_joints = [joint_names.index(name) for name in ("mixamorig:Spine1", "mixamorig:Spine2")]
        chest = np.sum(weights * np.isin(joints, chest_joints), axis=1)
        head = np.sum(weights * (joints == joint_names.index("mixamorig:Head")), axis=1)
        collar = chest * smooth_between(torso_height, 1.55 / 2.31, 2.03 / 2.31)
        helmet = head * smooth_between(torso_height, 1.88 / 2.31, 1.0)
        scale[:, 0] += .30 * collar + .12 * helmet
        scale[:, 2] += .30 * collar
        y -= (.16 / 2.31) * height * helmet
    else:
        chest = np.sum(weights * (joints == joint_names.index("chest")), axis=1)
        head = np.sum(weights * (joints == joint_names.index("head")), axis=1)
        upper = smooth_between(y, 1.15, 1.93)
        if chassis == "bastion":
            # Broaden the central armor and tuck the head into the shoulders.
            scale[:, 0] += .32 * chest * upper
            scale[:, 2] += .21 * chest * upper
            y -= .16 * head * upper
        elif chassis == "sentinel":
            # Taper the top of the torso and raise the sensor housing.
            scale[:, 0] -= .24 * chest * upper
            scale[:, 2] += .13 * chest * upper
            y += .18 * head * upper
        else:
            # Aegis uses a low helmet and a deeper, flared upper chest plate.
            collar = chest * smooth_between(y, 1.55, 2.03)
            helmet = head * smooth_between(y, 1.88, 2.31)
            scale[:, 0] += .30 * collar + .12 * helmet
            scale[:, 2] += .30 * collar
            y -= .16 * helmet
    x *= scale[:, 0]
    z *= scale[:, 2]
    normal /= scale
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-8)
    for name, data in (("POSITION", position), ("NORMAL", normal)):
        index = actor.add_floats(data.ravel(), len(data), "VEC3")
        attributes[name] = index
        if name == "POSITION":
            actor.doc["accessors"][index].update(min=data.min(0).tolist(), max=data.max(0).tolist())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("chassis", choices=("k9", "titan", "bastion", "sentinel", "aegis"))
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    actor = Glb(args.source)
    reshape(actor, args.chassis)
    actor.save(args.output)
