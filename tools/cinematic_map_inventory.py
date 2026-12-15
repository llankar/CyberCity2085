"""List every tactical map separately, including aliases of a shared 3D set."""
import csv
import sys
from pathlib import Path

from game.battle_maps import build_battle_map_catalog
from game.combat.godot_bridge import resolve_3d_map


def inventory(entries, resolve):
    for entry in entries:
        model = resolve(entry.path)
        yield entry.key, entry.environment, entry.filename, Path(model).name if model else ""


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("map_key", "environment", "arcade_map", "resolved_glb"))
    writer.writerows(inventory(build_battle_map_catalog(), resolve_3d_map))


if __name__ == "__main__":
    main()
