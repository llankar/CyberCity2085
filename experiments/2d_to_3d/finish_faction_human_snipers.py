"""Fit the authored sniper rifle to the two human corporate rigs."""
import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from append_agent_hit import clip_tracks, samples
from compact_glb import compact
from finish_faction_human_psi import grade_uniform
from glb_document import COMPONENTS, Glb
from gltf_pose import matrix_trs, sample
from two_bone_ik import solve as solve_arm


FINISHES = {
    "corp_37": ((.78, 1.12, 1.28), [.70, .83, 1.0, 1]),
    "corp_samurai": ((1.24, .83, .72), [1.0, .74, .57, 1]),
}
SUPPORT_WRIST_BASIS = Rotation.from_matrix(np.array([
    [-.822872, .551095, -.138478],
    [-.471095, -.797910, -.376042],
    [-.317729, -.244198, .916196],
]).T).as_matrix()


def shoot_tracks(actor):
    tracks = {}
    for target, sampler in clip_tracks(actor, "Shoot"):
        size = COMPONENTS[actor.doc["accessors"][sampler["output"]]["type"]]
        tracks[target["node"], target["path"]] = (
            sampler, samples(actor, sampler["input"]),
            np.asarray(samples(actor, sampler["output"])).reshape(-1, size),
        )
    return tracks


def shooting_hand_basis(actor, hand_index, frame=0.22):
    nodes = actor.doc["nodes"]
    parents = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}
    tracks = shoot_tracks(actor)
    basis = np.eye(3)
    while True:
        node = nodes[hand_index]
        track = tracks.get((hand_index, "rotation"))
        rotation = sample(track[1], track[2], frame, quaternion=True) if track else node.get("rotation", [0, 0, 0, 1])
        basis = matrix_trs([0, 0, 0], rotation, [1, 1, 1])[:3, :3] @ basis
        if hand_index not in parents:
            return basis
        hand_index = parents[hand_index]


def shoot_transforms(actor, tracks, frame):
    nodes = actor.doc["nodes"]
    parents = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}
    cache = {}

    def world(index):
        if index not in cache:
            values = []
            for path, default in (("translation", [0, 0, 0]), ("rotation", [0, 0, 0, 1]), ("scale", [1, 1, 1])):
                track = tracks.get((index, path))
                values.append(sample(track[1], track[2], frame, quaternion=path == "rotation")
                              if track else nodes[index].get(path, default))
            local = matrix_trs(*values)
            cache[index] = world(parents[index]) @ local if index in parents else local
        return cache[index]

    return world


def fit_arm(actor, tracks, side, target, *, joint_names=None):
    doc = actor.doc
    names = {node["name"]: i for i, node in enumerate(doc["nodes"])}
    if joint_names is None:
        joint_names = tuple(f"{key}_{side}" for key in ("upperarm", "lowerarm", "hand", "clavicle"))
    shoulder, elbow, hand, clavicle = (names[name] for name in joint_names)
    joints = shoulder, elbow, hand
    source_times = tracks[shoulder, "rotation"][1]
    if any(tracks[joint, "rotation"][1] != source_times for joint in joints):
        raise ValueError("Support arm must share the shooting keyframes")
    times = sorted(set(source_times) | {t for t in (.08, .16, .22, .32, .44, .54) if t < source_times[-1]})
    rotations = {joint: [] for joint in joints}
    for frame in times:
        world = shoot_transforms(actor, tracks, frame)
        arm, forearm, wrist = (world(joint) for joint in joints)
        origin, joint, current = (transform[:3, 3] for transform in (arm, forearm, wrist))
        aim = target(world)
        blend = min(1.0, frame / .16, (times[-1] - frame) / .16)
        blend = blend**2 * (3 - 2 * blend)
        bend, end = solve_arm(origin, joint, current, current + blend * (aim - current))
        aim_upper = Rotation.align_vectors([bend - origin], [joint - origin])[0]
        aim_lower = Rotation.align_vectors([end - bend], [current - joint])[0]
        upper_world = aim_upper * Rotation.from_matrix(arm[:3, :3])
        lower_world = aim_lower * Rotation.from_matrix(forearm[:3, :3])
        wrist_world = Rotation.from_matrix(wrist[:3, :3])
        parent_world = Rotation.from_matrix(world(clavicle)[:3, :3])
        for index, rotation in zip(joints, (parent_world.inv() * upper_world,
                                            upper_world.inv() * lower_world,
                                            lower_world.inv() * wrist_world), strict=True):
            quaternion = rotation.as_quat()
            keys = rotations[index]
            keys.append(-quaternion if keys and keys[-1] @ quaternion < 0 else quaternion)
    time_accessor = actor.add_floats(times, len(times))
    doc["accessors"][time_accessor].update(min=[times[0]], max=[times[-1]])
    for index, keys in rotations.items():
        sampler = tracks[index, "rotation"][0]
        sampler["input"] = time_accessor
        sampler["output"] = actor.add_floats(np.asarray(keys).ravel(), len(keys), "VEC4")


