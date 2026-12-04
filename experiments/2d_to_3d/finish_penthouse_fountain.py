"""Fit a low metal nozzle to the existing Penthouse Atrium fountain."""

import argparse
from math import cos, sin, tau
from pathlib import Path

import numpy as np

from glb_document import Glb


def fit_nozzle(model):
    doc = model.doc
    housing, = [node for node in doc["nodes"]
                if node["name"] == "center_fountain central jet housing"]
    materials = {material["name"]: i for i, material in enumerate(doc["materials"])}
    # Radii and heights run from the submerged base to the recessed aperture.
    rings = [(0.36, -.095), (.40, -.06), (.40, -.02), (.32, .025),
             (.24, .034), (.21, .095), (.16, .116), (.112, .116),
             (.077, .105), (.049, .078), (.001, .078)]
    segments = 24
    surfaces = {}
    for band, ((outer, low), (inner, high)) in enumerate(zip(rings, rings[1:])):
        material = ("Console low-light display" if band == 7 else
                    "Partition cap" if band in {0, 8, 9} else "Rail steel")
        vertices, normals = surfaces.setdefault(material, ([], []))
        for segment in range(segments):
            a, b = [tau * index / segments for index in (segment, segment + 1)]
            corners = np.array([(outer*cos(a), low, outer*sin(a)),
                                (outer*cos(b), low, outer*sin(b)),
                                (inner*cos(b), high, inner*sin(b)),
                                (inner*cos(a), high, inner*sin(a))])
            normal = np.cross(corners[3] - corners[0], corners[1] - corners[0])
            normal /= np.linalg.norm(normal)
            for index in (0, 3, 1, 1, 3, 2):
                vertices.extend(corners[index])
                normals.extend(normal)
    primitives = []
    for material, (vertices, normals) in surfaces.items():
        positions = model.add_floats(vertices, len(vertices)//3, "VEC3")
        points = np.reshape(vertices, (-1, 3))
        doc["accessors"][positions].update(min=points.min(axis=0).tolist(),
                                            max=points.max(axis=0).tolist())
        normal_accessor = model.add_floats(normals, len(normals)//3, "VEC3")
        primitives.append({"attributes": {"POSITION": positions, "NORMAL": normal_accessor},
                           "material": materials[material]})
    housing["mesh"] = len(doc["meshes"])
    doc["meshes"].append({"name": "Turned fountain nozzle", "primitives": primitives})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new candidate output path")
    model = Glb(args.source)
    fit_nozzle(model)
    model.save(args.output)
