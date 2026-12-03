"""Embed Neon Market Alley’s authored pavement in the native map GLB."""
import argparse
from pathlib import Path

from glb_document import Glb


def embed_market_floor(model, floor_png):
    if not floor_png.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Expected the authored pavement PNG")
    doc = model.doc
    if any(n.get("name") == "Neon Market source pavement" for n in doc["nodes"]):
        raise ValueError("Pavement already embedded")
    corners = [(-20, -.03, 14), (20, -.03, 14), (-20, -.03, -14), (20, -.03, -14)]
    uv = [(0, 1), (1, 1), (0, 0), (1, 0)]
    order = [0, 1, 2, 2, 1, 3]
    position = model.add_floats([v for i in order for v in corners[i]], 6, "VEC3")
    doc["accessors"][position].update(min=[-20, -.03, -14], max=[20, -.03, 14])
    normal = model.add_floats([0, 1, 0] * 6, 6, "VEC3")
    texcoords = model.add_floats([v for i in order for v in uv[i]], 6, "VEC2")
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view = len(doc["bufferViews"])
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": len(floor_png)})
    model.bin.extend(floor_png)
    image = len(doc["images"])
    doc["images"].append({"bufferView": view, "mimeType": "image/png", "name": "Neon Market pavement"})
    texture = len(doc["textures"])
    doc["textures"].append({"source": image})
    material = len(doc["materials"])
    doc["materials"].append({"name": "Neon Market original pavement", "pbrMetallicRoughness": {
        "baseColorTexture": {"index": texture}, "metallicFactor": 0.0, "roughnessFactor": .7,
    }})
    mesh = len(doc["meshes"])
    doc["meshes"].append({"primitives": [{
        "attributes": {"POSITION": position, "NORMAL": normal, "TEXCOORD_0": texcoords},
        "material": material,
    }]})
    scene = doc["scenes"][doc.get("scene", 0)]
    scene["nodes"].append(len(doc["nodes"]))
    doc["nodes"].append({"name": "Neon Market source pavement", "mesh": mesh})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("floor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    embed_market_floor(model, args.floor.read_bytes())
    model.save(args.output)
