"""Adapt six textured combat rigs to the Novatek hybrid faction."""

import argparse
from pathlib import Path

import numpy as np

from finish_playable_heavy_armor import finish
from glb_document import Glb
from reshape_allied_chassis import smooth_between


DONORS = {
    "grunt": "enemy_mutant_11_cyber_graft",
    "heavy": "enemy_starver_05_riot_armor",
    "sniper": "enemy_raider_04_scrap_sniper",
    "elite": "enemy_starver_18_cyber_junk",
    "psi": "enemy_mutant_19_hive_scarred",
    "commander": "enemy_starver_19_corpse_soldier",
}


# Head breadth, shoulder breadth and crown height by tactical role.
PROFILES = {
    "grunt": (-.14, .21, -.035),
    "heavy": (.12, .38, -.055),
    "sniper": (-.19, -.19, .045),
    "elite": (-.08, .27, .025),
    "psi": (.26, -.12, .11),
    "commander": (.10, .31, .035),
}


def fit_hybrid_profile(actor, role):
    attributes = actor.doc["meshes"][0]["primitives"][0]["attributes"]
    position = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
    normal = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
    joint_names = [actor.doc["nodes"][index]["name"] for index in actor.doc["skins"][0]["joints"]]
    joint_index = attributes["JOINTS_0"]
    joint_type = actor.doc["accessors"][joint_index]["componentType"]
    joints = np.frombuffer(actor.values(joint_index), {5121: "u1", 5123: "<u2"}[joint_type]).reshape(-1, 4)
    weights = np.frombuffer(actor.values(attributes["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    head = np.sum(weights * (joints == joint_names.index("Head")), axis=1)
    shoulder_ids = [joint_names.index(name) for name in ("clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r")]
    shoulders = np.sum(weights * np.isin(joints, shoulder_ids), axis=1)
    head_width, torso_width, crown_height = PROFILES[role]
    height = position[:, 1]
    crown = head * smooth_between(height, 1.48, 1.78)
    armor = shoulders * smooth_between(height, 1.13, 1.44)
    width = 1 + head_width * crown + torso_width * armor
    position[:, 0] *= width
    height += crown_height * crown
    normal[:, 0] /= width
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
    parser.add_argument("--refit-existing", action="store_true", help="Preserve the currently fitted Novatek materials and clips")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write model files on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    for role, donor in DONORS.items():
        name = f"enemy_novatek_hybrid_{role}.glb"
        target = args.output / name
        if args.refit_existing:
            actor = Glb(args.source / name)
        else:
            finish(args.source / f"{donor}.glb", target, "novatek")
            actor = Glb(target)
        fit_hybrid_profile(actor, role)
        actor.save(target)
