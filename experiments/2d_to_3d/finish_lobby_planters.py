"""Reuse Civic Center leaf geometry in surveyed interior planters."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from glb_document import Glb


PROFILES = {
    "city_interior_corporate_lobby": ("Indoor foliage", 21),
    "city_interior_cyber_cafe": ("Indoor foliage", 6),
    "city_interior_penthouse_atrium": ("Atrium deep foliage", 18),
    "cybercity_inner_10_penthouse_atrium": ("Atrium deep foliage", 6),
}


def replace_foliage(lobby, civic, map_id):
    doc = lobby.doc
    old_material, expected_count = PROFILES[map_id]
    donor, = [node for node in civic.doc["nodes"] if node["name"] == "monument_planter foliage"]
    mesh = deepcopy(civic.doc["meshes"][donor["mesh"]])
    patches = []
    for primitive in mesh["primitives"]:
        positions = civic.values(primitive["attributes"]["POSITION"])
        patches.append(np.frombuffer(positions, "<f4").reshape(-1, 3))
    points = np.concatenate(patches)
    mesh["primitives"].extend(deepcopy(mesh["primitives"]))
    low, high = points.min(axis=0), points.max(axis=0)
    size = high - low
    turn = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])
    for index, (primitive, patch) in enumerate(zip(mesh["primitives"], patches * 2, strict=True)):
        mapped = (patch - low) / size * 2 - 1
        inner = index >= len(patches)
        if inner:
            mapped = mapped @ turn * .76
            mapped[:, 1] -= .16
        attributes = primitive["attributes"]
        attributes["POSITION"] = lobby.add_floats(mapped.ravel(), len(mapped), "VEC3")
        doc["accessors"][attributes["POSITION"]].update(
            min=mapped.min(axis=0).tolist(), max=mapped.max(axis=0).tolist())
        normals = np.frombuffer(civic.values(attributes["NORMAL"]), "<f4").reshape(-1, 3) * size
        if inner:
            normals = normals @ turn
        normals /= np.linalg.norm(normals, axis=1, keepdims=True)
        attributes["NORMAL"] = lobby.add_floats(normals.ravel(), len(normals), "VEC3")
        if "indices" in primitive:
            primitive["indices"] = lobby.copy_accessor(civic, primitive["indices"])
        if inner:
            primitive["material"] = mesh["primitives"][index - len(patches)]["material"]
        else:
            material = deepcopy(civic.doc["materials"][primitive["material"]])
            material["doubleSided"] = True
            primitive["material"] = len(doc["materials"])
            doc["materials"].append(material)
    mesh["name"] = "Corporate lobby layered foliage" if map_id == "city_interior_corporate_lobby" else "Interior layered foliage"
    foliage_index = next(i for i, material in enumerate(doc["materials"]) if material["name"] == old_material)
    shrub_index = len(doc["meshes"])
    targets = [node for node in doc["nodes"] if "mesh" in node and " foliage" in node["name"]
               and all(part["material"] == foliage_index for part in doc["meshes"][node["mesh"]]["primitives"])]
    if len(targets) != expected_count:
        raise ValueError(f"Expected {expected_count} shrubs on {map_id}, got {len(targets)}")
    doc["meshes"].append(mesh)
    for shrub in targets:
        shrub["mesh"] = shrub_index


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lobby", type=Path)
    parser.add_argument("civic", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    lobby = Glb(args.lobby)
    replace_foliage(lobby, Glb(args.civic), args.lobby.stem)
    lobby.save(args.output)
