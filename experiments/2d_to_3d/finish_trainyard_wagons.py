"""Reuse Trainyard's worn steel textures on wagon panels and running gear."""
import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb


def finish_wagon_panels(model):
    materials = model.doc["materials"]
    steel = next(material for material in materials if material["name"] == "Trainyard worn steel")
    plain = next(i for i, material in enumerate(materials) if material["name"] == "Weathered undercarriage")
    names = ("Occludable_wagon_", "Occludable_west_wagon")
    panels = [
        node for node in model.doc["nodes"]
        if node["name"].startswith(tuple(f"Batch_{name}" for name in names))
        and node["name"].endswith("_Weathered undercarriage")
    ]
    if not panels:
        raise ValueError("Expected grouped wagon panels")
    mesh_ids = {node["mesh"] for node in panels}
    if sum(node.get("mesh") in mesh_ids for node in model.doc["nodes"]) != len(panels):
        raise ValueError("Wagon panel meshes must be exclusive to the selected nodes")
    primitives = [primitive for index in mesh_ids for primitive in model.doc["meshes"][index]["primitives"]]
    if any(primitive["material"] != plain or "TEXCOORD_0" not in primitive["attributes"] for primitive in primitives):
        raise ValueError("Expected UV-mapped plain wagon panels")
    finish = deepcopy(steel)
    finish["name"] = "Wagon weathered dark steel"
    finish["pbrMetallicRoughness"]["baseColorFactor"] = [0.58, 0.53, 0.47, 1.0]
    for primitive in primitives:
        primitive["material"] = len(materials)
    materials.append(finish)
    return len(panels)


def finish_running_gear(model):
    materials = model.doc["materials"]
    steel = next(material for material in materials if material["name"] == "Trainyard worn steel")
    index = next(i for i, material in enumerate(materials) if material["name"] == "Trainyard worn wheel steel")
    primitives = [
        primitive for mesh in model.doc["meshes"] for primitive in mesh["primitives"]
        if primitive.get("material") == index
    ]
    if not primitives or any("TEXCOORD_0" not in primitive["attributes"] for primitive in primitives):
        raise ValueError("Expected UV-mapped Trainyard running gear")
    finish = deepcopy(steel["pbrMetallicRoughness"])
    finish["baseColorFactor"] = [0.34, 0.39, 0.43, 1.0]
    finish["metallicFactor"] = 0.35
    materials[index]["pbrMetallicRoughness"] = finish
    return len(primitives)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:" or args.output.exists():
        parser.error("Choose a new candidate path on E:")
    model = Glb(args.source)
    count = finish_wagon_panels(model)
    gear_count = finish_running_gear(model)
    model.save(args.output)
    print(f"Finished {count} wagon meshes and {gear_count} running gear surfaces")
