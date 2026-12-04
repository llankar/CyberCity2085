"""Model a recessed bowl inside the authored Blacksite washbasin footprint."""

import argparse
from pathlib import Path

import numpy as np

from glb_document import Glb


def octagon(x, y, z, chamfer, offset=0.0):
    return np.array([
        (-x + chamfer, y, -z), (-x, y, -z + chamfer),
        (-x, y, z - chamfer), (-x + chamfer, y, z),
        (x - chamfer, y, z), (x, y, z - chamfer),
        (x, y, -z + chamfer), (x - chamfer, y, -z),
    ]) + [0, 0, offset]


def triangles_between(first, second):
    for i in range(len(first)):
        j = (i + 1) % len(first)
        yield first[i], first[j], second[j]
        yield first[i], second[j], second[i]


def set_surface(actor, primitive, triangles):
    corners = np.asarray(list(triangles), dtype=np.float32)
    normals = np.cross(corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0])
    normals /= np.linalg.norm(normals, axis=1, keepdims=True)
    points = corners.reshape(-1, 3)
    normals = np.repeat(normals, 3, axis=0)
    uv = points[:, (0, 2)] / [2.812, 1.916] + .5
    attributes = primitive["attributes"]
    for name, data, kind in (("POSITION", points, "VEC3"), ("NORMAL", normals, "VEC3"), ("TEXCOORD_0", uv, "VEC2")):
        attributes[name] = actor.add_floats(data.ravel(), len(data), kind)
    actor.doc["accessors"][attributes["POSITION"]].update(min=points.min(0).tolist(), max=points.max(0).tolist())
    primitive.pop("indices", None)


def recess(actor):
    doc = actor.doc
    nodes = {node["name"]: node for node in doc["nodes"] if node.get("name", "").startswith("Washbasin ")}
    bowl = doc["meshes"][nodes["Washbasin bowl"]["mesh"]]["primitives"][0]
    inset = doc["meshes"][nodes["Washbasin inset"]["mesh"]]["primitives"][0]
    # Clear the cabinet top at world Y=.82 and retain the original outer extents.
    rings = [
        octagon(1.406, -.054, .958, .09),
        octagon(1.406, .054, .958, .09),
        octagon(.96, .054, .67, .13, .087),
        octagon(.78, -.019, .48, .11, .087),
    ]
    set_surface(actor, bowl, (tri for first, second in zip(rings, rings[1:])
                             for tri in triangles_between(first, second)))
    # Reuse the old inset mesh for the visible floor of the basin.
    nodes["Washbasin inset"]["translation"][1] = nodes["Washbasin bowl"]["translation"][1]
    bottom = rings[-1] - [0, 0, .087]
    set_surface(actor, inset, ((bottom[0], bottom[i], bottom[i + 1]) for i in range(1, len(bottom) - 1)))
    steel = next(m["pbrMetallicRoughness"] for m in doc["materials"] if m["name"] == "Wall269 worn steel PBR")
    bowl["material"] = len(doc["materials"])
    doc["materials"].append({"name": "Matte ceramic basin", "doubleSided": True, "pbrMetallicRoughness": {
        "baseColorFactor": [.37, .44, .47, 1],
        "baseColorTexture": dict(steel["baseColorTexture"]),
        "roughnessFactor": .85, "metallicFactor": .06,
    }})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "cybercity_inner_06_blacksite_lab" or args.output.exists():
        parser.error("Expected Blacksite Lab 06 and a fresh output")
    model = Glb(args.source)
    recess(model)
    model.save(args.output)
