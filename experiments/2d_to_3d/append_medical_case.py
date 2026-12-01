"""Embed the painted medical case on an existing humanoid hand joint."""
import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from glb_document import Glb


def attach(actor, case):
    doc, source = actor.doc, case.doc
    hand, = [node for node in doc["nodes"] if node.get("name") == "hand_r"]
    if any(node.get("name") == "EquipmentHeal_MedicalCase" for node in doc["nodes"]):
        raise ValueError("Medical case already present")
    offsets = {key: len(doc.setdefault(key, [])) for key in
               ("bufferViews", "accessors", "images", "samplers", "textures", "materials", "meshes")}
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    start = len(actor.bin)
    actor.bin.extend(case.bin)
    model = deepcopy(source)
    for view in model["bufferViews"]:
        view["byteOffset"] = start + view.get("byteOffset", 0)
    for accessor in model["accessors"]:
        accessor["bufferView"] += offsets["bufferViews"]
    for image in model["images"]:
        image["bufferView"] += offsets["bufferViews"]
    for texture in model["textures"]:
        texture["sampler"] += offsets["samplers"]
        texture["source"] += offsets["images"]
    for material in model["materials"]:
        pbr = material["pbrMetallicRoughness"]
        for texture in (material["normalTexture"], pbr["baseColorTexture"], pbr["metallicRoughnessTexture"]):
            texture["index"] += offsets["textures"]
    for mesh in model["meshes"]:
        for primitive in mesh["primitives"]:
            primitive["indices"] += offsets["accessors"]
            primitive["material"] += offsets["materials"]
            primitive["attributes"] = {
                key: value + offsets["accessors"] for key, value in primitive["attributes"].items()
            }
    for key in offsets:
        doc[key].extend(model[key])
    handle, = [node for node in source["nodes"] if node["name"].endswith("_handle")]
    attributes = source["meshes"][handle["mesh"]]["primitives"][0]["attributes"]
    points = np.frombuffer(case.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    center = (points.min(0) + points.max(0)) * 0.5
    scale = 0.72
    anchor = np.array([0.0, 0.055, 0.0])
    parent = len(doc["nodes"])
    hand.setdefault("children", []).append(parent)
    doc["nodes"].append({
        "name": "EquipmentHeal_MedicalCase", "scale": [scale] * 3,
        "translation": (anchor - center * scale).tolist(),
        "children": list(range(parent + 1, parent + 1 + len(model["nodes"]))),
    })
    for node in model["nodes"]:
        node["mesh"] += offsets["meshes"]
        doc["nodes"].append(node)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("actor", "case", "output"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write the candidate GLB on E:")
    actor = Glb(args.actor)
    attach(actor, Glb(args.case))
    actor.save(args.output)
