"""Grade ground materials while preserving their baked illumination details."""
import argparse
from pathlib import Path

from glb_document import Glb


PROFILES = {
    "city_interior_research_lab": ("OriginalFloor", "Original laboratory floor", [.62, .60, .52, 1], .79),
    "city_interior_police_records": ("Plane", "Original interior floor", [.49, .55, .63, 1], .88),
    "city_interior_medical_clinic": ("Plane", "Original interior floor", [.70, .69, .66, 1], .93),
    "city_interior_control_center": ("Plane", "Original interior floor", [.73, .71, .66, 1], .91),
    "wasteland_inner_03_ruined_clinic": ("Plane", "Original interior floor", [.63, .64, .62, 1], .92),
    "wasteland_city_05_scavenger_plaza": ("Plane", "Original avenue pavement", [.67, .69, .71, 1], .93),
}


def grade_floor(model, map_id):
    node_name, material_name, color, roughness = PROFILES[map_id]
    doc = model.doc
    ground, = [node for node in doc["nodes"] if node.get("name") == node_name]
    surface, = doc["meshes"][ground["mesh"]]["primitives"]
    index = surface["material"]
    material = doc["materials"][index]
    if material["name"] != material_name or sum(
        part.get("material") == index for mesh in doc["meshes"] for part in mesh["primitives"]
    ) != 1:
        raise ValueError(f"{map_id} has an unexpected or shared floor material")
    material["pbrMetallicRoughness"].update(baseColorFactor=color, roughnessFactor=roughness)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    grade_floor(model, args.source.stem)
    model.save(args.output)
