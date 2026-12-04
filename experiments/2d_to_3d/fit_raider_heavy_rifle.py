"""Fit the recovered Raider rifle to the current Heavy as a rigid hand prop."""
import argparse
from pathlib import Path

import numpy as np
from scipy.spatial.transform import Rotation

from equip_rook_candidate import copy_finish
from finish_faction_human_snipers import fit_arm, shoot_tracks, shoot_transforms, shooting_hand_basis
from glb_document import Glb


def fit(actor: Glb, donor: Glb, two_handed: bool = False, scavenger: bool = False) -> None:
    target, source = actor.doc, donor.doc
    rifle_name = "ScavengerRifle" if scavenger else "EquipmentDrawn_RaiderRifle"
    rifle, = [node for node in source["nodes"] if node["name"] == rifle_name]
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
    if scavenger:
        # The recovered rigid donor was exported with its barrel pointing down.
        axial = points @ np.array([0, -.82, .57])
        tip = points[axial >= axial.max() - .02].mean(axis=0)
        tip = inverse[:3, :3] @ tip + inverse[:3, 3]
    else:
        muzzle, = [node for node in source["nodes"] if node["name"] == "WeaponMuzzle"]
        tip = np.asarray(muzzle["translation"])
    points = points @ inverse[:3, :3].T + inverse[:3, 3]
    center = points.mean(axis=0)
    _, _, axes = np.linalg.svd(points - center, full_matrices=False)
    barrel = axes[0] * np.sign(axes[0] @ (tip - center))
    basis = shooting_hand_basis(actor, hand_index)
    correction, _ = Rotation.align_vectors([basis.T @ [0, .03, 1]], [barrel])
    points = correction.apply(points)
    tip = correction.apply(tip)
    if two_handed:
        # Locate the receiver and underside of the fore-end in the firing pose.
        aimed = points @ basis.T
        receiver = aimed[abs(aimed[:, 2] - .10) < .035]
        fore_end = aimed[abs(aimed[:, 2] - .20) < .035]
        grip = np.array([np.median(receiver[:, 0]), np.quantile(receiver[:, 1], .23), .10])
        offset = basis.T @ (np.array([.008, .035, .045]) - grip)
        points += offset
        tip += offset
        socket = basis.T @ np.array([np.quantile(fore_end[:, 0], .78),
                                      np.quantile(fore_end[:, 1], .15) - .025, .20]) + offset
        tracks = shoot_tracks(actor)
        # Bring the trigger hand towards the sternum so the left arm can reach.
        fit_arm(actor, tracks, "r", lambda world: world(hand_index)[:3, 3] + [.14, -.04, -.07])
        tracks = shoot_tracks(actor)
        fit_arm(actor, tracks, "l", lambda world: (world(hand_index) @ np.append(socket, 1))[:3])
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
    mounted_name = "EquipmentDrawn_ScavengerRifle" if scavenger else rifle_name
    target["nodes"].extend([{"name": mounted_name, "mesh": mesh},
                            {"name": "WeaponMuzzle", "translation": tip.tolist()}])
    if two_handed:
        hand["children"].append(len(target["nodes"]))
        target["nodes"].append({"name": "RifleSupportWrist", "translation": socket.tolist()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("base", "donor", "output"):
        parser.add_argument(path, type=Path)
    parser.add_argument("--two-handed", action="store_true", help="Fit the clean Raider body's firing grip")
    parser.add_argument("--scavenger", action="store_true", help="Use the recovered Scavenger rifle donor")
    args = parser.parse_args()
    if args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose a new export path on E:")
    actor = Glb(args.base)
    fit(actor, Glb(args.donor), args.two_handed, args.scavenger)
    actor.save(args.output)
