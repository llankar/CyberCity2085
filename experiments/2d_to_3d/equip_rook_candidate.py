"""Fit the production pistol and katana to the red-haired Rook candidate."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from append_agent_hit import clip_tracks, samples
from finish_faction_human_snipers import shoot_transforms
from glb_document import COMPONENTS, Glb


def hand_basis(actor, hand, clip, time):
    tracks = {
        (target["node"], target["path"]): (
            sampler, samples(actor, sampler["input"]),
            np.asarray(samples(actor, sampler["output"])).reshape(
                -1, COMPONENTS[actor.doc["accessors"][sampler["output"]]["type"]]),
        )
        for target, sampler in clip_tracks(actor, clip)
    }
    return shoot_transforms(actor, tracks, time)(hand)[:3, :3]


def copy_finish(actor, donor, index):
    finish = deepcopy(donor.doc["materials"][index])
    color = finish["pbrMetallicRoughness"]["baseColorTexture"]
    source = donor.doc["textures"][color["index"]]["source"]
    image = deepcopy(donor.doc["images"][source])
    view = deepcopy(donor.doc["bufferViews"][image["bufferView"]])
    start = view.get("byteOffset", 0)
    actor.bin.extend(b"\0" * (-len(actor.bin) % 4))
    view["byteOffset"] = len(actor.bin)
    actor.bin.extend(donor.bin[start:start + view["byteLength"]])
    image["bufferView"] = len(actor.doc["bufferViews"])
    actor.doc["bufferViews"].append(view)
    textures = actor.doc.setdefault("textures", [])
    images = actor.doc.setdefault("images", [])
    materials = actor.doc.setdefault("materials", [])
    color["index"] = len(textures)
    textures.append({"source": len(images)})
    images.append(image)
    materials.append(finish)
    return len(materials) - 1


def equip(actor: Glb, donor: Glb) -> int:
    source, target = donor.doc, actor.doc
    donor_hand = next(i for i, node in enumerate(source["nodes"]) if node.get("name") == "hand_r")
    hand = next(i for i, node in enumerate(target["nodes"]) if node.get("name") == "DEF-hand.R")
    skin, = source["skins"]
    joint = skin["joints"].index(donor_hand)
    bind = np.frombuffer(donor.values(skin["inverseBindMatrices"]), "<f4").reshape(-1, 4, 4)[joint].T
    corrections = {
        clip: np.linalg.solve(hand_basis(actor, hand, clip, time),
                              hand_basis(donor, donor_hand, clip, time))
        for clip, time in (("Shoot", .22), ("Melee", .5))
    }
    children = target["nodes"][hand].setdefault("children", [])
    finishes = {}
    count = 0
    for node in source["nodes"]:
        name = node.get("name", "")
        if not name.startswith(("EquipmentDrawn_", "EquipmentMelee_")):
            continue
        primitive, = source["meshes"][node["mesh"]]["primitives"]
        attributes = primitive["attributes"]
        correction = corrections["Shoot" if name.startswith("EquipmentDrawn_") else "Melee"]
        local = correction @ bind[:3, :3]
        position = np.frombuffer(donor.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
        position = position @ local.T + correction @ bind[:3, 3]
        normal = np.frombuffer(donor.values(attributes["NORMAL"]), "<f4").reshape(-1, 3)
        normal = normal @ np.linalg.inv(local)
        normal /= np.linalg.norm(normal, axis=1, keepdims=True)
        position_index = actor.add_floats(position.ravel(), len(position), "VEC3")
        target["accessors"][position_index].update(min=position.min(0).tolist(), max=position.max(0).tolist())
        index = primitive["material"]
        if index not in finishes:
            finishes[index] = copy_finish(actor, donor, index)
        children.append(len(target["nodes"]))
        target["nodes"].append({"name": name, "mesh": len(target["meshes"])})
        target["meshes"].append({"primitives": [{
            "attributes": {"POSITION": position_index, "NORMAL": actor.add_floats(normal.ravel(), len(normal), "VEC3"),
                           "TEXCOORD_0": actor.copy_accessor(donor, attributes["TEXCOORD_0"])},
            "indices": actor.copy_accessor(donor, primitive["indices"]), "material": finishes[index],
        }]})
        count += 1
    if not count:
        raise ValueError("No hand equipment found on donor")
    muzzle = next(node for node in source["nodes"] if node.get("name") == "WeaponMuzzle")
    children.append(len(target["nodes"]))
    target["nodes"].append({"name": "WeaponMuzzle",
                            "translation": (corrections["Shoot"] @ muzzle["translation"]).tolist()})
    return count


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("donor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.candidate)
    print(f"Mounted {equip(model, Glb(args.donor))} prop meshes")
    model.save(args.output)
