"""Grade the laboratory floors while preserving their baked illumination details."""
import argparse
from pathlib import Path

from glb_document import Glb


def grade_lab_floor(model):
    doc = model.doc
    ground, = [node for node in doc["nodes"] if node.get("name") == "OriginalFloor"]
    surface, = doc["meshes"][ground["mesh"]]["primitives"]
    index = surface["material"]
    material = doc["materials"][index]
    if material["name"] != "Original laboratory floor" or sum(
        part.get("material") == index for mesh in doc["meshes"] for part in mesh["primitives"]
    ) != 1:
        raise ValueError("Unexpected or shared laboratory floor material")
    material["pbrMetallicRoughness"].update(baseColorFactor=[.62, .60, .52, 1], roughnessFactor=.79)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    grade_lab_floor(model)
    model.save(args.output)
