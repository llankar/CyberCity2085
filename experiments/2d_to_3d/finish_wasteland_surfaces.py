"""Regrade exposed surfaces while retaining the original map geometry and textures."""
import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb


def finish_tub(doc, concrete_normal):
    tub, = [node for node in doc["nodes"] if node["name"] == "Tub enamel shell"]
    mesh = tub["mesh"]
    if sum(node.get("mesh") == mesh for node in doc["nodes"]) != 1:
        raise ValueError("The tub shell must have a dedicated mesh")
    shell, = doc["meshes"][mesh]["primitives"]
    finish = deepcopy(doc["materials"][shell["material"]])
    if finish["name"] != "Treatment linen" or "TEXCOORD_0" not in shell["attributes"]:
        raise ValueError("Unexpected tub enamel shell")
    finish["name"] = "Safehouse worn tub enamel"
    finish["normalTexture"] = {**concrete_normal, "scale": .34}
    finish["pbrMetallicRoughness"].update(baseColorFactor=[.40, .49, .43, 1], roughnessFactor=.80)
    shell["material"] = len(doc["materials"])
    doc["materials"].append(finish)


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
    elif map_id in {"wasteland_inner_01_abandoned_safehouse", "wasteland_inner_10_detention_block"}:
        concrete_normal = materials["Wasteland aged concrete"]["normalTexture"]
        wall_top = materials["Original Wasteland wall top artwork"]
        wall_top["normalTexture"] = {**concrete_normal, "scale": .30}
        wall_top["pbrMetallicRoughness"]["baseColorFactor"] = [.80, .83, .85, 1]
        cap = materials["Partition cap"]
        cap["normalTexture"] = {**concrete_normal, "scale": .32}
        cap["pbrMetallicRoughness"].update(baseColorFactor=[.075, .068, .059, 1], roughnessFactor=.89)
        worktop = materials["Brushed equipment worktop"]
        worktop["normalTexture"] = {**concrete_normal, "scale": .23}
        worktop["pbrMetallicRoughness"].update(metallicFactor=.35, roughnessFactor=.84)
        if map_id == "wasteland_inner_01_abandoned_safehouse":
            finish_tub(model.doc, concrete_normal)
            upholstery = materials["Safehouse worn upholstery"]
            upholstery["normalTexture"] = {**concrete_normal, "scale": .20}
    elif map_id == "wasteland_inner_09_underground_market":
        concrete_normal = materials["Wasteland aged concrete"]["normalTexture"]
        worktop = materials["Original underground market worktop artwork"]
        worktop["normalTexture"] = {**concrete_normal, "scale": .22}
        worktop["pbrMetallicRoughness"].update(baseColorFactor=[.78, .77, .70, 1], roughnessFactor=.92)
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
