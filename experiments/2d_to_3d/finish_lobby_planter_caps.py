"""Project the original planting bed artwork onto interior vessel tops."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from fit_null_silver_head import add_indices, triangles
from glb_document import Glb


PROFILES = {
    "city_interior_corporate_lobby": ("Original corporate lobby worktop artwork", 7),
    "city_interior_cyber_cafe": ("Original cafe worktop artwork", 2),
    "city_interior_penthouse_atrium": ("Original penthouse worktop artwork", 6),
    "cybercity_inner_10_penthouse_atrium": ("Original penthouse worktop artwork", 2),
}


def project_planter_caps(model, map_id):
    doc = model.doc
    if map_id == "cybercity_inner_10_penthouse_atrium":
        floor, = [node for node in doc["nodes"] if node["name"] == "Atrium upper floor"]
        surface, = doc["meshes"][floor["mesh"]]["primitives"]
        bounds = doc["accessors"][surface["attributes"]["POSITION"]]
        half_width, _, half_depth = bounds["max"]
        if bounds["min"][0] != -half_width or bounds["min"][2] != -half_depth:
            raise ValueError("Expected centered atrium pavement")
    else:
        floor, = [node for node in doc["nodes"] if node["name"] == "Plane"]
        half_width, _, half_depth = floor["scale"]
    material_name, expected_count = PROFILES[map_id]
    artwork, = [i for i, material in enumerate(doc["materials"]) if material["name"] == material_name]
    vessels = [node for node in doc["nodes"] if node["name"].endswith(" vessel")]
    if len(vessels) != expected_count:
        raise ValueError(f"Expected {expected_count} planter vessels on {map_id}, got {len(vessels)}")
    for vessel in vessels:
        mesh = doc["meshes"][vessel["mesh"]]
        side, = mesh["primitives"]
        attributes = side["attributes"]
        points = np.frombuffer(model.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
        faces = triangles(model, side)
        # A rounded bevel stays on the steel trim. Only the flat bed gets the source image.
        top = np.isclose(points[faces, 1], points[:, 1].max()).all(axis=1)
        if not top.any() or top.all():
            raise ValueError(f"{vessel['name']} has no distinct flat top")
        center = np.asarray(vessel["translation"])[[0, 2]]
        uv = (points[:, (0, 2)] + center) / (2 * half_width, 2 * half_depth) + .5
        cap = deepcopy(side)
        cap["indices"] = add_indices(model, faces[top])
        cap["material"] = artwork
        cap["attributes"]["TEXCOORD_0"] = model.add_floats(uv.ravel(), len(uv), "VEC2")
        side["indices"] = add_indices(model, faces[~top])
        mesh["primitives"].append(cap)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    project_planter_caps(model, args.source.stem)
    model.save(args.output)
