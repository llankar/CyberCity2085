"""Regrade exposed surfaces while retaining the original map geometry and textures."""
import argparse
from pathlib import Path

from glb_document import Glb


def finish_surfaces(model, map_id):
    materials = {material["name"]: material for material in model.doc["materials"]}
    if map_id == "wasteland_outdoor_02_ashfield_ruins":
        slab = materials["Original ashfield slab surface"]
        concrete = materials["Ruin weathered concrete"]
        slab["pbrMetallicRoughness"].update(baseColorFactor=[.65, .60, .52, 1], roughnessFactor=.94)
        slab["normalTexture"] = {**concrete["normalTexture"], "scale": .24}
        concrete["pbrMetallicRoughness"].update(baseColorFactor=[.60, .55, .46, 1], roughnessFactor=.96)
    elif map_id == "wasteland_inner_03_ruined_clinic":
        concrete = materials["Wasteland aged concrete"]
        concrete["pbrMetallicRoughness"]["baseColorFactor"] = [.52, .55, .56, 1]
        worktop = materials["Brushed equipment worktop"]
        worktop["pbrMetallicRoughness"].update(metallicFactor=.35, roughnessFactor=.82)
        worktop["normalTexture"] = {**concrete["normalTexture"], "scale": .26}
    else:
        raise ValueError(f"No surface finish for {map_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    finish_surfaces(model, args.source.stem)
    model.save(args.output)
