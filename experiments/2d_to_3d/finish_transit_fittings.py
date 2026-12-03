"""Weather tunnel and interchange cabinets and caps using their embedded steel."""

import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb

SURFACES = {"Interior service steel", "Partition cap", "Equipment enamel"}


def finish(glb: Glb, subway_caps: bool = False) -> int:
    materials = glb.doc["materials"]
    steel = next(material["pbrMetallicRoughness"] for material in materials
                 if material["name"] == "Wall269 worn steel PBR")
    finishes = {}
    changed = 0
    mesh_ids = range(len(glb.doc["meshes"]))
    surfaces = SURFACES
    if subway_caps:
        mesh_ids = sorted({node["mesh"] for node in glb.doc["nodes"]
                           if node.get("name", "").startswith("Batch_Occludable_column_")})
        surfaces = {"Brushed stair nosing"}
    for mesh_id in mesh_ids:
        mesh = glb.doc["meshes"][mesh_id]
        for primitive in mesh["primitives"]:
            index = primitive["material"]
            material = materials[index]
            if material["name"] not in surfaces or "TEXCOORD_0" not in primitive["attributes"]:
                continue
            if index not in finishes:
                worn = deepcopy(material)
                worn["name"] += " weathered"
                pbr = worn["pbrMetallicRoughness"]
                pbr["baseColorFactor"] = [value ** 0.42 for value in pbr["baseColorFactor"][:3]] + [1]
                pbr["baseColorTexture"] = dict(steel["baseColorTexture"])
                pbr["metallicRoughnessTexture"] = dict(steel["metallicRoughnessTexture"])
                pbr["roughnessFactor"] = 1.0
                finishes[index] = len(materials)
                materials.append(worn)
            primitive["material"] = finishes[index]
            changed += 1
    if not changed:
        raise ValueError("No UV-mapped transit fittings found")
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--subway-caps", action="store_true")
    args = parser.parse_args()
    model = Glb(args.source)
    print(f"Finished {finish(model, args.subway_caps)} transit surfaces")
    model.save(args.output)
