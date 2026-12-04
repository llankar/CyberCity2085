"""Merge a fitted carbine and its firing clip into the pistol-equipped Rook."""

import argparse
from copy import deepcopy
from pathlib import Path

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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for path in ("base", "candidate", "output"):
        parser.add_argument(path, type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.base.resolve(), args.candidate.resolve()):
        parser.error("Choose a separate output path")
    rook = Glb(args.base)
    merge(rook, Glb(args.candidate))
    rook.save(args.output)
