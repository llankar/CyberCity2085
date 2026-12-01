"""Copy a fitted body primitive into a catalogue GLB while preserving its rig."""
import argparse
from pathlib import Path

import numpy as np

from glb_document import Glb


def body(model):
    doc = model.doc
    node, = [node for node in doc["nodes"] if node.get("name") == "geometry_0" and "skin" in node]
    skin = doc["skins"][node["skin"]]
    primitive, = doc["meshes"][node["mesh"]]["primitives"]
    joints = [doc["nodes"][index]["name"] for index in skin["joints"]]
    binds = np.frombuffer(model.values(skin["inverseBindMatrices"]), "<f4")
    return primitive, joints, binds


def transplant(active, fitted, destination):
    if destination.exists():
        raise FileExistsError(destination)
    original, candidate = Glb(active), Glb(fitted)
    target, target_joints, target_binds = body(original)
    source, source_joints, source_binds = body(candidate)
    if target_joints != source_joints or not np.allclose(target_binds, source_binds, atol=.00002):
        raise ValueError("The replacement skin does not match the current rig")
    if target["attributes"].keys() != source["attributes"].keys():
        raise ValueError("The replacement must have the same vertex attributes")
    target["attributes"] = {
        key: original.copy_accessor(candidate, index) for key, index in source["attributes"].items()
    }
    target["indices"] = original.copy_accessor(candidate, source["indices"])
    original.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("active", type=Path)
    parser.add_argument("fitted", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    transplant(args.active, args.fitted, args.destination)
