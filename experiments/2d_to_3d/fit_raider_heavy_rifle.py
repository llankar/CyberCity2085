"""Fit the recovered Raider rifle to the current Heavy as a rigid hand prop."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from equip_rook_candidate import copy_finish
from finish_faction_human_snipers import shooting_hand_basis
from glb_document import Glb


def fit(actor: Glb, donor: Glb) -> None:
    target, source = actor.doc, donor.doc
    rifle, = [node for node in source["nodes"] if node["name"] == "EquipmentDrawn_RaiderRifle"]
    muzzle, = [node for node in source["nodes"] if node["name"] == "WeaponMuzzle"]
    donor_hand, = [i for i, node in enumerate(source["nodes"]) if node["name"] == "hand_r"]
    hand_index, = [i for i, node in enumerate(target["nodes"]) if node["name"] == "hand_r"]
    hand = target["nodes"][hand_index]
    skin = source["skins"][rifle["skin"]]
    joint = skin["joints"].index(donor_hand)
    inverse = np.frombuffer(donor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)[joint].T
    primitive, = source["meshes"][rifle["mesh"]]["primitives"]
    attrs = primitive["attributes"]
    joint_accessor = source["accessors"][attrs["JOINTS_0"]]
    joints = np.frombuffer(donor.values(attrs["JOINTS_0"]), {5121: "u1", 5123: "<u2"}[
        joint_accessor["componentType"]]).reshape(-1, 4)
    weights = np.frombuffer(donor.values(attrs["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    if not np.all(joints[weights > 0] == joint) or not np.allclose(weights.sum(axis=1), 1.0):
        raise ValueError("The donor rifle must be rigidly bound to hand_r")
    points = np.frombuffer(donor.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    points = points @ inverse[:3, :3].T + inverse[:3, 3]
    tip = np.asarray(muzzle["translation"])
    center = points.mean(axis=0)
    _, _, axes = np.linalg.svd(points - center, full_matrices=False)
    barrel = axes[0] * np.sign(axes[0] @ (tip - center))
    basis = shooting_hand_basis(actor, hand_index)
    correction, _ = Rotation.align_vectors([basis.T @ [0, .03, 1]], [barrel])
    points = correction.apply(points)
    tip = correction.apply(tip)
    normals = np.frombuffer(donor.values(attrs["NORMAL"]), "<f4").reshape(-1, 3)
    normals = normals @ np.linalg.inv(inverse[:3, :3])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    normals = correction.apply(normals)
    position = actor.add_floats(points.ravel(), len(points), "VEC3")
    target["accessors"][position].update(min=points.min(axis=0).tolist(), max=points.max(axis=0).tolist())
    material = copy_finish(actor, donor, primitive["material"])
    target["materials"][material]["pbrMetallicRoughness"]["baseColorFactor"] = [1, 1, 1, 1]
    mesh = len(target["meshes"])
    target["meshes"].append({"primitives": [{
        "attributes": {"POSITION": position, "NORMAL": actor.add_floats(normals.ravel(), len(normals), "VEC3"),
                       "TEXCOORD_0": actor.copy_accessor(donor, attrs["TEXCOORD_0"])},
        "indices": actor.copy_accessor(donor, primitive["indices"]), "material": material,
    }]})
    hand.setdefault("children", []).extend(range(len(target["nodes"]), len(target["nodes"]) + 2))
    target["nodes"].extend([{"name": rifle["name"], "mesh": mesh},
                            {"name": muzzle["name"], "translation": tip.tolist()}])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("base", "donor", "output"):
        parser.add_argument(path, type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose a new export path on E:")
    actor = Glb(args.base)
    fit(actor, Glb(args.donor))
    actor.save(args.output)
