"""Light the painted cyan sensors of the Phantom recon drone."""
import argparse
from copy import deepcopy
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image

from finish_ground_vehicle_surfaces import store_image
from glb_document import Glb


def sensor_mask(atlas):
    red, green, blue = np.asarray(atlas.convert("RGB"), dtype=np.float32).transpose(2, 0, 1)
    cyan = np.minimum(green, blue)
    chroma = np.clip((cyan - red - 38) / 80, 0, 1)
    brightness = np.clip((cyan - 70) / 100, 0, 1)
    return Image.fromarray(np.rint(chroma * brightness * 255).astype(np.uint8)).convert("RGB")


def finish_sensors(model):
    doc = model.doc
    hull, = [node for node in doc["nodes"] if node.get("name") == "TaxiHull"]
    primitive, = doc["meshes"][hull["mesh"]]["primitives"]
    material = deepcopy(doc["materials"][primitive["material"]])
    base_texture = doc["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    source = doc["images"][base_texture["source"]]
    view = doc["bufferViews"][source["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as image:
        mask = sensor_mask(image)
    texture = dict(base_texture, source=store_image(model, mask, "Phantom cyan sensor mask"))
    material["pbrMetallicRoughness"]["baseColorFactor"] = [.68, .74, .82, 1]
    material.update(name="Phantom hull and illuminated sensors",
                    emissiveTexture={"index": len(doc["textures"])},
                    emissiveFactor=[.015, .42, .62])
    doc["textures"].append(texture)
    primitive["material"] = len(doc["materials"])
    doc["materials"].append(material)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.stem != "robot_support" or args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose the Phantom GLB and a new export path on E:")
    glb = Glb(args.source)
    finish_sensors(glb)
    glb.save(args.output)
