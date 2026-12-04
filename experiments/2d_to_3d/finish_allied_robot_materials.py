"""Apply the allied robot liveries to the existing textured combat models."""

import argparse
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops

from glb_document import Glb

# glTF multipliers are linear.
LIVERIES = {
    "robot_combat": (0.32, 0.41, 0.63),
    "robot_titan_combat": (0.14, 0.19, 0.38),
    "robot_recruit_assault": (0.30, 0.51, 0.75),
    "robot_recruit_sentinel": (0.26, 0.61, 0.61),
}
VIOLET_SENSOR_LIVERIES = {"robot_combat", "robot_titan_combat"}


def finish(model: Glb, identity: str) -> None:
    body = next(
        material for material in model.doc["materials"]
        if "baseColorTexture" in material.get("pbrMetallicRoughness", {})
    )
    armor = body["pbrMetallicRoughness"]
    armor["baseColorFactor"] = [*LIVERIES[identity], 1]
    if identity in VIOLET_SENSOR_LIVERIES and "emissiveTexture" in body:
        texture = model.doc["textures"][body["emissiveTexture"]["index"]]
        image = model.doc["images"][texture["source"]]
        view = model.doc["bufferViews"][image["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
            red, green, blue = source.convert("RGB").split()
            mask = ImageChops.lighter(ImageChops.lighter(red, green), blue)
        encoded = BytesIO()
        Image.merge("RGB", (mask, mask, mask)).save(encoded, "PNG")
        model.bin.extend(b"\0" * (-len(model.bin) % 4))
        view.update(byteOffset=len(model.bin), byteLength=encoded.tell())
        model.bin.extend(encoded.getvalue())
        image["mimeType"] = "image/png"
        body["emissiveFactor"] = [0.56, 0.16, 1]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("Choose a separate candidate path")
    actor = Glb(args.source)
    finish(actor, args.source.stem)
    actor.save(args.output)
