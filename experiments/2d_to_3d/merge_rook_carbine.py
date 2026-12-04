"""Merge a fitted carbine and its firing clip into the pistol-equipped Rook."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from equip_rook_candidate import copy_finish
from glb_document import Glb


def merge(actor: Glb, candidate: Glb) -> None:
    target, source = actor.doc, candidate.doc
    names = {node["name"]: index for index, node in enumerate(target["nodes"])}
    donor_names = {node["name"]: index for index, node in enumerate(source["nodes"])}
    hand = target["nodes"][names["DEF-hand.R"]]["children"]
    rifle_node = source["nodes"][donor_names["EquipmentDrawn_CarbineStudy"]]
    primitive, = source["meshes"][rifle_node["mesh"]]["primitives"]
    rifle = deepcopy(primitive)
    rifle["attributes"] = {
        key: actor.copy_accessor(candidate, index) for key, index in primitive["attributes"].items()
    }
    rifle["indices"] = actor.copy_accessor(candidate, primitive["indices"])
    rifle["material"] = copy_finish(actor, candidate, primitive["material"])
    hand.append(len(target["nodes"]))
    target["nodes"].append({"name": "EquipmentCarbine_Rook", "mesh": len(target["meshes"])})
    target["meshes"].append({"primitives": [rifle]})
    for original, renamed in (("WeaponMuzzle", "CarbineMuzzle"),
                              ("CarbineSupportStudy", "CarbineSupportStudy")):
        hand.append(len(target["nodes"]))
        node = source["nodes"][donor_names[original]]
        target["nodes"].append({"name": renamed, "translation": node["translation"]})
    clip = deepcopy(next(clip for clip in source["animations"] if clip["name"] == "Shoot"))
    clip["name"] = "CarbineFire"
    accessors = {}
    for channel in clip["channels"]:
        bone = channel["target"]
        bone["node"] = names[source["nodes"][bone["node"]]["name"]]
    for sampler in clip["samplers"]:
        for field in ("input", "output"):
            index = sampler[field]
            if index not in accessors:
                accessors[index] = actor.copy_accessor(candidate, index)
            sampler[field] = accessors[index]
    target["animations"].append(clip)


def add_short_blade(actor: Glb) -> None:
    """Derive a compact mono-blade from the authored katana mesh."""
    doc = actor.doc
    katana_index, katana = next(
        (index, node) for index, node in enumerate(doc["nodes"])
        if node["name"] == "EquipmentMelee_Katana"
    )
    parent = next(node for node in doc["nodes"] if katana_index in node.get("children", []))
    blade = deepcopy(doc["meshes"][katana["mesh"]]["primitives"][0])
    attributes = blade["attributes"]
    points = np.frombuffer(actor.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    normals = np.frombuffer(actor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3)
    axis = np.linalg.svd(points - points.mean(axis=0), full_matrices=False)[2][0]
    shorten = np.eye(3) - .70 * np.outer(axis, axis)
    grip = points[np.argsort(np.linalg.norm(points, axis=1))[:24]].mean(axis=0)
    points = (points - grip) @ shorten.T + grip
    normals = normals @ np.linalg.inv(shorten)
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    attributes["POSITION"] = actor.add_floats(points.ravel(), len(points), "VEC3")
    doc["accessors"][attributes["POSITION"]].update(
        min=points.min(axis=0).tolist(), max=points.max(axis=0).tolist())
    attributes["NORMAL"] = actor.add_floats(normals.ravel(), len(normals), "VEC3")
    parent["children"].append(len(doc["nodes"]))
    doc["nodes"].append({"name": "EquipmentKnife_MonoKnife", "mesh": len(doc["meshes"])})
    doc["meshes"].append({"primitives": [blade]})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("base", "candidate", "output"):
        parser.add_argument(path, type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.base.resolve(), args.candidate.resolve()):
        parser.error("Choose a separate output path")
    rook = Glb(args.base)
    merge(rook, Glb(args.candidate))
    add_short_blade(rook)
    rook.save(args.output)
