"""Level Yellow Strike's barrel during Shoot while preserving her grip."""

import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from finish_faction_human_snipers import shoot_tracks, shoot_transforms
from glb_document import Glb
from gltf_pose import sample


def level_shot(actor):
    nodes = actor.doc["nodes"]
    hand = next(i for i, node in enumerate(nodes) if node.get("name") == "hand_r")
    parent = next(i for i, node in enumerate(nodes) if hand in node.get("children", []))
    weapon = next(node for node in nodes if node.get("name") == "YellowStrikeSidearm")
    attrs = actor.doc["meshes"][weapon["mesh"]]["primitives"][0]["attributes"]
    points = np.frombuffer(actor.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    skin = actor.doc["skins"][weapon["skin"]]
    slot = skin["joints"].index(hand)
    binds = np.frombuffer(actor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)
    cloud = np.unique(points.round(5), axis=0)
    local = np.column_stack((cloud, np.ones(len(cloud)))) @ binds[slot]
    axis = np.linalg.svd(local[:, :3] - local[:, :3].mean(axis=0), full_matrices=False)[2][0]
    tracks = shoot_tracks(actor)
    at_shot = shoot_transforms(actor, tracks, .22)
    forward = at_shot(hand)[:3, :3] @ axis
    axis = axis if forward[2] > 0 else -axis
    sampler, original_times, original_rotation = tracks[hand, "rotation"]
    times = sorted(set(original_times) | {time for time in (.07, .16, .22, .31, .45)
                                         if original_times[0] < time < original_times[-1]})
    rotations = []
    for time in times:
        world = shoot_transforms(actor, tracks, time)
        direction = world(hand)[:3, :3] @ axis
        weight = np.clip(min((time - .07) / .09, (.45 - time) / .14), 0, 1)
        vector = Rotation.align_vectors([[0, -.05, 1]], [direction])[0].as_rotvec()
        parent_basis = Rotation.from_matrix(world(parent)[:3, :3])
        correction = parent_basis.inv() * Rotation.from_rotvec(vector * weight) * parent_basis
        authored = Rotation.from_quat(sample(original_times, original_rotation, time, quaternion=True))
        rotation = (correction * authored).as_quat()
        rotations.append(-rotation if rotations and rotations[-1] @ rotation < 0 else rotation)
    time_accessor = actor.add_floats(times, len(times))
    actor.doc["accessors"][time_accessor].update(min=[times[0]], max=[times[-1]])
    sampler.update(input=time_accessor, output=actor.add_floats(np.asarray(rotations).ravel(), len(times), "VEC4"))
    return axis, hand


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "agent_diverse_17_yellow_strike" or args.output.exists():
        parser.error("Expected Yellow Strike source and a fresh output")
    actor = Glb(args.source)
    axis, hand = level_shot(actor)
    print("Corrected barrel axis:", shoot_transforms(actor, shoot_tracks(actor), .22)(hand)[:3, :3] @ axis)
    actor.save(args.output)
