"""Build an install-relative map index and a separate list of staging inputs."""
import json
from pathlib import Path

from catalogue_test_assets import GODOT, catalogue_environment


def portable_catalogue():
    entries = json.loads((GODOT / "preproduction_catalog.json").read_text())
    assets = {}
    destinations = {}
    maps = {}
    for entry in sorted(entries, key=lambda row: row["map"]):
        map_name = entry["map"]
        if map_name in maps or Path(map_name).name != map_name:
            raise ValueError(f"Invalid or repeated catalogue map: {map_name}")
        source = catalogue_environment(map_name).resolve(strict=True)
        if source not in destinations:
            destination = f"maps_3d/{map_name}.glb"
            destinations[source] = destination
            assets[destination] = source
        maps[map_name] = destinations[source]
    return maps, assets


if __name__ == "__main__":
    maps, _ = portable_catalogue()
    print(json.dumps(maps, indent=2))
