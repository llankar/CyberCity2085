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
RELEASE_ACTOR_IDS = (
    "robot_combat", "robot_support", "power_armor", "power_armor_heavy",
    "enemy_corp_37_power_armor_heavy", "enemy_corp_samurai_power_armor_heavy",
    "vehicle_aerial_civil_01_vtol_air_taxi",
    "vehicle_aerial_civil_02_vtol_medevac",
    "vehicle_aerial_civil_03_vtol_cargo_lifter",
    "vehicle_aerial_civil_04_vtol_news_drone_van",
    "vehicle_aerial_military_01_vtol_gunship",
    "vehicle_aerial_military_07_armored_recon_flyer",
    "vehicle_aerial_civil_07_courier_quadcopter",
    "vehicle_terrestrial_civil_07_cargo_hauler", "vehicle_terrestrial_civil_08_family_transport",
    "vehicle_terrestrial_military_01_battle_tank", "vehicle_terrestrial_military_03_apc",
    *(f"enemy_{faction}_robot_{role}"
      for faction in ("corp_37", "corp_samurai")
      for role in ("grunt", "elite", "heavy", "commander")),
)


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


def portable_actor_exports():
    root = Path("E:/CyberCity2085-3d-lab/generated/phase2")
    individual = root.parents[1] / "current-catalogue/actors_3d/individual"
    return {
        **{f"{kind}.glb": (root / source).resolve(strict=True) for kind, source in ACTOR_EXPORTS.items()},
        **{f"individual/{key}.glb": (individual / f"{key}.glb").resolve(strict=True)
           for key in RELEASE_ACTOR_IDS},
    }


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
        for filename, source in portable_actor_exports().items():
            destination = actor_dir / filename
            destination.parent.mkdir(exist_ok=True)
            shutil.copyfile(source, destination)
        (actor_dir / "use_individual_models").touch()
        (stage / "maps_3d.json").write_text(json.dumps(maps, indent=2) + "\n", encoding="utf-8")
        stage.rename(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--stage", type=Path, help="New output directory on E:")
    mode.add_argument("--check", action="store_true", help="Check staging inputs without copying assets")
    args = parser.parse_args()
    maps, assets = portable_catalogue()
    if args.stage:
        stage_portable_catalogue(args.stage, maps, assets)
    elif args.check:
        actors = portable_actor_exports()
        print(f"Found {len(maps)} map IDs, {len(assets)} map files and {len(actors)} actor exports.")
    else:
        print(json.dumps(maps, indent=2))