def fit_rifle(actor, donor, tint, support_hand=False):
    doc, source = actor.doc, donor.doc
    rifle = next(node for node in source["nodes"] if node["name"] == "RailSniperRifle")
    primitive, = source["meshes"][rifle["mesh"]]["primitives"]
    attributes = primitive["attributes"]
    positions = np.frombuffer(donor.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    normals = np.frombuffer(donor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3)
    skin = source["skins"][rifle["skin"]]
    joint = next(i for i, index in enumerate(skin["joints"]) if source["nodes"][index]["name"] == "hand_r")
    bind = np.frombuffer(donor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)[joint].T
    local = positions @ bind[:3, :3].T + bind[:3, 3]
    trigger = positions[np.abs(positions[:, 2] - .47) < .035]
    grip = np.array([np.median(trigger[:, 0]), trigger[:, 1].min() + .018, .47, 1])
    local_grip = (bind @ grip)[:3] if support_hand else np.zeros(3)
    local_normals = normals @ np.linalg.inv(bind[:3, :3])
    local_normals /= np.maximum(np.linalg.norm(local_normals, axis=1, keepdims=True), 1e-8)
    tip = local[positions[:, 2] >= positions[:, 2].max() - .016].mean(axis=0) - local_grip
    local -= local_grip
    hand_index = next(i for i, node in enumerate(doc["nodes"]) if node["name"] == "hand_r")
    tracks = shoot_tracks(actor)
    if support_hand:
        fit_arm(actor, tracks, "r", lambda _world: np.array([.05, 1.16, .19]))
        tracks = shoot_tracks(actor)
    # Godot's imported two-handed shoot pose is the reference for the rifle mount.
    pose = SUPPORT_WRIST_BASIS if support_hand else shooting_hand_basis(actor, hand_index)
    barrel = pose @ (tip - (local.min(0) + local.max(0)) * .5)
    # Adjust around the grip so the barrel follows the tactical shot heading.
    yaw = Rotation.from_rotvec([0, -np.arctan2(barrel[0], barrel[2]), 0]).as_matrix()
    correction = pose.T @ yaw @ pose
    local = local @ correction.T
    local_normals = local_normals @ correction.T
    tip = correction @ tip
    foregrip = positions[np.abs(positions[:, 2] - .72) < .04]
    wrist = np.array([np.median(foregrip[:, 0]), foregrip[:, 1].min() - .02, .66, 1])
    support_socket = correction @ ((bind @ wrist)[:3] - local_grip)
    if support_hand:
        fit_arm(actor, tracks, "l", lambda world: (world(hand_index) @ np.append(support_socket, 1))[:3])

    paint = deepcopy(source["materials"][primitive["material"]])
    paint["name"] = "Corporate precision rifle"
    pbr = paint["pbrMetallicRoughness"]
    image = deepcopy(source["images"][source["textures"][pbr["baseColorTexture"]["index"]]["source"]])
    view = deepcopy(source["bufferViews"][image["bufferView"]])
    start = view.get("byteOffset", 0)
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view["byteOffset"] = len(actor.bin)
    actor.bin.extend(donor.bin[start:start + view["byteLength"]])
    image["bufferView"] = len(doc["bufferViews"])
    doc["bufferViews"].append(view)
    doc["textures"].append({"source": len(doc["images"])})
    doc["images"].append(image)
    pbr["baseColorTexture"]["index"] = len(doc["textures"]) - 1
    pbr["baseColorFactor"] = tint
    doc["materials"].append(paint)

    position = actor.add_floats(local.ravel(), len(local), "VEC3")
    doc["accessors"][position].update(min=local.min(0).tolist(), max=local.max(0).tolist())
    mesh = len(doc["meshes"])
    doc["meshes"].append({"primitives": [{
        "attributes": {"POSITION": position, "NORMAL": actor.add_floats(local_normals.ravel(), len(local), "VEC3"),
                       "TEXCOORD_0": actor.copy_accessor(donor, attributes["TEXCOORD_0"])},
        "indices": actor.copy_accessor(donor, primitive["indices"]), "material": len(doc["materials"]) - 1,
    }]})
    nodes = doc["nodes"]
    for node in nodes:
        if node["name"] == "CorpSamuraiBlade":
            node["name"] = "EquipmentHolstered_CorpSamuraiBlade"
    hand = nodes[hand_index]
    hand.setdefault("children", []).extend(range(len(nodes), len(nodes) + 2 + int(support_hand)))
    nodes.extend([{"name": "EquipmentDrawn_CorporateRifle", "mesh": mesh},
                  {"name": "WeaponMuzzle", "translation": tip.tolist()}])
    if support_hand:
        nodes.append({"name": "RifleSupportWrist", "translation": support_socket.tolist()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    parser.add_argument("--support-hand", action="store_true", help="Stage the experimental two-handed pose")
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    donor = Glb(args.source / "agent_diverse_11_rail_sniper.glb")
    for faction, (color, rifle_tint) in FINISHES.items():
        actor = Glb(args.source / f"enemy_{faction}_elite.glb")
        grade_uniform(actor, color)
        fit_rifle(actor, donor, rifle_tint, args.support_hand)
        path = args.staging / f"enemy_{faction}_sniper.glb"
        actor.save(path)
        path.write_bytes(compact(path.read_bytes())[0])
        print(path.name)
