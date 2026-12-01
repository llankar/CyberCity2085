"""Attach the Twin Cannon firing origin to the existing right forearm rig."""
import argparse
from pathlib import Path

from glb_document import Glb


def add_muzzle(source, destination):
    model = Glb(source)
    nodes = model.doc["nodes"]
    if any(node.get("name") == "WeaponMuzzle" for node in nodes):
        raise ValueError("The model already defines a firing origin")
    forearm, = [node for node in nodes if node.get("name") == "forearm.R"]
    # Right barrel face sampled on the original weighted mesh and converted
    # from model coordinates to the exported forearm joint's rest space.
    forearm.setdefault("children", []).append(len(nodes))
    nodes.append({
        "name": "WeaponMuzzle",
        "translation": [-0.20791938, 0.44534948, -0.33780508],
    })
    model.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    add_muzzle(args.source, args.destination)
