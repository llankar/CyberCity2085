"""Fit animated muzzle sockets to the visible barrel tips."""

import argparse
from pathlib import Path

import numpy as np

from finish_faction_human_snipers import shoot_tracks, shoot_transforms
from glb_document import Glb


def fit(actor: Glb) -> np.ndarray:
    nodes = actor.doc["nodes"]
    mesh_node = next(node for node in nodes if node.get("name") == "geometry_0")
    primitive, = actor.doc["meshes"][mesh_node["mesh"]]["primitives"]
    attrs = primitive["attributes"]
    skin = actor.doc["skins"][mesh_node["skin"]]
    points = np.frombuffer(actor.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    # This outlying cluster is the tip of the original, downturned rifle.
    tip = (points[:, 0] > .48) & (points[:, 1] > .86) & (points[:, 1] < .95)
    if not np.any(tip):
        raise ValueError("The surveyed rifle tip is absent")
    joint_values = actor.values(attrs["JOINTS_0"])
    joint_type = "<u" + str(len(joint_values) // (len(points) * 4))
    joints = np.frombuffer(joint_values, joint_type).reshape(-1, 4)[tip]
    weights = np.frombuffer(actor.values(attrs["WEIGHTS_0"]), "<f4").reshape(-1, 4)[tip]
    inverse_binds = np.frombuffer(actor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)
    world = shoot_transforms(actor, shoot_tracks(actor), .22)
    matrices = np.stack([world(joint) for joint in skin["joints"]]) @ inverse_binds.transpose(0, 2, 1)
    tip_points = np.column_stack((points[tip], np.ones(tip.sum())))
    posed = (np.einsum("nkij,nj->nki", matrices[joints], tip_points) * weights[..., None]).sum(axis=1)
    muzzle = np.unique(posed.round(5), axis=0).mean(axis=0)
    hand = next(index for index, node in enumerate(nodes) if node.get("name") == "hand_r")
    local = np.linalg.solve(world(hand), muzzle)[:3]
    nodes[hand].setdefault("children", []).append(len(nodes))
    nodes.append({"name": "WeaponMuzzle", "translation": local.tolist()})
    return local


RIGID_FIREARMS = {
    "agent_diverse_11_rail_sniper": "RailSniperRifle",
    "agent_diverse_09_blue_mohawk_scout": "BlueScoutSidearm",
    "agent_diverse_13_silver_pistol": "SilverSidearm",
    "agent_diverse_18_red_enforcer": "RedEnforcerSidearm",
}


def fit_rigid_firearm(actor: Glb, firearm: str) -> np.ndarray:
    nodes = actor.doc["nodes"]
    if any(node.get("name") == "WeaponMuzzle" for node in nodes):
        raise ValueError("Actor already has a muzzle socket")
    weapon = next(node for node in nodes if node.get("name") == firearm)
    attrs = actor.doc["meshes"][weapon["mesh"]]["primitives"][0]["attributes"]
    skin = actor.doc["skins"][weapon["skin"]]
    hand = next(index for index, node in enumerate(nodes) if node.get("name") == "hand_r")
    slot = skin["joints"].index(hand)
    points = np.frombuffer(actor.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    joint_values = actor.values(attrs["JOINTS_0"])
    joints = np.frombuffer(joint_values, "<u" + str(len(joint_values) // (len(points) * 4))).reshape(-1, 4)
    weights = np.frombuffer(actor.values(attrs["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    if not np.allclose((weights * (joints == slot)).sum(axis=1), 1):
        raise ValueError(f"{firearm} must be rigidly bound to the right hand")
    inverse_binds = np.frombuffer(actor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)
    local_points = np.column_stack((points, np.ones(len(points)))) @ inverse_binds[slot]
    world = shoot_transforms(actor, shoot_tracks(actor), .22)
    posed = local_points @ world(hand).T
    front = posed[:, 2] >= posed[:, 2].max() - .02
    local = np.unique(local_points[front, :3].round(5), axis=0).mean(axis=0)
    nodes[hand].setdefault("children", []).append(len(nodes))
    nodes.append({"name": "WeaponMuzzle", "translation": local.tolist()})
    return local


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate output path")
    actor = Glb(args.source)
    firearm = RIGID_FIREARMS.get(args.source.stem)
    muzzle = fit_rigid_firearm(actor, firearm) if firearm else fit(actor)
    print("Hand-local muzzle:", muzzle)
    actor.save(args.output)
