"""Regrade exposed surfaces while retaining the original map geometry and textures."""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from random import Random
from struct import iter_unpack

from PIL import Image, ImageFilter

from glb_document import Glb


def add_surface_wear(model, name, seed, base, mottling_strength, grain_strength):
    random = Random(seed)
    size = 128
    mottling = Image.frombytes("L", (16, 16), random.randbytes(16 * 16))
    mottling = mottling.resize((size, size), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(2))
    grain = random.randbytes(size * size)
    wear = Image.frombytes("L", (size, size), bytes(
        base + (broad * mottling_strength + fine * grain_strength) // 255
        for broad, fine in zip(mottling.tobytes(), grain, strict=True)
    ))
    encoded = BytesIO()
    wear.convert("RGB").save(encoded, "PNG")
    doc = model.doc
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view = len(doc["bufferViews"])
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getvalue())
    image = len(doc["images"])
    doc["images"].append({"name": name, "bufferView": view, "mimeType": "image/png"})
    texture = len(doc["textures"])
    doc["textures"].append({"source": image, "sampler": 0})
    return texture


def finish_medbay(model, materials):
    """Keep the original upholstery UVs and add worn vinyl grain."""
    texture = add_surface_wear(model, "Medbay upholstery wear", 2085, 145, 70, 26)
    materials["Worn stretcher vinyl"]["pbrMetallicRoughness"].update(
        baseColorFactor=[.058, .104, .093, 1], baseColorTexture={"index": texture},
        metallicFactor=0, roughnessFactor=.94)
    materials["Treatment linen"]["pbrMetallicRoughness"].update(
        baseColorFactor=[.34, .29, .21, 1], baseColorTexture={"index": texture}, roughnessFactor=.96)
    materials["Original interior floor"]["pbrMetallicRoughness"].update(
        baseColorFactor=[.82, .84, .83, 1], metallicFactor=0, roughnessFactor=.95)


def finish_corporate_plaza(model, materials):
    texture = add_surface_wear(model, "Corporate Plaza ceramic wear", 628, 112, 104, 24)
    doc = model.doc
    cladding = materials["Dark ceramic cladding"]
    original = doc["materials"].index(cladding)
    finish = deepcopy(cladding)
    finish["name"] = "Corporate Plaza weathered ceramic"
    finish["pbrMetallicRoughness"].update(
        baseColorFactor=[.093, .115, .142, 1], baseColorTexture={"index": texture},
        metallicFactor=.13, roughnessFactor=.87)
    index = len(doc["materials"])
    doc["materials"].append(finish)
    for side in ("west", "east"):
        for segment in ("north", "middle", "south"):
            tower, = [node for node in doc["nodes"] if node["name"] == f"{side}_tower_{segment}"]
            mesh = tower["mesh"]
            if sum(node.get("mesh") == mesh for node in doc["nodes"]) != 1:
                raise ValueError(f"{tower['name']} must have a dedicated facade mesh")
            shell, = [part for part in doc["meshes"][mesh]["primitives"] if part["material"] == original]
            if "TEXCOORD_0" not in shell["attributes"]:
                raise ValueError(f"{tower['name']} is missing facade UVs")
            shell["material"] = index
    materials["Blue enamel seating"]["pbrMetallicRoughness"].update(
        baseColorFactor=[.060, .19, .23, 1], baseColorTexture={"index": texture}, roughnessFactor=.81)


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


def finish_wasteland_partitions(materials, concrete_tint):
    concrete = materials["Wasteland aged concrete"]
    concrete["pbrMetallicRoughness"]["baseColorFactor"] = concrete_tint
    normal = concrete["normalTexture"]
    top = materials["Original Wasteland wall top artwork"]
    top["normalTexture"] = {**normal, "scale": .34}
    top["pbrMetallicRoughness"]["baseColorFactor"] = [.80, .83, .85, 1]
    cap = materials["Partition cap"]
    cap["normalTexture"] = {**normal, "scale": .36}
    cap["pbrMetallicRoughness"].update(
        baseColorFactor=[.075, .068, .059, 1], metallicFactor=.12, roughnessFactor=.92)


def finish_surfaces(model, map_id):
    materials = {material["name"]: material for material in model.doc["materials"]}
    if map_id == "wasteland_outdoor_02_ashfield_ruins":
        slab = materials["Original ashfield slab surface"]
        concrete = materials["Ruin weathered concrete"]
        slab["pbrMetallicRoughness"].update(baseColorFactor=[.65, .60, .52, 1], roughnessFactor=.94)
        slab["normalTexture"] = {**concrete["normalTexture"], "scale": .24}
        concrete["pbrMetallicRoughness"].update(baseColorFactor=[.60, .55, .46, 1], roughnessFactor=.96)
    elif map_id == "wasteland_inner_03_ruined_clinic":
        finish_wasteland_partitions(materials, [.38, .44, .45, 1])
        concrete = materials["Wasteland aged concrete"]
        worktop = materials["Brushed equipment worktop"]
        worktop["pbrMetallicRoughness"].update(metallicFactor=.35, roughnessFactor=.82)
        worktop["normalTexture"] = {**concrete["normalTexture"], "scale": .26}
    elif map_id == "wasteland_inner_06_maintenance_depot":
        finish_wasteland_partitions(materials, [.51, .47, .40, 1])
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
    elif map_id == "wasteland_inner_11_emergency_medbay":
        finish_medbay(model, materials)
    elif map_id == "wasteland_outdoor_01_dust_road_ambush":
        texture = add_surface_wear(model, "Dust Road weathered canvas", 413, 95, 116, 35)
        for name, color in (
            ("Dust Road faded canvas", [.22, .17, .105, 1]),
            ("Dust Road stained canvas", [.145, .109, .065, 1]),
        ):
            materials[name]["pbrMetallicRoughness"].update(
                baseColorFactor=color, baseColorTexture={"index": texture}, roughnessFactor=.97)
    elif map_id == "wasteland_city_02_burned_market_block":
        texture = add_surface_wear(model, "Burned Market soot and ash", 207, 48, 147, 39)
        materials["Scorched market canvas"]["pbrMetallicRoughness"].update(
            baseColorFactor=[.43, .23, .12, 1], baseColorTexture={"index": texture},
            metallicFactor=0, roughnessFactor=.97)
        for node in model.doc["nodes"]:
            if not node["name"].startswith("Hanging canopy remnants"):
                continue
            for primitive in model.doc["meshes"][node["mesh"]]["primitives"]:
                attributes = primitive["attributes"]
                points = list(iter_unpack("<fff", model.values(attributes["POSITION"])))
                uv = [value for x, y, _ in points for value in (x, y * 2.0)]
                attributes["TEXCOORD_0"] = model.add_floats(uv, len(points), "VEC2")
    elif map_id == "city_exterior_corporate_plaza":
        finish_corporate_plaza(model, materials)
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
