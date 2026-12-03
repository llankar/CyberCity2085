"""Attach a sampled firing origin to an existing actor rig."""
import argparse
from pathlib import Path

from glb_document import Glb


MUZZLES = {
    "twin-cannon": ("forearm.R", [-0.20791938, 0.44534948, -0.33780508]),
    "railgun-sniper": ("chest", [0.20339, 0.15995, 1.40771]),
    "flame-unit": ("forearm.R", [-0.15058106, 0.34653971, -0.51898851]),
    "quadruped-siege": ("Turret", [-0.01493, 0.43541, 0.01556]),
    "assault-mech": ("forearm.R", [0.22818, 0.21795, -0.31514]),
    "missile-artillery": ("head", [-0.36774, 0.49451, -0.56423]),
    "anti-air": ("head", [-0.25420, 0.44497, 0.45829]),
    "combat-robot-salvo": ("head", [0.16307, 0.19068, 0.62969]),
    # The visible harpoon tip is still skinned to the torso in Shoot.
    "raider-harpoon": ("spine_02", [-0.222447, 0.071687, 0.70958]),
    "raider-scrap-sniper": ("hand_r", [-0.16918, -0.29336, 0.55959]),
}


def add_muzzle(source, destination, profile="twin-cannon"):
    model = Glb(source)
    nodes = model.doc["nodes"]
    if any(node.get("name") == "WeaponMuzzle" for node in nodes):
        raise ValueError("The model already defines a firing origin")
    joint_name, translation = MUZZLES[profile]
    joint, = [node for node in nodes if node.get("name") == joint_name]
    # Barrel points are measured on the weighted mesh in joint rest space.
    joint.setdefault("children", []).append(len(nodes))
    nodes.append({
        "name": "WeaponMuzzle",
        "translation": translation,
    })
    model.save(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--profile", choices=MUZZLES, default="twin-cannon")
    args = parser.parse_args()
    add_muzzle(args.source, args.destination, args.profile)
