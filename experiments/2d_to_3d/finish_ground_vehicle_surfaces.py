"""Stage PBR surface candidates for the three tactical faction vehicles."""
import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from glb_document import Glb


VEHICLES = (
    "vehicle_terrestrial_military_03_apc",
    "vehicle_terrestrial_military_01_battle_tank",
    "vehicle_terrestrial_civil_07_cargo_hauler",
)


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


def cargo_roof_paint(model, albedo):
    """Bake a fleet number onto the cargo roof in model space across UV islands."""
    hull = next(node for node in model.doc["nodes"] if node.get("name") == "CargoHaulerHull")
    primitive, = model.doc["meshes"][hull["mesh"]]["primitives"]
    attributes = primitive["attributes"]
    positions = np.frombuffer(model.values(attributes["POSITION"]), "<f4").reshape(-1, 3)
    uv = np.frombuffer(model.values(attributes["TEXCOORD_0"]), "<f4").reshape(-1, 2)
    dtype = {5123: "<u2", 5125: "<u4"}[model.doc["accessors"][primitive["indices"]]["componentType"]]
    faces = np.frombuffer(model.values(primitive["indices"]), dtype).reshape(-1, 3)
    triangles = positions[faces]
    normals = np.cross(triangles[:, 1] - triangles[:, 0], triangles[:, 2] - triangles[:, 0])
    roof = (normals[:, 1] > 0.6 * np.linalg.norm(normals, axis=1)) & (triangles[:, :, 1].min(axis=1) > 0.17)
    x_bounds = (-0.17, 0.24)
    z_bounds = (-0.13, 0.13)
    stencil = Image.new("L", (256, 160))
    draw = ImageDraw.Draw(stencil)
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
        raise ValueError("The fleet number does not cover the cargo roof")
    original = albedo.convert("RGB")
    return Image.composite(Image.new("RGB", albedo.size, (212, 169, 80)), original, Image.fromarray(paint))


def append_image(model, image, name):
    encoded = BytesIO()
    image.save(encoded, format="PNG")
    document = model.doc
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    document["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getbuffer())
    document["images"].append({"name": name, "mimeType": "image/png", "bufferView": len(document["bufferViews"]) - 1})
    return len(document["images"]) - 1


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
        if source.stem == VEHICLES[2]:
            marked = cargo_roof_paint(model, albedo)
            texture["source"] = append_image(model, marked, "Cargo roof fleet number")
        else:
            marked = albedo
        material_image = append_image(model, surface_map(marked), "Weathered vehicle surface")
    new_texture = {"source": material_image}
    if "sampler" in texture:
        new_texture["sampler"] = texture["sampler"]
    paint["metallicRoughnessTexture"] = {"index": len(document["textures"]), "texCoord": base.get("texCoord", 0)}
    paint.update(metallicFactor=1.0, roughnessFactor=1.0)
    document["textures"].append(new_texture)
    model.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("staging", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.staging.resolve():
        parser.error("Use a separate staging directory")
    args.staging.mkdir(parents=True, exist_ok=True)
    for vehicle in VEHICLES:
        filename = vehicle + ".glb"
        finish(args.source / filename, args.staging / filename)
