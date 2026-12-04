"""Project the original planting bed artwork onto the lobby vessel tops."""

import argparse
from copy import deepcopy
from pathlib import Path

import numpy as np

from fit_null_silver_head import add_indices, triangles
from glb_document import Glb


def project_planter_caps(model):
    doc = model.doc
    floor, = [node for node in doc["nodes"] if node["name"] == "Plane"]
    half_width, _, half_depth = floor["scale"]
    artwork, = [i for i, material in enumerate(doc["materials"])
                if material["name"] == "Original corporate lobby worktop artwork"]
    vessels = [node for node in doc["nodes"] if node["name"].endswith(" vessel")]
    if len(vessels) != 7:
        raise ValueError(f"Expected seven planter vessels, got {len(vessels)}")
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
    project_planter_caps(model)
    model.save(args.output)
