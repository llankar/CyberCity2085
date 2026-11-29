"""Build an install-relative map index and a separate list of staging inputs."""
import argparse
import json
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from catalogue_test_assets import GODOT, catalogue_environment

ACTOR_EXPORTS = {
    "agent": "support167/human.glb",
    "enemy": "armored203/armored_actions.glb",
    "robot": "robot210/robot_actions.glb",
    "vehicle": "vtol222/vtol_actions.glb",
}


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


def stage_portable_catalogue(output, maps, assets):
    output = output.resolve()
    if output.drive.upper() != "E:":
        raise ValueError("Stage the experimental catalogue on E:")
    if output.exists():
        raise FileExistsError(output)
    with TemporaryDirectory(dir=output.parent, prefix="catalogue-stage-") as temp:
        stage = Path(temp) / "payload"
        (stage / "maps_3d").mkdir(parents=True)
        for destination, source in assets.items():
            shutil.copyfile(source, stage / destination)
        actor_dir = stage / "actors_3d"
        actor_dir.mkdir()
        exports = Path("E:/CyberCity2085-3d-lab/generated/phase2")
        for kind, source in ACTOR_EXPORTS.items():
            shutil.copyfile(exports / source, actor_dir / f"{kind}.glb")
        (stage / "maps_3d.json").write_text(json.dumps(maps, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", type=Path, help="New output directory on E:")
    args = parser.parse_args()
    maps, assets = portable_catalogue()
    if args.stage:
        stage_portable_catalogue(args.stage, maps, assets)
    else:
        print(json.dumps(maps, indent=2))
