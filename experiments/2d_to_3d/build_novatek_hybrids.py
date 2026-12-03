"""Adapt six textured combat rigs to the Novatek hybrid faction."""

import argparse
from pathlib import Path

from finish_playable_heavy_armor import finish


DONORS = {
    "grunt": "enemy_mutant_11_cyber_graft",
    "heavy": "enemy_starver_05_riot_armor",
    "sniper": "enemy_raider_04_scrap_sniper",
    "elite": "enemy_starver_18_cyber_junk",
    "psi": "enemy_mutant_19_hive_scarred",
    "commander": "enemy_starver_19_corpse_soldier",
}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write model files on E:")
    args.output.mkdir(parents=True, exist_ok=True)
    for role, donor in DONORS.items():
        finish(args.source / f"{donor}.glb", args.output / f"enemy_novatek_hybrid_{role}.glb", "novatek")
