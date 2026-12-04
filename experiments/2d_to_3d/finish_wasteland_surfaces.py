"""Regrade exposed surfaces while retaining the original map geometry and textures."""
import argparse
import json
from copy import deepcopy
from io import BytesIO
from pathlib import Path
from random import Random
from struct import iter_unpack

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from glb_document import Glb
from finish_cafe_floor import replace_floor_image
from prepare_floor248 import (
    CRATERED_ROAD_WRECK_DONORS, restore_bunker_sandbag_floor, restore_cratered_skiff_water,
    restore_convoy_truck_paving, restore_donor_pavement, restore_metro_kiosk_floor,
    restore_factory_equipment_paving, restore_inner_server_room_paving, restore_inner_warehouse_paving,
    restore_data_vault_core_floor, restore_data_vault_rack_floor, restore_maintenance_conduit_floor,
    restore_server_room_paving,
)


def embed_surface_image(model, name, image):
    encoded = BytesIO()
    image.convert("RGB").save(encoded, "PNG")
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
    return embed_surface_image(model, name, wear)


def restore_waterfront_wreck_paving(model, survey):
    doc = model.doc
    floor, = [material for material in doc["materials"] if material["name"] == "Original avenue pavement"]
    texture = doc["textures"][floor["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        artwork = source.convert("RGB")
    restored = restore_donor_pavement(artwork, artwork, survey, CRATERED_ROAD_WRECK_DONORS, opacity=1.0)
    replace_floor_image(model, image, restored)


def finish_waterfront_wreck_steel(model):
    """Weather the exposed hulls and frames while keeping their deck artwork."""
    finishes = {
        "Waterfront worn steel": ([.32, .19, .13, 1], .45, .85),
        "Weathered undercarriage": ([.21, .16, .12, 1], .32, .91),
    }
    materials = {material["name"]: material for material in model.doc["materials"]}
    if not finishes.keys() <= materials.keys():
        raise ValueError("Missing waterfront wreck materials")
    wear = add_surface_wear(model, "Waterfront oxidized steel grain", 168, 86, 127, 40)
    for name, (color, metal, roughness) in finishes.items():
        materials[name]["pbrMetallicRoughness"].update(
            baseColorTexture={"index": wear}, baseColorFactor=color,
            metallicFactor=metal, roughnessFactor=roughness)


def finish_irradiated_basin_water(model):
    """Reduce green glare consistently on both sides of the pool mesh edges."""
    for surface in ("Irradiated basin water", "Original avenue pavement"):
        repair_embedded_floor(model, surface, grade_basin_contamination)
    water, = [material for material in model.doc["materials"] if material["name"] == "Irradiated basin water"]
    water["pbrMetallicRoughness"].update(roughnessFactor=.53, metallicFactor=.04)


def grade_basin_contamination(image):
    rgb = np.asarray(image.convert("RGB"), dtype=np.float32)
    red, green, blue = rgb.transpose(2, 0, 1)
    weight = np.clip((green - blue - 35) / 91, 0, 1) * np.clip((green - red + 12) / 43, 0, 1)
    rgb *= 1 - weight[..., None] * np.array([.14, .21, .03], dtype=np.float32)
    return Image.fromarray(np.rint(rgb).astype(np.uint8))


def repair_embedded_floor(model, material_name, restore):
    doc = model.doc
    material, = [material for material in doc["materials"] if material["name"] == material_name]
    texture = doc["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        restored = restore(source.convert("RGB"))
    replace_floor_image(model, image, restored)


def finish_waterfront_enamel(model):
    """Break up the quay's flat blue paint with runoff and exposed oxide."""
    paint, = [material["pbrMetallicRoughness"] for material in model.doc["materials"]
              if material["name"] == "Faded blue enamel"]
    rng = Random(765)
    size = 256
    runoff = Image.frombytes("L", (48, 6), rng.randbytes(48 * 6)).resize(
        (size, size), Image.Resampling.BICUBIC)
    field = np.asarray(runoff, dtype=np.float32) / 255
    grain = np.frombuffer(rng.randbytes(size * size), dtype=np.uint8).reshape(size, size) / 255
    shade = .66 + .33 * field + .10 * grain
    oxide = np.clip((field - .74) * 3 + (grain - .75) * .3, 0, .66)[..., None]
    color = np.array([63, 117, 137]) * shade[..., None]
    color += oxide * (np.array([105, 68, 46]) - color)
    image = Image.fromarray(np.rint(color).astype(np.uint8))
    paint.update(baseColorFactor=[1, 1, 1, 1], roughnessFactor=.87, metallicFactor=.36,
                 baseColorTexture={"index": embed_surface_image(model, "Waterfront enamel runoff", image)})


def finish_convoy_barriers(model, materials):
    """Derive a shallow concrete normal from the existing aggregate artwork."""
    aggregate = materials["Exposed concrete aggregate"]
    color = aggregate["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = model.doc["images"][model.doc["textures"][color]["source"]]
    view = model.doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        height = source.convert("L").resize((256, 256), Image.Resampling.LANCZOS)
    height = np.asarray(height.filter(ImageFilter.GaussianBlur(0.7)), dtype=np.float32) / 255
    dy, dx = np.gradient(height)
    normals = np.stack((-dx * 4, dy * 4, np.ones_like(height)), axis=-1)
    normals /= np.linalg.norm(normals, axis=-1, keepdims=True)
    normal_map = Image.fromarray(np.rint((normals + 1) * 127.5).astype(np.uint8))
    texture = embed_surface_image(model, "Convoy concrete aggregate normal", normal_map)
    aggregate["normalTexture"] = {"index": texture, "scale": 0.6}
    doc = model.doc
    aggregate_index = doc["materials"].index(aggregate)
    terrain_index = doc["materials"].index(materials["Original rooftop artwork"])
    definitions = {node["mesh"] for node in doc["nodes"]
                   if node["name"].startswith("Convoy chipped roadside barrier")}
    for mesh in definitions:
        for part in doc["meshes"][mesh]["primitives"]:
            if part["material"] != terrain_index:
                continue
            # The former top material projected the road artwork across the whole cap.
            points = np.frombuffer(model.values(part["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
            uv = points[:, (0, 2)] * 0.8
            part["attributes"]["TEXCOORD_0"] = model.add_floats(uv.ravel(), len(uv), "VEC2")
            part["material"] = aggregate_index
    weather_convoy_barriers(model)


def weather_convoy_barriers(model):
    """Keep the original concrete grain under broad roadside dust stains."""
    doc = model.doc
    aggregate_index, aggregate = next(
        (index, material) for index, material in enumerate(doc["materials"])
        if material["name"] == "Exposed concrete aggregate"
    )
    color = aggregate["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][color]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        concrete = np.asarray(source.convert("RGB").resize((256, 256)), dtype=np.float32)
    random = Random(541)
    stains = Image.frombytes("L", (8, 8), random.randbytes(64)).resize(
        (256, 256), Image.Resampling.BICUBIC)
    shade = .47 + .40 * np.asarray(stains, dtype=np.float32) / 255
    dusty = Image.fromarray(np.rint(concrete * shade[..., None]).astype(np.uint8))
    texture = embed_surface_image(model, "Convoy dusty roadside concrete", dusty)
    material = deepcopy(aggregate)
    material["name"] = "Convoy dusty roadside concrete"
    material["pbrMetallicRoughness"]["baseColorTexture"] = {"index": texture}
    material_index = len(doc["materials"])
    doc["materials"].append(material)
    for node in doc["nodes"]:
        if not node["name"].startswith("Convoy chipped roadside barrier"):
            continue
        for part in doc["meshes"][node["mesh"]]["primitives"]:
            if part["material"] == aggregate_index:
                part["material"] = material_index


def finish_overpass_fractures(model, materials):
    """Break up the uniform grey faces along the collapsed road spans."""
    doc = model.doc
    for name, seed in (
        ("Exposed concrete aggregate", 832),
        ("Overpass exposed fracture concrete", 833),
        ("Road fracture backing", 834),
    ):
        surface = materials[name]["pbrMetallicRoughness"]
        color = doc["textures"][surface["baseColorTexture"]["index"]]["source"]
        view = doc["bufferViews"][doc["images"][color]["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
            concrete = np.asarray(source.convert("RGB").resize((512, 512)), dtype=np.float32)
        random = Random(seed)
        stains = Image.frombytes("L", (32, 8), random.randbytes(32 * 8))
        stains = np.asarray(stains.resize((512, 512), Image.Resampling.BICUBIC)) / 255
        shade = (.40 + .60 * stains)[..., None]
        aged = np.rint(concrete * shade * [1.04, .98, .89]).clip(0, 255).astype(np.uint8)
        surface["baseColorTexture"] = {
            "index": embed_surface_image(model, name + " water staining", Image.fromarray(aged))
        }


def finish_burned_market(model, materials):
    doc = model.doc
    texture = add_surface_wear(model, "Burned Market soot and ash", 207, 48, 147, 39)
    canvas = materials["Scorched market canvas"]
    canvas["doubleSided"] = True
    canvas["pbrMetallicRoughness"].update(
        baseColorFactor=[.43, .23, .12, 1], baseColorTexture={"index": texture},
        metallicFactor=0, roughnessFactor=.97)

    panels = Image.new("RGB", (128, 128), (74, 62, 49))
    detail = ImageDraw.Draw(panels)
    detail.rectangle((3, 10, 124, 114), fill=(109, 91, 69), outline=(43, 36, 29), width=4)
    detail.rectangle((7, 14, 120, 27), fill=(132, 108, 76))
    detail.line((10, 91, 116, 91), fill=(52, 43, 34), width=4)
    for x in (11, 115):
        for y in (18, 106):
            detail.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(151, 123, 92))
    random = Random(231)
    wear = Image.frombytes("L", (16, 16), random.randbytes(16 * 16)).resize(panels.size, Image.Resampling.BICUBIC)
    wear = np.asarray(wear, dtype=np.float32) / 255
    darkened_panels = np.asarray(panels) * (0.53 + 0.43 * wear[..., None])
    panels = Image.fromarray(np.rint(darkened_panels).astype(np.uint8))
    panel_texture = embed_surface_image(model, "Burned Market counter panels", panels)
    counter_material = len(doc["materials"])
    doc["materials"].append({
        "name": "Burned Market scorched counter panels",
        "pbrMetallicRoughness": {"baseColorTexture": {"index": panel_texture},
                                 "metallicFactor": .19, "roughnessFactor": .91},
    })
    for node in doc["nodes"]:
        canopy = node["name"].startswith("Hanging canopy remnants")
        counter = node["name"].startswith("Charred stall counter")
        if not canopy and not counter:
            continue
        for primitive in doc["meshes"][node["mesh"]]["primitives"]:
            attributes = primitive["attributes"]
            points = np.frombuffer(model.values(attributes["POSITION"]), "<f4").reshape(-1, 3).copy()
            if canopy:
                rail_height = points[:, 1].max()
                rail_depth = points[:, 2].max()
                hanging = rail_height - points[:, 1]
                points[:, 1] = rail_height - hanging * 2.45
                points[:, 2] = rail_depth + (rail_depth - points[:, 2]) * 2.15
                positions = model.add_floats(points.ravel(), len(points), "VEC3")
                doc["accessors"][positions].update(min=points.min(axis=0).tolist(), max=points.max(axis=0).tolist())
                attributes["POSITION"] = positions
                normals = np.frombuffer(model.values(attributes["NORMAL"]), "<f4").reshape(-1, 3).copy()
                normals *= (1, 1 / 2.45, -1 / 2.15)
                normals /= np.linalg.norm(normals, axis=1, keepdims=True)
                attributes["NORMAL"] = model.add_floats(normals.ravel(), len(normals), "VEC3")
                uv = [(x, y * 2.0) for x, y, _ in points]
            else:
                normals = list(iter_unpack("<fff", model.values(attributes["NORMAL"])))
                uv = [(x if abs(nx) < .5 else z, z * 2 if abs(ny) > .5 else y + .5)
                      for (x, y, z), (nx, ny, _) in zip(points, normals, strict=True)]
                primitive["material"] = counter_material
            attributes["TEXCOORD_0"] = model.add_floats(np.asarray(uv).ravel(), len(points), "VEC2")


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


def finish_avenue_cutaway_floor(model, walls_path):
    """Replace inpainted surfaces exposed by the tactical cutaway."""
    doc = model.doc
    floor = next(m for m in doc["materials"] if m["name"] == "Original avenue pavement")
    color = floor["pbrMetallicRoughness"]["baseColorTexture"]
    texture = doc["textures"][color["index"]]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        pavement = source.convert("RGB")
    walls = json.loads(walls_path.read_text(encoding="utf-8"))["walls"]
    rooftop = walls_path.name.startswith("city_rooftop_skybridge_spine.")
    suffixes = (("_fans", "_fans_n", "_fans_s", "_box", "_vent") if rooftop
                else ("_block", "_corner", "_mid", "_building", "_roof", "_island"))
    panel_size = 56 if rooftop else 84
    random = np.random.default_rng(2085)
    for wall in walls:
        if not wall["id"].endswith(suffixes):
            continue
        polygon = [(round(u * pavement.width), round(v * pavement.height))
                   for u, v in wall["outline_uv"]]
        left, top = np.min(polygon, axis=0)
        right, bottom = np.max(polygon, axis=0)
        width, height = right - left, bottom - top
        mask = Image.new("L", (width, height))
        ImageDraw.Draw(mask).polygon([(x - left, y - top) for x, y in polygon], fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur(8))
        y, x = np.ogrid[:height, :width]
        row = (y + top) // panel_size
        shifted_x = x + left + (row % 2) * (panel_size // 2)
        column = shifted_x // panel_size
        tone = 49 + (row * 13 + column * 7) % 13
        seam = ((y + top) % panel_size < 3) | (shifted_x % panel_size < 3)
        detail = tone - seam * 18 + random.normal(0, 3.2, (height, width))
        tile = np.rint(detail[..., None] * [0.95, 1, 1.08]).clip(0, 255).astype(np.uint8)
        pavement.paste(Image.fromarray(tile), (left, top), mask)
    # Keep the existing texture index so every road surface retains its UVs.
    encoded = BytesIO()
    pavement.save(encoded, "PNG")
    old_length = view["byteLength"]
    new_length = encoded.tell()
    padding = -(new_length - old_length) % 4
    change = new_length + padding - old_length
    for other in doc["bufferViews"]:
        if other is view:
            continue
        offset = other.get("byteOffset", 0)
        if offset >= start + old_length:
            other["byteOffset"] = offset + change
        elif offset + other["byteLength"] > start:
            raise ValueError("Pavement image overlaps another buffer view")
    model.bin[start:start + old_length] = encoded.getvalue() + b"\0" * padding
    view["byteLength"] = new_length
    image["mimeType"] = "image/png"
    islands = [node for node in doc["nodes"] if node["name"].endswith("_ramp_island") and "mesh" in node]
    if islands:
        plane, = [node for node in doc["nodes"] if node["name"] == "Plane"]
        half_width, _, half_depth = plane["scale"]
        floor_index = doc["materials"].index(floor)
        for island in islands:
            for primitive in doc["meshes"][island["mesh"]]["primitives"]:
                attributes = primitive["attributes"]
                points = np.frombuffer(model.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
                uv = points[:, (0, 2)] / (2 * half_width, 2 * half_depth) + .5
                attributes["TEXCOORD_0"] = model.add_floats(uv.ravel(), len(uv), "VEC2")
                primitive["material"] = floor_index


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
    elif map_id == "wasteland_inner_04_bunker_command_post":
        grain = add_surface_wear(model, "Bunker canvas and equipment wear", 404, 118, 100, 33)
        for name, tint, metal, roughness in (
            ("Bunker dark furniture steel", [.15, .16, .14, 1], .30, .88),
            ("Bunker olive crate enamel", [.19, .23, .12, 1], .27, .86),
            ("Bunker worn sandbag canvas", [.31, .224, .136, 1], 0, .95),
        ):
            materials[name]["pbrMetallicRoughness"].update(
                baseColorTexture={"index": grain}, baseColorFactor=tint,
                metallicFactor=metal, roughnessFactor=roughness)
    elif map_id == "wasteland_inner_08_data_relay_room":
        grain = add_surface_wear(model, "Relay room oxidized equipment grain", 248, 111, 117, 24)
        for name, tint, metal in (
            ("Cabinet worn enamel", [.19, .23, .25, 1], .23),
            ("Interior service steel", [.33, .39, .42, 1], .38),
            ("Relay oxidized cabinet frame", [.16, .21, .22, 1], .35),
            ("Server bank graphite", [.13, .18, .23, 1], .42),
        ):
            materials[name]["pbrMetallicRoughness"].update(
                baseColorTexture={"index": grain}, baseColorFactor=tint,
                metallicFactor=metal, roughnessFactor=.87)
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
    elif map_id == "wasteland_outdoor_11_convoy_crossing":
        finish_convoy_barriers(model, materials)
    elif map_id == "wasteland_city_02_burned_market_block":
        finish_burned_market(model, materials)
    elif map_id == "cybercity_street_08_elevated_freeway":
        steel = materials["Galvanized guardrail steel"]["pbrMetallicRoughness"]
        oxide = add_surface_wear(model, "Freeway guardrail zinc weathering", 208, 112, 120, 23)
        steel.update(
            baseColorTexture={"index": oxide}, metallicFactor=.48, roughnessFactor=.73
        )
    elif map_id == "wasteland_city_03_collapsed_overpass":
        finish_overpass_fractures(model, materials)
    elif map_id == "wasteland_city_12_cratered_waterfront":
        doc = model.doc
        aggregate = materials["Exposed concrete aggregate"]
        original = doc["materials"].index(aggregate)
        damp = deepcopy(aggregate)
        damp["name"] = "Damp fractured quay concrete"
        damp["pbrMetallicRoughness"].update(baseColorFactor=[.57, .65, .66, 1], roughnessFactor=.83)
        damp["normalTexture"]["scale"] = .82
        fractured = len(doc["materials"])
        doc["materials"].append(damp)
        block_meshes = {node["mesh"] for node in doc["nodes"]
                        if node["name"].startswith("Slumped crater quay block")}
        if not block_meshes:
            raise ValueError(f"{map_id} has no surveyed crater quay blocks")
        for mesh in block_meshes:
            for surface in doc["meshes"][mesh]["primitives"]:
                if surface["material"] == original:
                    surface["material"] = fractured
        finish_waterfront_wreck_steel(model)
        finish_waterfront_enamel(model)
    elif map_id == "wasteland_city_11_ruined_transit_plaza":
        wear = add_surface_wear(model, "Transit plaza chipped paint", 411, 118, 101, 34)
        for name, tint in (
            ("Corroded steel", [.21, .14, .10, 1]),
            ("Faded blue enamel", [.07, .16, .19, 1]),
            ("Faded station safety yellow", [.48, .32, .09, 1]),
        ):
            materials[name]["pbrMetallicRoughness"].update(
                baseColorTexture={"index": wear}, baseColorFactor=tint, roughnessFactor=.88)
    elif map_id == "city_exterior_corporate_plaza":
        finish_corporate_plaza(model, materials)
    elif map_id == "wasteland_outdoor_05_irradiated_basin":
        finish_irradiated_basin_water(model)
    else:
        raise ValueError(f"No surface finish for {map_id}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cutaway-walls", "--freeway-cutaway-walls", type=Path)
    parser.add_argument("--wreck-paving-survey", type=Path)
    parser.add_argument("--wreck-steel-only", action="store_true")
    parser.add_argument("--skiff-water-only", action="store_true")
    parser.add_argument("--waterfront-enamel-only", action="store_true")
    parser.add_argument("--bunker-sandbag-floor-only", action="store_true")
    parser.add_argument("--metro-kiosk-floor-only", action="store_true")
    parser.add_argument("--convoy-truck-floor-only", action="store_true")
    parser.add_argument("--server-room-floor-only", action="store_true")
    parser.add_argument("--factory-equipment-floor-only", action="store_true")
    parser.add_argument("--inner-warehouse-floor-only", action="store_true")
    parser.add_argument("--maintenance-conduit-floor-only", action="store_true")
    parser.add_argument("--data-vault-rack-floor-only", action="store_true")
    parser.add_argument("--data-vault-core-floor-only", action="store_true")
    args = parser.parse_args()
    model = Glb(args.source)
    if args.data_vault_core_floor_only:
        if args.source.stem != "cybercity_inner_15_data_vault":
            parser.error("--data-vault-core-floor-only is specific to Data Vault 15")
        repair_embedded_floor(model, "Original interior floor", restore_data_vault_core_floor)
    elif args.data_vault_rack_floor_only:
        if args.source.stem != "cybercity_inner_15_data_vault":
            parser.error("--data-vault-rack-floor-only is specific to Data Vault 15")
        repair_embedded_floor(model, "Original interior floor", restore_data_vault_rack_floor)
    elif args.maintenance_conduit_floor_only:
        if args.source.stem != "cybercity_inner_12_maintenance_tunnel":
            parser.error("--maintenance-conduit-floor-only is specific to Maintenance Tunnel 12")
        repair_embedded_floor(model, "Original interior floor", restore_maintenance_conduit_floor)
    elif args.inner_warehouse_floor_only:
        if args.source.stem != "cybercity_inner_13_warehouse_floor":
            parser.error("--inner-warehouse-floor-only is specific to Warehouse Floor 13")
        repair_embedded_floor(model, "Original interior floor", restore_inner_warehouse_paving)
    elif args.factory_equipment_floor_only:
        if args.source.stem != "city_industrial_factory_floor":
            parser.error("--factory-equipment-floor-only is specific to Factory Floor")
        repair_embedded_floor(model, "Retained factory floor", restore_factory_equipment_paving)
    elif args.server_room_floor_only:
        floor_repair = {
            "city_interior_server_room": restore_server_room_paving,
            "cybercity_inner_05_server_room": restore_inner_server_room_paving,
        }.get(args.source.stem)
        if floor_repair is None:
            parser.error("--server-room-floor-only requires Server Room or Inner 05 Server Room")
        repair_embedded_floor(model, "Original interior floor", floor_repair)
    elif args.convoy_truck_floor_only:
        if args.source.stem != "wasteland_outdoor_11_convoy_crossing":
            parser.error("--convoy-truck-floor-only is specific to Convoy Crossing")
        repair_embedded_floor(model, "Original avenue pavement", restore_convoy_truck_paving)
    elif args.metro_kiosk_floor_only:
        if args.source.stem != "city_transit_metro_interchange":
            parser.error("--metro-kiosk-floor-only is specific to Metro Interchange")
        repair_embedded_floor(model, "Original interior floor", restore_metro_kiosk_floor)
    elif args.bunker_sandbag_floor_only:
        if args.source.stem != "wasteland_inner_04_bunker_command_post":
            parser.error("--bunker-sandbag-floor-only is specific to Bunker Command Post")
        repair_embedded_floor(model, "Original interior floor", restore_bunker_sandbag_floor)
    elif args.waterfront_enamel_only:
        if args.source.stem != "wasteland_city_12_cratered_waterfront":
            parser.error("--waterfront-enamel-only is specific to Cratered Waterfront")
        finish_waterfront_enamel(model)
    elif args.skiff_water_only:
        if args.source.stem != "wasteland_city_12_cratered_waterfront":
            parser.error("--skiff-water-only is specific to Cratered Waterfront")
        repair_embedded_floor(model, "Cratered waterfront water", restore_cratered_skiff_water)
    elif args.wreck_steel_only:
        if args.source.stem != "wasteland_city_12_cratered_waterfront":
            parser.error("--wreck-steel-only is specific to Cratered Waterfront")
        finish_waterfront_wreck_steel(model)
    elif args.wreck_paving_survey:
        if args.source.stem != "wasteland_city_12_cratered_waterfront":
            parser.error("--wreck-paving-survey is specific to Cratered Waterfront")
        survey = json.loads(args.wreck_paving_survey.read_text(encoding="utf-8-sig"))
        restore_waterfront_wreck_paving(model, survey)
    elif args.cutaway_walls:
        finish_avenue_cutaway_floor(model, args.cutaway_walls)
    else:
        finish_surfaces(model, args.source.stem)
    model.save(args.output)
