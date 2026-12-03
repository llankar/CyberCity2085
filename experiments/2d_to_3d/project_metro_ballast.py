"""Project the original map artwork onto the modeled Metro Interchange track beds."""
import argparse
from io import BytesIO
from pathlib import Path
import struct

from PIL import Image

from glb_document import Glb


def project_ballast(model, artwork):
    floor = next(node for node in model.doc["nodes"] if node.get("name") == "Plane")
    materials = model.doc["materials"]
    track = next(index for index, material in enumerate(materials) if material.get("name") == "Track bed")
    track_pbr = materials[track]["pbrMetallicRoughness"]
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view = len(model.doc["bufferViews"])
    model.doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": len(artwork)})
    model.bin.extend(artwork)
    image = len(model.doc["images"])
    model.doc["images"].append({"bufferView": view, "mimeType": "image/png", "name": "Original metro track artwork"})
    texture = len(model.doc["textures"])
    model.doc["textures"].append({"source": image})
    track_pbr["baseColorTexture"] = {"index": texture}
    track_pbr["baseColorFactor"] = [0.72, 0.75, 0.78, 1.0]
    scale_x, _, scale_z = floor["scale"]
    beds = [node for node in model.doc["nodes"] if node.get("name", "").endswith("tracks ballast")]
    if len(beds) != 6:
        raise ValueError(f"Expected six Metro Interchange track beds, found {len(beds)}")
    for node in beds:
        primitive, = model.doc["meshes"][node["mesh"]]["primitives"]
        if primitive["material"] != track:
            raise ValueError(f"Unexpected ballast material on {node['name']}")
        translate_x, _, translate_z = node["translation"]
        vertices = list(struct.iter_unpack("<3f", model.values(primitive["attributes"]["POSITION"])))
        uv = [
            component
            for x, _, z in vertices
            for component in ((x + translate_x) / (2 * scale_x) + 0.5,
                              (z + translate_z) / (2 * scale_z) + 0.5)
        ]
        primitive["attributes"]["TEXCOORD_0"] = model.add_floats(uv, len(vertices), "VEC2")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("artwork", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write candidate models on E:")
    model = Glb(args.source)
    with Image.open(args.artwork) as source:
        texture = source.convert("RGB")
        texture.thumbnail((2048, 2048), Image.Resampling.LANCZOS)
        encoded = BytesIO()
        texture.save(encoded, "PNG", optimize=True)
    project_ballast(model, encoded.getvalue())
    model.save(args.output)
