"""Build an install-relative map index and a separate list of staging inputs."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import sys
from tempfile import TemporaryDirectory

from catalogue_test_assets import GODOT, catalogue_environment

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from game.arcade_3d import ARCADE_ARMOR_MODELS, ARCADE_RECRUIT_MODELS

LAB = Path("E:/CyberCity2085/3D")

ACTOR_EXPORTS = {
    "agent": "support167/human.glb",
    "enemy": "armored203/armored_actions.glb",
    "robot": "robot210/robot_actions.glb",
    "vehicle": "vtol222/vtol_actions.glb",
}
ANIMATED_ACTOR_IDS = (
    "enemy_mutant_01_hulk", "enemy_mutant_06_pit_fighter",
    "enemy_mutant_16_gasmask_scavenger", "enemy_mutant_19_hive_scarred",
    "enemy_mutant_02_spine_stalker",
    "enemy_mutant_03_acid_psychic",
    "enemy_mutant_04_four_arm_brawler",
    "enemy_mutant_05_irradiated_medic",
    "enemy_mutant_07_sewer_veil",
    "enemy_mutant_08_crystal_growth",
    "enemy_mutant_09_toxin_carrier",
    "enemy_mutant_10_bone_blade",
    "enemy_mutant_11_cyber_graft",
    "enemy_mutant_12_plague_monk",
    "enemy_mutant_13_scrap_shield",
    "enemy_mutant_14_crawler",
    "enemy_mutant_15_horned_warlord",
    "enemy_mutant_17_glowing_vein",
    "enemy_mutant_18_blind_sonar",
    "enemy_mutant_20_rust_mangler",
    "enemy_starver_01_crawler",
    "enemy_starver_02_hooded_knife",
    "enemy_starver_03_hospital_gown",
    "enemy_starver_04_ash_burned",
    "enemy_starver_05_riot_armor",
    "enemy_starver_11_sewer_wretch",
    "enemy_starver_06_pack_leader",
    "enemy_starver_07_gasmask",
    "enemy_starver_14_tech_worker",
    "enemy_starver_13_burned_welder",
    "enemy_starver_15_ruined_priest",
    "enemy_starver_18_cyber_junk",
    "enemy_starver_16_frostbitten",
    "enemy_starver_08_famine_bloater",
    "enemy_starver_09_bone_sprinter",
    "enemy_starver_10_chained",
    "enemy_starver_12_pale_blind",
    "enemy_starver_17_split_jaw",
    "enemy_starver_19_corpse_soldier",
    "enemy_starver_20_long_claw",
    "agent_diverse_01_neon_blade",
    "agent_diverse_02_longcoat_gunner",
    "agent_diverse_04_trench_sniper",
    "agent_diverse_14_armored_vanguard",
    "agent_diverse_12_violet_fixer", "agent_diverse_20_cyber_doc",
    "agent_diverse_22_veteran_inquisitor", "agent_diverse_23_dreadlock_rifle",
    "agent_psi",
    "agent_diverse_03_magenta_pistol",
    "agent_diverse_08_holo_hacker",
    "agent_diverse_05_psi_doctor",
    "agent_diverse_06_street_medic",
    "agent_diverse_07_hooded_infiltrator",
    "agent_diverse_09_blue_mohawk_scout",
    "agent_diverse_10_ronin_duelist",
    "agent_diverse_11_rail_sniper",
    "agent_diverse_13_silver_pistol",
    "agent_diverse_15_chrome_medic",
    "agent_diverse_16_heavy_breacher",
    "agent_diverse_17_yellow_strike",
    "agent_diverse_18_red_enforcer",
    "agent_diverse_19_drone_handler",
    "agent_diverse_21_twin_blade_adept",
    "agent_diverse_24_hooded_psion",
    "agent_diverse_25_redline_runner",
    "agent_samurai",
    "enemy_raider_07_wasteland_medic", "enemy_raider_14_armored_queen", "enemy_raider_19_oil_mechanic",
    "enemy_raider_02_tire_armor_brute", "enemy_raider_15_skull_helm_heavy",
    "enemy_raider_09_mohawk_duelist",
    "enemy_raider_05_bike_scout",
    "enemy_raider_03_flame_lancer",
    "enemy_raider_11_drone_scavenger",
    "enemy_raider_10_dust_preacher",
    "enemy_raider_13_nailgunner",
    "enemy_raider_12_explosive_thrower",
    "enemy_raider_06_chain_hook",
    "enemy_raider_20_twin_axe",
    "enemy_raider_17_cyber_jaw",
    "enemy_raider_heavy", "enemy_raider_elite", "enemy_raider_commander",
    "enemy_corp_37_grunt", "enemy_corp_37_heavy", "enemy_corp_37_elite", "enemy_corp_37_commander",
    "enemy_corp_samurai_grunt", "enemy_corp_samurai_heavy", "enemy_corp_samurai_elite", "enemy_corp_samurai_commander",
    "enemy_grunt", "enemy_elite", "enemy_sniper", "enemy_psi",
    "enemy_commander", "enemy_heavy", "enemy_mutant_grunt",
    "enemy_starver_commander", "enemy_starver_grunt", "enemy_raider_grunt",
    "enemy_starver_heavy", "enemy_starver_elite",
    "enemy_mutant_heavy", "enemy_mutant_elite", "enemy_mutant_commander",
    "enemy_raider_04_scrap_sniper",
    "enemy_raider_01_sawblade_marauder",
    "enemy_raider_16_harpoon_gunner",
    "enemy_raider_08_shield_brawler", "enemy_raider_18_banner_carrier",
    "enemy_mutant_animal_01_sewer_boar", "enemy_mutant_animal_11_cyber_hyena",
    "enemy_mutant_animal_02_two_head_hound", "enemy_mutant_animal_12_bone_panther",
    "enemy_mutant_animal_04_rad_stag", "enemy_mutant_animal_13_mutant_elk",
    "enemy_mutant_animal_18_irradiated_cougar", "enemy_mutant_animal_19_mandible_horse",
    "enemy_mutant_animal_06_plated_crocodile", "enemy_mutant_animal_08_mole_brute",
    "enemy_mutant_animal_09_horned_bear", "enemy_mutant_animal_10_acid_lizard",
    "enemy_mutant_animal_14_scarab_dog", "enemy_mutant_animal_16_quillback_beast",
    "enemy_mutant_animal_17_scrap_turtle",
    "enemy_mutant_animal_03_rat_king", "enemy_mutant_animal_05_six_leg_wolf",
    "enemy_mutant_animal_07_vulture_raptor", "enemy_mutant_animal_15_cave_gorilla",
    "enemy_mutant_animal_20_bat_wing_dog",
    "robot_combat", "robot_support", "robot_k9_breacher", "robot_titan_combat", "robot_01", "robot_02",
    "robot_recruit_assault", "robot_recruit_sentinel",
    "power_armor", "power_armor_heavy", "power_armor_aegis",
    "enemy_corp_37_power_armor_heavy", "enemy_corp_samurai_power_armor_heavy",
    "enemy_corp_37_power_armor_grunt", "enemy_corp_37_power_armor_elite",
    "enemy_corp_samurai_power_armor_grunt", "enemy_corp_samurai_power_armor_elite",
    "enemy_corp_37_power_armor_commander", "enemy_corp_samurai_power_armor_commander",
    *(f"enemy_{faction}_power_armor_{role}" for faction in ("corp_37", "corp_samurai") for role in ("sniper", "psi")),
    "enemy_giant_robot_01_assault_mech",
    "enemy_giant_robot_02_quadruped_siege",
    "enemy_giant_robot_03_missile_artillery",
    "enemy_giant_robot_05_railgun_sniper",
    "enemy_giant_robot_06_flame_unit",
    "enemy_giant_robot_04_riot_walker", "enemy_giant_robot_10_pacification_titan",
    "enemy_giant_robot_12_corp_security",
    "enemy_giant_robot_13_salvage_warbot",
    "enemy_giant_robot_14_killer_medic",
    "enemy_giant_robot_15_stealth_mech",
    "enemy_giant_robot_08_claw_demolisher",
    "enemy_giant_robot_07_drone_carrier",
    "enemy_giant_robot_09_spider_tank",
    "enemy_giant_robot_18_anti_air",
    "enemy_giant_robot_19_mining_combat",
    "enemy_giant_robot_16_twin_cannon",
    "enemy_giant_robot_11_samurai_warbot",
    "enemy_giant_robot_17_blade_hunter", "enemy_giant_robot_20_command_titan",
    "vehicle_aerial_civil_01_vtol_air_taxi",
    "vehicle_aerial_civil_02_vtol_medevac",
    "vehicle_aerial_civil_03_vtol_cargo_lifter",
    "vehicle_aerial_civil_04_vtol_news_drone_van",
    "vehicle_aerial_civil_05_commuter_skimmer",
    "vehicle_aerial_civil_06_aero_limo",
    "vehicle_aerial_civil_09_passenger_shuttle",
    "vehicle_aerial_civil_08_maintenance_hover_crane",
    "vehicle_aerial_civil_10_delivery_blimp_drone",
    "vehicle_aerial_military_01_vtol_gunship",
    "vehicle_aerial_military_02_vtol_troop_carrier",
    "vehicle_aerial_military_03_vtol_missile_interceptor",
    "vehicle_aerial_military_04_vtol_stealth_dropship",
    "vehicle_aerial_military_05_attack_hover_drone",
    "vehicle_aerial_military_06_railgun_strike_craft",
    "vehicle_aerial_military_07_armored_recon_flyer",
    "vehicle_aerial_military_08_heavy_bomber_skimmer",
    "vehicle_aerial_military_09_electronic_warfare_drone",
    "vehicle_aerial_military_10_command_airship_platform",
    "vehicle_aerial_civil_07_courier_quadcopter",
    "vehicle_terrestrial_civil_07_cargo_hauler", "vehicle_terrestrial_civil_08_family_transport",
    "vehicle_terrestrial_civil_01_neon_taxi", "vehicle_terrestrial_civil_02_courier_van",
    "vehicle_terrestrial_civil_05_executive_sedan",
    "vehicle_terrestrial_civil_03_street_food_truck", "vehicle_terrestrial_civil_04_armored_ambulance",
    "vehicle_terrestrial_civil_10_bus_shuttle",
    "vehicle_terrestrial_civil_06_utility_crawler", "vehicle_terrestrial_civil_09_delivery_rover",
    "vehicle_terrestrial_military_01_battle_tank", "vehicle_terrestrial_military_03_apc",
    "vehicle_terrestrial_military_02_missile_truck",
    "vehicle_terrestrial_military_04_riot_crawler",
    "vehicle_terrestrial_military_05_railgun_destroyer",
    "vehicle_terrestrial_military_06_recon_buggy",
    "vehicle_terrestrial_military_07_drone_command_halftrack",
    "vehicle_terrestrial_military_08_mine_clearer",
    "vehicle_terrestrial_military_09_anti_air_truck",
    "vehicle_terrestrial_military_10_shield_generator_carrier",
    *(f"enemy_{faction}_robot_{role}"
      for faction in ("corp_37", "corp_samurai")
      for role in ("grunt", "elite", "heavy", "commander", "sniper", "psi")),
    *(f"enemy_novatek_hybrid_{role}" for role in ("grunt", "heavy", "sniper", "elite", "psi", "commander")),
    *(f"enemy_{faction}_{role}" for faction in ("corp_37", "corp_samurai") for role in ("psi", "sniper")),
)
STATIC_WRECK_IDS = tuple(f"{key}_crashed" for key in ANIMATED_ACTOR_IDS if key.startswith("vehicle_aerial_"))
ARCADE_TRIPO_ACTOR_IDS = (
    "arcade_tripo_agent_female_06",
    "arcade_tripo_agent_male_14",
    "arcade_tripo_agent_male_16",
    "arcade_tripo_agent_male_49",
    "arcade_tripo_agent_diverse_01_neon_blade",
    "arcade_tripo_agent_diverse_02_longcoat_gunner",
    "arcade_tripo_agent_diverse_03_magenta_pistol",
    "arcade_tripo_agent_diverse_04_trench_sniper",
    "arcade_tripo_agent_diverse_05_psi_doctor",
    "arcade_tripo_agent_diverse_06_street_medic",
    "arcade_tripo_agent_diverse_07_hooded_infiltrator",
    "arcade_tripo_agent_diverse_08_holo_hacker",
    "arcade_tripo_agent_diverse_09_blue_mohawk_scout",
    "arcade_tripo_agent_diverse_10_ronin_duelist",
    "arcade_tripo_agent_diverse_11_rail_sniper",
    "arcade_tripo_agent_diverse_12_violet_fixer",
    "arcade_tripo_agent_diverse_13_silver_pistol",
    "arcade_tripo_agent_diverse_14_armored_vanguard",
    "arcade_tripo_agent_diverse_15_chrome_medic",
    "arcade_tripo_agent_diverse_16_heavy_breacher",
    "arcade_tripo_agent_diverse_17_yellow_strike",
    "arcade_tripo_agent_diverse_18_red_enforcer",
    "arcade_tripo_agent_diverse_19_drone_handler",
    "arcade_tripo_agent_diverse_20_cyber_doc",
    "arcade_tripo_agent_diverse_21_twin_blade_adept",
    "arcade_tripo_agent_diverse_22_veteran_inquisitor",
    "arcade_tripo_agent_diverse_23_dreadlock_rifle",
    "arcade_tripo_agent_diverse_24_hooded_psion",
    "arcade_tripo_agent_diverse_25_redline_runner",
    "arcade_tripo_agent_psi",
    "arcade_tripo_agent_samurai",
    *ARCADE_ARMOR_MODELS.values(),
)

RELEASE_ACTOR_IDS = (
    ANIMATED_ACTOR_IDS + STATIC_WRECK_IDS + ARCADE_TRIPO_ACTOR_IDS + tuple(ARCADE_RECRUIT_MODELS.values())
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
        source = catalogue_environment(map_name, lab_root=LAB).resolve(strict=True)
        if source not in destinations:
            destination = f"maps_3d/{map_name}.glb"
            destinations[source] = destination
            assets[destination] = source
        maps[map_name] = destinations[source]
    return maps, assets


def retired_actor_models():
    aliases = Path(__file__).resolve().parents[2] / "godot/combat_missions_ui/scripts/retired_actor_models.json"
    return json.loads(aliases.read_text(encoding="utf-8"))


def portable_actor_exports():
    root = LAB / "generated/phase2"
    individual = root.parents[1] / "current-catalogue/actors_3d/individual"
    retired = retired_actor_models()
    return {
        **{f"{kind}.glb": (root / source).resolve(strict=True) for kind, source in ACTOR_EXPORTS.items()},
        **{f"individual/{key}.glb": (individual / f"{key}.glb").resolve(strict=True)
           for key in RELEASE_ACTOR_IDS if key not in retired},
        **{f"equipment/{key}.glb": (individual.parent / "equipment" / f"{key}.glb").resolve(strict=True)
           for key in ("katana", "sniper_rifle", "arc_caster", "heavy_pistol", "shock_pistol")},
    }


def actor_coverage(expected_ids, exports):
    """List exact production coverage separately from local model availability."""
    local = LAB / "current-catalogue/actors_3d/individual"
    coverage = {}
    retired = retired_actor_models()
    for key in sorted(expected_ids):
        destination = f"individual/{retired.get(key, key)}.glb"
        released = destination in exports
        path = exports.get(destination, local / f"{retired.get(key, key)}.glb")
        model = {}
        if path.is_file():
            with path.open("rb") as stream:
                magic, version, size, length, chunk = struct.unpack("<4s4I", stream.read(20))
                if (magic, version, size, chunk) != (b"glTF", 2, path.stat().st_size, 0x4E4F534A):
                    raise ValueError(f"Invalid actor GLB: {path}")
                model = json.loads(stream.read(length))
        coverage[key] = {
            "production_export": destination if released else None,
            "local_model": bool(model),
            "embedded_images": sum("bufferView" in image for image in model.get("images", [])),
            "skins": len(model.get("skins", [])),
            "clips": sorted(clip.get("name", "") for clip in model.get("animations", [])),
        }
    return coverage


def select_map_exports(assets, catalogue_root, approvals):
    """Reuse a qualified compact GLB only for the exact source it replaced."""
    selected = dict(assets)

    def digest(path):
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    for destination in assets.keys() & approvals.keys():
        approved = approvals[destination]
        optimized = catalogue_root / destination
        if (optimized.is_file() and digest(assets[destination]) == approved["source"]
                and digest(optimized) == approved["optimized"]):
            selected[destination] = optimized
    return selected


def stage_portable_catalogue(output, maps, assets):
    output = output.resolve()
    if output.drive.upper() != "E:":
        raise ValueError("Stage the experimental catalogue on E:")
    if output.exists():
        raise FileExistsError(output)
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    assets = select_map_exports(assets, LAB / "current-catalogue", approvals)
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
    mode.add_argument("--coverage", action="store_true", help="Print map and exact actor coverage as JSON")
    args = parser.parse_args()
    maps, assets = portable_catalogue()
    if args.stage:
        stage_portable_catalogue(args.stage, maps, assets)
    elif args.check:
        actors = portable_actor_exports()
        print(f"Found {len(maps)} map IDs, {len(assets)} map files and {len(actors)} actor exports.")
    elif args.coverage:
        index = LAB / "generated/actor_catalogue/review-catalogue.json"
        expected = set(json.loads(index.read_text(encoding="utf-8"))) | set(RELEASE_ACTOR_IDS)
        print(json.dumps({"maps": maps, "actors": actor_coverage(expected, portable_actor_exports())}, indent=2))
    else:
        print(json.dumps(maps, indent=2))
