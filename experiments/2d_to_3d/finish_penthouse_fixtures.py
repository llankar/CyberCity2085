"""Give the Penthouse beds and tubs distinct finishes using embedded materials."""

import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb


def finish_fixtures(doc):
    materials = doc["materials"]
    by_name = {material["name"]: i for i, material in enumerate(materials)}
    linen = by_name["Treatment linen"]
    steel = by_name["Interior service steel"]
    profiles = {
        "bed": {linen: ("Slate bedding", [.13, .17, .18, 1], 0, .92)},
        "bath": {
            linen: ("Smoke porcelain", [.17, .23, .25, 1], .05, .39),
            steel: ("Deep glazed porcelain", [.062, .103, .117, 1], .12, .26),
        },
    }
    nodes = doc["nodes"]
    for kind, profile in profiles.items():
        replacements = {}
        for material, (name, color, metallic, roughness) in profile.items():
            finish = deepcopy(materials[material])
            finish["name"] = name
            finish["pbrMetallicRoughness"].update(
                baseColorFactor=color, metallicFactor=metallic, roughnessFactor=roughness)
            replacements[material] = len(materials)
            materials.append(finish)
        changed = set()
        for suffix in ("sw", "se"):
            group, = [node for node in nodes if node.get("name") == f"Occludable_{kind}_{suffix}"]
            for index in group["children"]:
                mesh_id = nodes[index]["mesh"]
                if mesh_id in changed:
                    continue
                changed.add(mesh_id)
                for part in doc["meshes"][mesh_id]["primitives"]:
                    part["material"] = replacements.get(part["material"], part["material"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new candidate output path")
    model = Glb(args.source)
    finish_fixtures(model.doc)
    model.save(args.output)
