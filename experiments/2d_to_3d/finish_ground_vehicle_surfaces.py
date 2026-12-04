"""Stage PBR surface candidates for ground vehicles."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from compact_glb import compact
from glb_document import Glb


VEHICLES = (
    "vehicle_terrestrial_military_03_apc",
    "vehicle_terrestrial_military_01_battle_tank",
    "vehicle_terrestrial_civil_07_cargo_hauler",
)
SERVICE_TRUCKS = (
    "vehicle_terrestrial_military_08_mine_clearer",
    "vehicle_terrestrial_military_09_anti_air_truck",
)
CIVIL_SERVICE = (
    "vehicle_terrestrial_civil_03_street_food_truck",
    "vehicle_terrestrial_civil_04_armored_ambulance",
    "vehicle_terrestrial_civil_10_bus_shuttle",
)
CIVIL_TRANSPORT = (
    "vehicle_terrestrial_civil_01_neon_taxi",
    "vehicle_terrestrial_civil_02_courier_van",
    "vehicle_terrestrial_civil_05_executive_sedan",
    "vehicle_terrestrial_civil_06_utility_crawler",
    "vehicle_terrestrial_civil_08_family_transport",
    "vehicle_terrestrial_civil_09_delivery_rover",
)
GLARE_SURFACES = {
    CIVIL_TRANSPORT[0]: ((344, 487, 468, 640), 0.62, 0.64, 0.03),
    CIVIL_TRANSPORT[-1]: ((235, 182, 365, 296), 0.59, 0.83, 0.06),
}
MILITARY_CONTRAST = {
    "vehicle_terrestrial_military_05_railgun_destroyer": ("armor", 1.24, 0.67, 0.17),
    "vehicle_terrestrial_military_10_shield_generator_carrier": ("shield", 0.62, 0.74, 0.03),
}
MILITARY_GROUND = (
    "vehicle_terrestrial_military_02_missile_truck",
    "vehicle_terrestrial_military_04_riot_crawler",
    "vehicle_terrestrial_military_05_railgun_destroyer",
    "vehicle_terrestrial_military_06_recon_buggy",
    "vehicle_terrestrial_military_07_drone_command_halftrack",
    "vehicle_terrestrial_military_10_shield_generator_carrier",
)
MILITARY_SIGNAL = tuple(MILITARY_CONTRAST)
CONVOY_CHASSIS = (MILITARY_GROUND[1], MILITARY_GROUND[3])
MILITARY_CONTRAST.update({
    CONVOY_CHASSIS[0]: ("armor", 1.24, 0.72, 0.14),
    CONVOY_CHASSIS[1]: ("olive", 1.33, 0.76, 0.10),
})


def surface_map(albedo):
    """Derive a conservative material mask from the baked paint colours."""
    rgb = np.asarray(albedo.convert("RGB").filter(ImageFilter.GaussianBlur(1)), dtype=np.float32) / 255
    red, green, blue = rgb.transpose(2, 0, 1)
    luminance = rgb @ np.array([0.2126, 0.7152, 0.0722])
    saturation = rgb.max(axis=2) - rgb.min(axis=2)
    dark = np.clip((0.23 - luminance) / 0.16, 0, 1)
    coating = np.maximum(np.clip((blue - red) / 0.13, 0, 1), np.clip(saturation * 3, 0, 1))
    exposed = (1 - coating) * (1 - dark)
    rough = 0.68 + 0.23 * dark - 0.12 * exposed - 0.12 * np.clip((blue - green) * 4, 0, 1)
    metal = 0.12 + 0.45 * exposed
    packed = np.stack((np.ones_like(rough), rough, metal), axis=2)
    return Image.fromarray(np.rint(packed * 255).astype(np.uint8))


def roof_paint(model, albedo, vehicle):
    """Bake chassis-specific markings across the roof's UV islands."""
    hull_name, x_bounds, z_bounds, minimum_height, color = {
        VEHICLES[0]: ("apc_Hull", (0.18, 0.43), (-0.16, 0.16), -0.17, (25, 72, 81)),
        VEHICLES[1]: ("TankHull", (0.25, 0.40), (-0.19, 0.19), -0.16, (186, 73, 43)),
        VEHICLES[2]: ("CargoHaulerHull", (-0.17, 0.24), (-0.13, 0.13), 0.17, (212, 169, 80)),
    }[vehicle]
    hull = next(node for node in model.doc["nodes"] if node.get("name") == hull_name)
    primitive, = model.doc["meshes"][hull["mesh"]]["primitives"]
    attributes = primitive["attributes"]
    positions = np.frombuffer(model.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    uv = np.frombuffer(model.values(attributes["TEXCOORD_0"]), "<f4").reshape(-1, 2)
    dtype = {5123: "<u2", 5125: "<u4"}[model.doc["accessors"][primitive["indices"]]["componentType"]]
    faces = np.frombuffer(model.values(primitive["indices"]), dtype).reshape(-1, 3)
    triangles = positions[faces]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    roof = (normals[:, 1] > 0.6 * np.linalg.norm(normals, axis=1)) & (triangles[:, :, 1].min(axis=1) > minimum_height)
    stencil = Image.new("L", (256, 160))
    draw = ImageDraw.Draw(stencil)
    if vehicle == VEHICLES[0]:
        for x in (74, 139):
            draw.polygon(((x, 13), (x + 29, 13), (x + 52, 147), (x + 23, 147)), fill=228)
    elif vehicle == VEHICLES[1]:
        for x in (42, 115):
            draw.polygon(((x, 20), (x + 45, 20), (x + 112, 80), (x + 45, 140),
                          (x, 140), (x + 67, 80)), fill=228)
    else:
        draw.text((128, 77), "07", fill=235, font=ImageFont.load_default(size=96), anchor="mm")
        for x in (28, 216):
            draw.line((x, 43, x + 12, 63), fill=210, width=6)
            draw.line((x, 66, x + 12, 86), fill=210, width=6)
    stencil = np.asarray(stencil)
    width, height = albedo.size
    paint = np.zeros((height, width), dtype=np.uint8)
    for face, triangle in zip(faces[roof], triangles[roof]):
        sheet = uv[face] * (width, height)
        a, b, c = sheet
        lo = np.maximum(0, np.floor(sheet.min(axis=0)).astype(int))
        hi = np.minimum((width, height), np.ceil(sheet.max(axis=0)).astype(int))
        x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        edge, other = b - a, c - a
        determinant = edge[0] * other[1] - edge[1] * other[0]
        if abs(determinant) < 1e-8:
            continue
        dx, dy = x + 0.5 - a[0], y + 0.5 - a[1]
        u = (dx * other[1] - dy * other[0]) / determinant
        v = (dy * edge[0] - dx * edge[1]) / determinant
        point = triangle[0] + u[..., None] * (triangle[1] - triangle[0]) + v[..., None] * (triangle[2] - triangle[0])
        sx = (point[..., 0] - x_bounds[0]) / (x_bounds[1] - x_bounds[0])
        sz = (point[..., 2] - z_bounds[0]) / (z_bounds[1] - z_bounds[0])
        hit = (u >= 0) & (v >= 0) & (u + v <= 1) & (sx >= 0) & (sx < 1) & (sz >= 0) & (sz < 1)
        paint[y[hit], x[hit]] = stencil[(sz[hit] * 160).astype(int), (sx[hit] * 256).astype(int)]
    if np.count_nonzero(paint) < 100:
        raise ValueError(f"The markings do not cover the hull of {vehicle}")
    original = albedo.convert("RGB")
    return Image.composite(Image.new("RGB", albedo.size, color), original, Image.fromarray(paint))


def store_image(model, image, name, replace_index=None):
    encoded = BytesIO()
    image.save(encoded, format="PNG")
    document = model.doc
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view = {"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()}
    model.bin.extend(encoded.getbuffer())
    if replace_index is None:
        image_index = len(document["images"])
        view_index = len(document["bufferViews"])
        document["bufferViews"].append(view)
        document["images"].append({})
    else:
        image_index = replace_index
        view_index = document["images"][image_index]["bufferView"]
        document["bufferViews"][view_index] = view
    document["images"][image_index] = {"name": name, "mimeType": "image/png", "bufferView": view_index}
    return image_index


def tune_contrast(source, destination):
    """Adjust painted armor or bright surfaces while preserving signal lamps."""
    model = Glb(source)
    paint = model.doc["materials"][0]["pbrMetallicRoughness"]
    profile, colour_factor, roughness, metallic = MILITARY_CONTRAST.get(
        source.stem, ("civil", 1.0, 0.0, 0.0))
    bounds = (0, 0, 768, 768)
    if profile == "civil":
        bounds, colour_factor, roughness, metallic = GLARE_SURFACES[source.stem]
    images = []
    for slot in ("baseColorTexture", "metallicRoughnessTexture"):
        index = model.doc["textures"][paint[slot]["index"]]["source"]
        view = model.doc["bufferViews"][model.doc["images"][index]["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
            images.append((index, np.array(image.convert("RGB"), dtype=np.float32)))
    (_, colour), (_, response) = images
    height, width = colour.shape[:2]
    assert response.shape == colour.shape
    left, top, right, bottom = (round(value * axis / 768)
                                for value, axis in zip(bounds, (width, height, width, height)))
    patch = colour[top:bottom, left:right]
    red, green, blue = patch.transpose(2, 0, 1)
    if profile == "armor":
        saturation = patch.max(axis=2) - patch.min(axis=2)
        mask = np.clip((patch.min(axis=2) - 16) / 30, 0, 1) * np.clip((35 - saturation) / 24, 0, 1)
    elif profile == "shield":
        mask = np.clip((green - blue - 34) / 38, 0, 1) * np.clip((green - red - 52) / 60, 0, 1)
    elif profile == "olive":
        mask = np.clip((np.minimum(red, green) - blue - 5) / 20, 0, 1)
        mask *= np.clip((green - 32) / 35, 0, 1) * np.clip((green + 14 - red) / 14, 0, 1)
    elif source.stem == CIVIL_TRANSPORT[0]:
        mask = np.clip((np.minimum(green, blue) - red - 30) / 40, 0, 1)
    else:
        mask = np.clip((patch.min(axis=2) - 145) / 35, 0, 1)
    if np.count_nonzero(mask) < 100:
        raise ValueError(f"Expected a visible UV island in {source.name}")
    patch *= 1 - mask[..., None] * (1 - colour_factor)
    surface = response[top:bottom, left:right, 1:]
    surface += mask[..., None] * (np.array([roughness, metallic]) * 255 - surface)
    for index, pixels in images:
        store_image(model, Image.fromarray(np.rint(pixels).clip(0, 255).astype(np.uint8)),
                    model.doc["images"][index]["name"], replace_index=index)
    model.save(destination)
    packed, _ = compact(destination.read_bytes())
    destination.write_bytes(packed)


def finish(source, destination):
    model = Glb(source)
    document = model.doc
    paint = document["materials"][0]["pbrMetallicRoughness"]
    if "metallicRoughnessTexture" in paint:
        raise ValueError(f"{source.name} already has a material map")
    base = paint["baseColorTexture"]
    texture = document["textures"][base["index"]]
    image = document["images"][texture["source"]]
    view = document["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as albedo:
        surface = albedo
        if source.stem in VEHICLES:
            surface = roof_paint(model, albedo, source.stem)
            store_image(model, surface, "Vehicle identification paint", replace_index=texture["source"])
        material_image = store_image(model, surface_map(surface), "Weathered vehicle surface")
    new_texture = {"source": material_image}
    if "sampler" in texture:
        new_texture["sampler"] = texture["sampler"]
    paint["metallicRoughnessTexture"] = {"index": len(document["textures"]), "texCoord": base.get("texCoord", 0)}
    paint.update(metallicFactor=1.0, roughnessFactor=1.0)
    document["textures"].append(new_texture)
    model.save(destination)
    packed, _ = compact(destination.read_bytes())
    destination.write_bytes(packed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--service-trucks", dest="vehicles", action="store_const", const=SERVICE_TRUCKS)
    group.add_argument("--civil-service", dest="vehicles", action="store_const", const=CIVIL_SERVICE)
    group.add_argument("--civil-transport", dest="vehicles", action="store_const", const=CIVIL_TRANSPORT)
    group.add_argument("--military-ground", dest="vehicles", action="store_const", const=MILITARY_GROUND)
    group.add_argument("--civil-glare", dest="vehicles", action="store_const", const=tuple(GLARE_SURFACES))
    group.add_argument("--military-contrast", dest="vehicles", action="store_const", const=MILITARY_SIGNAL)
    group.add_argument("--convoy-chassis", dest="vehicles", action="store_const", const=CONVOY_CHASSIS)
    parser.set_defaults(vehicles=VEHICLES)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    process = tune_contrast if args.vehicles in (tuple(GLARE_SURFACES), MILITARY_SIGNAL, CONVOY_CHASSIS) else finish
    for vehicle in args.vehicles:
        filename = vehicle + ".glb"
        process(args.source / filename, args.staging / filename)
