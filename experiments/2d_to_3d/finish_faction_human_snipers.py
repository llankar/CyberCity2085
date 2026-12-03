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


FINISHES = {
    "corp_37": ((.78, 1.12, 1.28), [.70, .83, 1.0, 1]),
    "corp_samurai": ((1.24, .83, .72), [1.0, .74, .57, 1]),
}


def shooting_hand_basis(actor, hand_index, frame=0.22):
    nodes = actor.doc["nodes"]
    parents = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}
    tracks = {}
    for target, sampler in clip_tracks(actor, "Shoot"):
        size = COMPONENTS[actor.doc["accessors"][sampler["output"]]["type"]]
        path = target["path"]
        tracks[target["node"], path] = sample(
            samples(actor, sampler["input"]),
            np.asarray(samples(actor, sampler["output"])).reshape(-1, size),
            frame, quaternion=path == "rotation",
        )
    basis = np.eye(3)
    while True:
        node = nodes[hand_index]
        rotation = tracks.get((hand_index, "rotation"), node.get("rotation", [0, 0, 0, 1]))
        basis = matrix_trs([0, 0, 0], rotation, [1, 1, 1])[:3, :3] @ basis
        if hand_index not in parents:
            return basis
        hand_index = parents[hand_index]


def fit_rifle(actor, donor, tint):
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
    local_normals = normals @ np.linalg.inv(bind[:3, :3])
    local_normals /= np.maximum(np.linalg.norm(local_normals, axis=1, keepdims=True), 1e-8)
    tip = local[positions[:, 2] >= positions[:, 2].max() - .016].mean(axis=0)
    hand_index = next(i for i, node in enumerate(doc["nodes"]) if node["name"] == "hand_r")
    pose = shooting_hand_basis(actor, hand_index)
    barrel = pose @ (tip - (local.min(0) + local.max(0)) * .5)
    # Adjust around the grip so the barrel follows the tactical shot heading.
    yaw = Rotation.from_rotvec([0, -np.arctan2(barrel[0], barrel[2]), 0]).as_matrix()
    correction = pose.T @ yaw @ pose
    local = local @ correction.T
    local_normals = local_normals @ correction.T
    tip = correction @ tip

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
    hand.setdefault("children", []).extend((len(nodes), len(nodes) + 1))
    nodes.extend([{"name": "EquipmentDrawn_CorporateRifle", "mesh": mesh},
                  {"name": "WeaponMuzzle", "translation": tip.tolist()}])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    donor = Glb(args.source / "agent_diverse_11_rail_sniper.glb")
    for faction, (color, rifle_tint) in FINISHES.items():
        actor = Glb(args.source / f"enemy_{faction}_elite.glb")
        grade_uniform(actor, color)
        fit_rifle(actor, donor, rifle_tint)
        path = args.staging / f"enemy_{faction}_sniper.glb"
        actor.save(path)
        path.write_bytes(compact(path.read_bytes())[0])
        print(path.name)
