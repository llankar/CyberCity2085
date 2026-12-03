"""Bake a worn rotor finish without modifying the hull or rotation track."""
from argparse import ArgumentParser
from copy import deepcopy
from io import BytesIO
from math import atan2, hypot, pi, sin
from pathlib import Path
from random import Random
from struct import iter_unpack

from PIL import Image

from glb_document import Glb


def finish_rotor(model):
    doc = model.doc
    rotor, = (node for node in doc["nodes"] if node["name"] == "TaxiRotor_1")
    primitive, = doc["meshes"][rotor["mesh"]]["primitives"]
    position = primitive["attributes"]["POSITION"]
    points = list(iter_unpack("<fff", model.values(position)))
    radius = max(hypot(x, z) for x, _, z in points)
    if radius <= 0 or "TEXCOORD_1" in primitive["attributes"]:
        raise ValueError("Expected the original nondegenerate rotor")
    uv = [value for x, _, z in points for value in (.5 + .48 * x / radius, .5 + .48 * z / radius)]
    primitive["attributes"]["TEXCOORD_1"] = model.add_floats(uv, len(points), "VEC2")

    size = 256
    random = Random(2085)
    texture = Image.new("RGB", (size, size))
    pixels = []
    for row in range(size):
        z = ((row + .5) / size - .5) / .48
        for column in range(size):
            x = ((column + .5) / size - .5) / .48
            distance = hypot(x, z)
            sector = (atan2(z, x) / pi * 4) % 1
            base = (179, 130, 53) if .83 < distance < .94 and sector < .56 else (60, 78, 89)
            shading = round(sin(distance * 275) * 4) + random.randrange(-9, 10)
            pixels.append(tuple(channel + shading for channel in base))
    texture.putdata(pixels)
    encoded = BytesIO()
    texture.save(encoded, "PNG", optimize=True)
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    view = len(doc["bufferViews"])
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getvalue())
    image = len(doc["images"])
    doc["images"].append({"name": "Worn rotor alloy", "bufferView": view, "mimeType": "image/png"})
    index = len(doc["textures"])
    doc["textures"].append({"source": image, "sampler": 0})

    material = deepcopy(doc["materials"][primitive["material"]])
    material["name"] = "Worn rotor alloy"
    material["pbrMetallicRoughness"].update(
        baseColorTexture={"index": index, "texCoord": 1}, metallicFactor=.48, roughnessFactor=.73)
    primitive["material"] = len(doc["materials"])
    doc["materials"].append(material)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    finish_rotor(model)
    model.save(args.output)
