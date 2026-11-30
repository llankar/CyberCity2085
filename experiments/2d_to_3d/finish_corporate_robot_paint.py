"""Set a diffuse response for painted armor in staged animated robot GLBs."""
import argparse
from pathlib import Path

from glb_document import Glb


def finish_painted_armor(source, target):
    model = Glb(source)
    changed = False
    for material in model.doc["materials"]:
        paint = material.get("pbrMetallicRoughness", {})
        if "baseColorTexture" in paint and paint.get("metallicFactor", 1.0) == 1.0:
            paint["metallicFactor"] = 0.38
            changed = True
    if not changed:
        raise ValueError(f"No fully metallic textured paint in {source}")
    model.save(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    finish_painted_armor(args.source, args.target)
