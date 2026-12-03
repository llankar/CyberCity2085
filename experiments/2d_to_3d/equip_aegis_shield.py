"""Fit the authored Raider shield mesh and a cannon socket to Aegis."""
import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from append_agent_cover import pose
from glb_document import Glb
from gltf_pose import decompose, matrix_trs


def equip(armor_path, donor_path, target_path):
    armor, donor = Glb(armor_path), Glb(donor_path)
    doc, source = armor.doc, donor.doc
    nodes = doc["nodes"]
    parents = {child: index for index, node in enumerate(nodes) for child in node.get("children", [])}
    idle = pose(armor, "Idle")

    def world(index):
        node = nodes[index]
        local = matrix_trs(
            idle.get((index, "translation"), node.get("translation", [0, 0, 0])),
            idle.get((index, "rotation"), node.get("rotation", [0, 0, 0, 1])),
            idle.get((index, "scale"), node.get("scale", [1, 1, 1])),
        )
        return world(parents[index]) @ local if index in parents else local

    def attach(bone, name, transform, **data):
        index = next(i for i, node in enumerate(nodes) if node["name"] == bone)
        translation, rotation, scale, _ = decompose(np.linalg.solve(world(index), transform))
        nodes[index].setdefault("children", []).append(len(nodes))
        nodes.append(dict(name=name, translation=translation, rotation=rotation, scale=scale, **data))

    # Copy the donor shield primitive and texture, retaining its original UVs.
    prop = next(node for node in source["nodes"] if node["name"] == "RaiderShield")
    primitive, = source["meshes"][prop["mesh"]]["primitives"]
    copied_views = {}

    def copy_view(index):
        if index not in copied_views:
            view = deepcopy(source["bufferViews"][index])
            start = view.get("byteOffset", 0)
            armor.bin.extend(b"\0" * (-len(armor.bin) % 4))
            view["byteOffset"] = len(armor.bin)
            armor.bin.extend(donor.bin[start:start + view["byteLength"]])
            copied_views[index] = len(doc["bufferViews"])
            doc["bufferViews"].append(view)
        return copied_views[index]

    def copy_accessor(index):
        item = deepcopy(source["accessors"][index])
        item["bufferView"] = copy_view(item["bufferView"])
        doc["accessors"].append(item)
        return len(doc["accessors"]) - 1

    paint = deepcopy(source["materials"][primitive["material"]]["pbrMetallicRoughness"])
    texture = source["textures"][paint["baseColorTexture"]["index"]]
    image = deepcopy(source["images"][texture["source"]])
    image["bufferView"] = copy_view(image["bufferView"])
    doc["images"].append(image)
    doc["textures"].append({"source": len(doc["images"]) - 1})
    paint["baseColorTexture"]["index"] = len(doc["textures"]) - 1
    paint["metallicFactor"] = 0.38
    material = len(doc["materials"])
    doc["materials"].append({"name": "Aegis shield plate", "pbrMetallicRoughness": paint, "doubleSided": True})

    attributes = {key: copy_accessor(primitive["attributes"][key]) for key in ("POSITION", "NORMAL", "TEXCOORD_0")}
    mesh = len(doc["meshes"])
    doc["meshes"].append({"primitives": [{
        "attributes": attributes, "indices": copy_accessor(primitive["indices"]), "material": material,
    }]})
    bounds = doc["accessors"][attributes["POSITION"]]
    center = (np.array(bounds["min"]) + bounds["max"]) * 0.5
    scale = np.array([1.30, 1.24, 1.0])
    shield = matrix_trs(np.array([-0.77, 1.02, 0.23]) - center * scale, [0, 0, 0, 1], scale)
    attach("forearm.R", "AegisShield", shield, mesh=mesh)
    muzzle = matrix_trs([0.65, 0.73, 0.44], [0, 0, 0, 1], [1, 1, 1])
    attach("forearm.L", "WeaponMuzzle", muzzle)
    armor.save(target_path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ("armor", "donor", "target"):
        parser.add_argument(argument, type=Path)
    args = parser.parse_args()
    equip(args.armor, args.donor, args.target)
