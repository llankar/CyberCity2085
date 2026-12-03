"""Reduce Salt Flat Ambush ground glare while retaining its painted fractures."""
import argparse
from pathlib import Path

from glb_document import Glb


def grade_salt_ground(model):
    doc = model.doc
    ground, = [node for node in doc["nodes"] if node.get("name") == "Plane"]
    surface, = doc["meshes"][ground["mesh"]]["primitives"]
    material_index = surface["material"]
    material = doc["materials"][material_index]
    if material["name"] != "Original avenue pavement":
        raise ValueError(f"Unexpected salt ground material: {material['name']}")
    if sum(primitive.get("material") == material_index for mesh in doc["meshes"]
           for primitive in mesh["primitives"]) != 1:
        raise ValueError("The salt ground material is shared with another mesh")
    material["pbrMetallicRoughness"]["baseColorFactor"] = [.50, .56, .63, 1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    grade_salt_ground(model)
    model.save(args.output)
