"""Grade rooftop canyon retaining walls without changing the walking deck."""
import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb


def grade_rooftop_walls(model):
    doc = model.doc
    wall, = [node for node in doc["nodes"] if node.get("name") == "Rooftop canyon retaining walls"]
    primitives = doc["meshes"][wall["mesh"]]["primitives"]
    original = {primitive["material"] for primitive in primitives}
    material_id, = original
    material = deepcopy(doc["materials"][material_id])
    if material["name"] != "Industrial weathered concrete":
        raise ValueError(f"Unexpected wall material: {material['name']}")
    if any(node.get("mesh") == wall["mesh"] for node in doc["nodes"] if node is not wall):
        raise ValueError("The retaining wall mesh must be unique before assigning its finish")
    material["name"] = "Rooftop weathered blue-grey concrete"
    material["pbrMetallicRoughness"]["baseColorFactor"] = [.39, .50, .59, 1]
    wall_material = len(doc["materials"])
    doc["materials"].append(material)
    for primitive in primitives:
        primitive["material"] = wall_material


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    grade_rooftop_walls(model)
    model.save(args.output)
