"""Bake paired status lights onto Titan's existing upper hull UVs."""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from finish_wasteland_surfaces import embed_surface_image
from glb_document import Glb


def finish(model: Glb) -> int:
    primitive, = model.doc["meshes"][0]["primitives"]
    attrs = primitive["attributes"]
    positions = np.frombuffer(model.values(attrs["POSITION"]), "<f4").reshape(-1, 3)
    normals = np.frombuffer(model.values(attrs["NORMAL"]), "<f4").reshape(-1, 3)
    uv = np.frombuffer(model.values(attrs["TEXCOORD_0"]), "<f4").reshape(-1, 2)
    accessor = model.doc["accessors"][primitive["indices"]]
    dtype = {5123: "<u2", 5125: "<u4"}[accessor["componentType"]]
    faces = np.frombuffer(model.values(primitive["indices"]), dtype).reshape(-1, 3)
    x, y, z = positions[faces].mean(axis=1).T
    up = normals[faces, 1].mean(axis=1)
    panel = (abs(x) > 0.11) & (abs(x) < 0.23) & (y > 1.94)
    panel &= (z > -0.39) & (z < -0.24) & (up > 0.45)
    if not panel.any():
        raise ValueError("No matching hull panels")
    size = 1024
    emission = Image.new("RGB", (size, size))
    brush = ImageDraw.Draw(emission)
    for triangle in uv[faces[panel]]:
        brush.polygon([tuple(point * size) for point in triangle], fill=(159, 78, 255))
    texture = embed_surface_image(model, "Titan paired hull status lights", emission)
    material = model.doc["materials"][primitive["material"]]
    material["emissiveTexture"] = {"index": texture}
    material["emissiveFactor"] = [0.8, 0.8, 1]
    return int(panel.sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate candidate path")
    model = Glb(args.source)
    print("Painted hull triangles:", finish(model))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
