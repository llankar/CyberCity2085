"""Check that staged experimental actors actually use embedded colour textures."""

import json
from pathlib import Path
import struct

import pytest


@pytest.mark.parametrize(("chassis", "donor"), [
    ("bastion", "enemy_giant_robot_01_assault_mech"),
    ("sentinel", "enemy_giant_robot_16_twin_cannon"),
    ("aegis", "power_armor_aegis"),
])
def test_allied_reshape_changes_upper_geometry_without_moving_ground_contact(chassis, donor):
    import numpy as np

    from glb_document import Glb
    from portable_catalogue import LAB
    from reshape_allied_chassis import reshape

    source = LAB / "current-catalogue/actors_3d/individual" / f"{donor}.glb"
    if not source.is_file():
        pytest.skip("Recruit donor model is unavailable")
    actor = Glb(source)
    original_document = json.loads(json.dumps(actor.doc))
    primitive = actor.doc["meshes"][0]["primitives"][0]
    original_attributes = primitive["attributes"].copy()
    attached = actor.doc["meshes"][1:]
    original_attached = json.loads(json.dumps(attached))
    before = np.frombuffer(actor.values(original_attributes["POSITION"]), "<f4").reshape(-1, 3)
    reshape(actor, chassis)
    after = np.frombuffer(actor.values(primitive["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
    tripo_aegis = chassis == "aegis" and any(
        node["name"] == "mixamorig:Spine2" for node in actor.doc["nodes"]
    )
    height = np.ptp(before[:, 1])
    ground_band = before[:, 1].min() + height * 1.15 / 2.31 if tripo_aegis else 1.15
    minimum_change = height * 0.1 / 2.31 if tripo_aegis else 0.1
    assert np.array_equal(before[before[:, 1] <= ground_band], after[before[:, 1] <= ground_band])
    assert np.max(np.linalg.norm(after - before, axis=1)) > minimum_change
    for key in ("nodes", "skins", "animations", "materials", "images"):
        assert actor.doc[key] == original_document[key]
    for key in original_attributes.keys() - {"POSITION", "NORMAL"}:
        assert primitive["attributes"][key] == original_attributes[key]
    assert attached == original_attached


@pytest.mark.parametrize("faction", ["corp_37", "corp_samurai"])
def test_corporate_sniper_refit_targets_the_body_and_keeps_weapon_geometry(faction):
    from glb_document import Glb
    from portable_catalogue import LAB
    from refit_corporate_sniper_armor import body_primitive, refit

    source = LAB / "current-catalogue/actors_3d/individual" / f"enemy_{faction}_sniper.glb"
    if not source.is_file():
        pytest.skip("Corporate sniper model is unavailable")
    actor = Glb(source)
    body = body_primitive(actor)
    assert actor.doc["accessors"][body["attributes"]["POSITION"]]["count"] > 50000
    other_meshes = [primitive for mesh in actor.doc["meshes"] for primitive in mesh["primitives"]
                    if primitive is not body]
    original_attributes = [primitive["attributes"].copy() for primitive in other_meshes]
    position = actor.values(body["attributes"]["POSITION"])
    refit(actor, faction)
    assert actor.values(body["attributes"]["POSITION"]) != position
    assert [primitive["attributes"] for primitive in other_meshes] == original_attributes


def test_coverage_distinguishes_local_models_from_exact_production_exports():
    from portable_catalogue import LAB, RELEASE_ACTOR_IDS, actor_coverage, portable_actor_exports

    index = LAB / "generated/actor_catalogue/review-catalogue.json"
    if not index.is_file():
        pytest.skip("Experimental actor catalogue is not installed")
    expected = json.loads(index.read_text(encoding="utf-8"))
    source_atlases = Path(__file__).resolve().parents[2] / "assets/combat_visual/animations"
    assert {atlas.stem for atlas in source_atlases.glob("*.json")} <= expected.keys()
    exports = portable_actor_exports()
    expected_ids = set(expected) | set(RELEASE_ACTOR_IDS)
    coverage = actor_coverage(expected_ids, exports)
    assert set(coverage) == expected_ids
    assert {row["production_export"] for row in coverage.values() if row["production_export"]} == {
        key for key in exports if key.startswith("individual/")
    }
    assert all(row["local_model"] and row["embedded_images"] for row in coverage.values())
    assert all(row["production_export"] for row in coverage.values())
    actor_id = next(iter(coverage))
    partial_exports = dict(exports)
    del partial_exports[coverage[actor_id]["production_export"]]
    unstaged = actor_coverage([actor_id], partial_exports)[actor_id]
    assert unstaged["local_model"] and unstaged["production_export"] is None


def test_individual_actor_catalogue_has_embedded_colour_textures():
    lab = Path("E:/CyberCity2085-3d-lab")
    staged = lab / "current-catalogue/actors_3d/individual"
    index = lab / "generated/actor_catalogue/review-catalogue.json"
    if not staged.is_dir() and not index.is_file():
        pytest.skip("Experimental actor catalogue is not installed")

    expected = json.loads(index.read_text(encoding="utf-8"))
    assert expected
    assert set(expected) == {model.stem for model in staged.glob("*.glb")}

    for key in sorted(expected):
        path = staged / f"{key}.glb"
        with path.open("rb") as stream:
            magic, version, size, json_size, chunk_type = struct.unpack("<4s4I", stream.read(20))
            assert (magic, version, size, chunk_type) == (b"glTF", 2, path.stat().st_size, 0x4E4F534A), key
            model = json.loads(stream.read(json_size))
        material_ids = {
            primitive["material"]
            for mesh in model["meshes"]
            for primitive in mesh["primitives"]
            if "material" in primitive
        }
        colour_textures = [
            model["textures"][slot["index"]]
            for material_id in material_ids
            if (slot := model["materials"][material_id].get("pbrMetallicRoughness", {}).get("baseColorTexture"))
        ]
        colour_images = []
        for texture in colour_textures:
            source = texture.get("extensions", {}).get("EXT_texture_webp", texture)["source"]
            colour_images.append(model["images"][source])
        assert colour_images, key
        assert all(image.get("bufferView") is not None and "uri" not in image for image in colour_images), key

def test_holo_hacker_has_armed_and_cyberpsychic_combat_clips():
    from glb_document import Glb
    from portable_catalogue import LAB, actor_coverage, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    key = "agent_diverse_08_holo_hacker"
    row = actor_coverage([key], portable_actor_exports())[key]
    assert row["production_export"] == f"individual/{key}.glb"
    assert row["skins"] and row["embedded_images"]
    assert set(row["clips"]) >= {"Idle", "Walk", "Shoot", "Melee", "Hit", "Death", "PsiCast", "CoverStudy"}
    model = Glb(portable_actor_exports()[row["production_export"]])
    cloth = next(material for material in model.doc["materials"] if "emissiveTexture" in material)
    assert cloth["pbrMetallicRoughness"]["metallicFactor"] == 0.0
    hand = next(node for node in model.doc["nodes"] if node.get("name") == "hand_r")
    assert any(model.doc["nodes"][index].get("name") == "WeaponMuzzle" for index in hand["children"])


def test_samurai_uses_distinct_hand_bound_melee_and_ranged_equipment():
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()["individual/agent_samurai.glb"]).doc
    assert {clip["name"] for clip in model["animations"]} >= {
        "Idle", "Walk", "Shoot", "Melee", "Hit", "CoverStudy", "Death"
    }
    hand = next(index for index, node in enumerate(model["nodes"]) if node.get("name") == "DEF-hand.R")
    assert any(hand in skin["joints"] for skin in model["skins"])
    equipment = {model["nodes"][index].get("name") for index in model["nodes"][hand]["children"]}
    assert {"EquipmentMelee_Katana", "EquipmentDrawn_barrel"} <= equipment
    assert any(node.get("name") == "WeaponMuzzle" for node in model["nodes"])


def test_phantom_uses_diffuse_response_for_its_painted_shell():
    from glb_document import Glb
    from portable_catalogue import LAB

    path = LAB / "current-catalogue/actors_3d/individual/robot_support.glb"
    if not path.is_file():
        pytest.skip("Phantom catalogue export is not installed")
    model = Glb(path).doc
    hull = next(node for node in model["nodes"] if node["name"] == "TaxiHull")
    for surface in model["meshes"][hull["mesh"]]["primitives"]:
        response = model["materials"][surface["material"]]["pbrMetallicRoughness"]
        assert "baseColorTexture" in response
        assert 0.0 < response["metallicFactor"] < 0.5
    assert {clip["name"] for clip in model["animations"]} >= {
        "Rotor_Spin", "Shoot", "MedicalAid", "Death"
    }


@pytest.mark.parametrize("airframe", [
    "vehicle_aerial_military_01_vtol_gunship",
    "vehicle_aerial_civil_01_vtol_air_taxi",
    "vehicle_aerial_civil_02_vtol_medevac",
    "vehicle_aerial_civil_03_vtol_cargo_lifter",
    "vehicle_aerial_civil_04_vtol_news_drone_van",
    "vehicle_aerial_civil_07_courier_quadcopter",
])
def test_vtol_paint_and_wreck_keep_distinct_animation_coverage(airframe):
    from glb_document import Glb
    from portable_catalogue import LAB

    directory = LAB / "current-catalogue/actors_3d/individual"
    if not directory.is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    for suffix in ("", "_crashed"):
        model = Glb(directory / f"{airframe}{suffix}.glb").doc
        assert bool(model.get("animations")) == (suffix == "")
        for material in model["materials"]:
            paint = material.get("pbrMetallicRoughness", {})
            if "baseColorTexture" in paint:
                assert 0.0 < paint["metallicFactor"] < 1.0


def test_aerial_wrecks_have_painted_static_hulls():
    from glb_document import Glb
    from portable_catalogue import LAB, STATIC_WRECK_IDS

    directory = LAB / "current-catalogue/actors_3d/individual"
    if not directory.is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    for key in STATIC_WRECK_IDS:
        model = Glb(directory / f"{key}.glb").doc
        assert not model.get("animations"), key
        painted = [
            material["pbrMetallicRoughness"]
            for material in model["materials"]
            if "baseColorTexture" in material.get("pbrMetallicRoughness", {})
        ]
        assert painted and all(0.0 < paint["metallicFactor"] < 1.0 for paint in painted), key


def test_combat_robot_finish_preserves_rig_and_embeds_sensor_texture():
    path = Path("E:/CyberCity2085-3d-lab/outputs/combat-robot-cannon/robot_combat.glb")
    if not path.is_file():
        pytest.skip("Combat robot material export is not installed")
    with path.open("rb") as stream:
        _, _, _, json_size, _ = struct.unpack("<4s4I", stream.read(20))
        model = json.loads(stream.read(json_size))

    assert model["skins"]
    assert {clip["name"] for clip in model["animations"]} >= {"Idle", "Walk", "Melee", "Hit", "Death", "Shoot"}
    painted = next(material for material in model["materials"] if "emissiveTexture" in material)
    response = painted["pbrMetallicRoughness"]
    assert 0 < response["metallicFactor"] < 0.5
    color = response["baseColorTexture"]["index"]
    emission = painted["emissiveTexture"]["index"]
    assert color != emission
    for texture_index in (color, emission):
        image = model["images"][model["textures"][texture_index]["source"]]
        assert "bufferView" in image and "uri" not in image


@pytest.mark.parametrize("key", [
    "enemy_corp_37_power_armor_heavy",
    "enemy_corp_samurai_power_armor_heavy",
    "enemy_corp_37_power_armor_grunt",
    "enemy_corp_37_power_armor_elite",
    "enemy_corp_samurai_power_armor_grunt",
    "enemy_corp_samurai_power_armor_elite",
    "enemy_corp_37_power_armor_commander",
    "enemy_corp_samurai_power_armor_commander",
    "enemy_giant_robot_01_assault_mech",
    "enemy_giant_robot_02_quadruped_siege",
    "enemy_giant_robot_03_missile_artillery",
    "enemy_giant_robot_05_railgun_sniper",
    "enemy_giant_robot_06_flame_unit",
    "enemy_giant_robot_04_riot_walker",
    "enemy_giant_robot_10_pacification_titan",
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
    "enemy_giant_robot_17_blade_hunter",
    "enemy_giant_robot_20_command_titan",
])
def test_painted_mechanical_actor_has_complete_tactical_clips(key):
    from glb_document import Glb
    from portable_catalogue import LAB, actor_coverage, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    row = actor_coverage([key], portable_actor_exports())[key]
    assert row["production_export"] == f"individual/{key}.glb"
    assert row["skins"] and row["embedded_images"]
    assert set(row["clips"]) >= {"Idle", "Walk", "Shoot", "Hit", "Melee", "Death"}
    glb = Glb(portable_actor_exports()[row["production_export"]])
    model = glb.doc
    paint = model["materials"][0]
    surface = paint["pbrMetallicRoughness"]
    if key in {"enemy_giant_robot_13_salvage_warbot", "enemy_giant_robot_08_claw_demolisher"}:
        from io import BytesIO
        from PIL import Image

        assert surface["metallicFactor"] == surface["roughnessFactor"] == 1.0
        texture = model["textures"][surface["metallicRoughnessTexture"]["index"]]
        view = model["bufferViews"][model["images"][texture["source"]]["bufferView"]]
        start = view.get("byteOffset", 0)
        with Image.open(BytesIO(glb.bin[start:start + view["byteLength"]])) as image:
            for channel in image.convert("RGB").split()[1:]:
                low, high = channel.getextrema()
                assert 0 < low < high < 255
    else:
        assert surface["metallicFactor"] == 0.38
    assert paint["doubleSided"] is True
    if key == "enemy_giant_robot_03_missile_artillery":
        fire = next(clip for clip in model["animations"] if clip["name"] == "Shoot")
        rotation_nodes = {
            model["nodes"][channel["target"]["node"]]["name"]
            for channel in fire["channels"] if channel["target"]["path"] == "rotation"
        }
        assert {"thigh.L", "thigh.R", "shin.L", "shin.R", "foot.L", "foot.R"} <= rotation_nodes

@pytest.mark.parametrize("model_id", ["power_armor", "power_armor_heavy"])
def test_playable_armor_fire_has_a_right_arm_channel(model_id):
    path = Path("E:/CyberCity2085-3d-lab/outputs/playable-armor-weapon-fit") / model_id / "robot_actions.glb"
    if not path.is_file():
        pytest.skip("Playable heavy armor export is not installed")
    with path.open("rb") as stream:
        _, _, _, json_size, _ = struct.unpack("<4s4I", stream.read(20))
        model = json.loads(stream.read(json_size))
    shoot = next(clip for clip in model["animations"] if clip["name"] == "Shoot")
    assert any(
        target["path"] == "rotation" and model["nodes"][target["node"]]["name"] == "upper_arm.R"
        for channel in shoot["channels"]
        if (target := channel["target"])
    )

@pytest.mark.parametrize("output", [
    "samurai-heavy-shoulder-fit",
    "corporate-commander-robot-rigs/enemy_corp_37_robot_commander/fire",
    "corporate-commander-robot-rigs/enemy_corp_samurai_robot_commander/fire",
    "corporate-elite-robot-rigs/enemy_corp_37_robot_elite/fire",
    "corporate-elite-robot-rigs/enemy_corp_samurai_robot_elite/fire",
    "corporate-grunt-robot-rigs/enemy_corp_37_robot_grunt/fire",
    "corporate-grunt-robot-rigs/enemy_corp_samurai_robot_grunt/fire",
    "corporate-heavy-robot-rigs/enemy_corp_37_robot_heavy/fire",
    "corporate-heavy-robot-rigs/enemy_corp_samurai_robot_heavy/fire",
])
def test_corporate_models_use_individual_skinned_animations(output):
    path = Path("E:/CyberCity2085-3d-lab/outputs") / output / "robot_actions.glb"
    if not path.is_file():
        pytest.skip("Corporate actor export is not installed")
    with path.open("rb") as stream:
        _, _, _, json_size, _ = struct.unpack("<4s4I", stream.read(20))
        model = json.loads(stream.read(json_size))
    joints = set(model["skins"][0]["joints"])
    assert {clip["name"] for clip in model["animations"]} >= {"Idle", "Walk", "Melee", "Hit", "Death", "Shoot"}
    for clip in model["animations"]:
        assert any(channel["target"]["node"] in joints for channel in clip["channels"]), clip["name"]

def test_formation_paint_preserves_geometry_animations_and_textures():
    from pathlib import Path
    import sys
    sys.path.insert(0, str(Path(__file__).parent))
    from glb_document import Glb

    root = Path("E:/CyberCity2085-3d-lab/outputs")
    candidates = root / "corporate-robot-formation/individual"
    if not candidates.is_dir():
        pytest.skip("Corporate formation material exports are not installed")
    for role in ("grunt", "elite", "heavy", "commander"):
        for faction in ("corp_37", "corp_samurai"):
            key = f"enemy_{faction}_robot_{role}"
            source = Glb(root / f"corporate-{role}-robot-rigs" / key / "fire/robot_actions.glb")
            result = Glb(candidates / f"{key}.glb")
            assert source.bin == result.bin
            assert source.doc["animations"] == result.doc["animations"]
            assert source.doc["skins"] == result.doc["skins"]
            for material in result.doc["materials"]:
                paint = material["pbrMetallicRoughness"]
                assert paint["baseColorTexture"] and paint["metallicFactor"] == 0.38

def test_windows_actor_staging_allowlists_only_reviewed_models():
    from portable_catalogue import ACTOR_EXPORTS, RELEASE_ACTOR_IDS, STATIC_WRECK_IDS, portable_actor_exports

    if not Path("E:/CyberCity2085-3d-lab/current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    actors = portable_actor_exports()
    assert set(actors) == {f"{role}.glb" for role in ACTOR_EXPORTS} | {
        f"individual/{key}.glb" for key in RELEASE_ACTOR_IDS
    }
    for key in RELEASE_ACTOR_IDS:
        with actors[f"individual/{key}.glb"].open("rb") as stream:
            _, _, _, json_size, _ = struct.unpack("<4s4I", stream.read(20))
            model = json.loads(stream.read(json_size))
            assert bool(model.get("animations")) == (key not in STATIC_WRECK_IDS), key


@pytest.mark.parametrize(("key", "clips"), [
    ("vehicle_terrestrial_military_01_battle_tank", {"Wheel_Roll", "Shoot"}),
    ("vehicle_terrestrial_military_03_apc", {"Wheel_Roll"}),
    ("vehicle_terrestrial_military_06_recon_buggy", {"Wheel_Roll"}),
])
def test_armored_vehicle_release_keeps_textured_paint_and_articulation(key, clips):
    from io import BytesIO
    from PIL import Image
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"])
    staged = model.doc
    paint = staged["materials"][0]
    assert paint["pbrMetallicRoughness"]["metallicFactor"] == pytest.approx(1.0)
    assert "baseColorTexture" in paint["pbrMetallicRoughness"]
    assert clips <= {clip["name"] for clip in staged["animations"]}
    if key.endswith("_recon_buggy"):
        assert paint["doubleSided"] is True
    texture = paint["pbrMetallicRoughness"]["metallicRoughnessTexture"]["index"]
    image = staged["images"][staged["textures"][texture]["source"]]
    view = staged["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as packed:
        _, roughness, metalness = packed.convert("RGB").split()
        for channel in (roughness, metalness):
            low, high = channel.getextrema()
            assert 0 < low < high < 255, key


@pytest.mark.parametrize("key", [
    "enemy_mutant_04_four_arm_brawler",
    "enemy_starver_20_long_claw",
    "enemy_starver_14_tech_worker",
    "enemy_starver_19_corpse_soldier",
    "enemy_mutant_animal_05_six_leg_wolf",
    "enemy_mutant_animal_20_bat_wing_dog",
    "enemy_raider_01_sawblade_marauder",
    "enemy_mutant_13_scrap_shield",
    "vehicle_aerial_military_05_attack_hover_drone",
    "vehicle_aerial_military_07_armored_recon_flyer",
    "agent_diverse_19_drone_handler", "agent_diverse_16_heavy_breacher",
    "agent_diverse_02_longcoat_gunner",
    "vehicle_terrestrial_military_09_anti_air_truck",
    "vehicle_terrestrial_military_07_drone_command_halftrack",
    "vehicle_aerial_military_05_attack_hover_drone_crashed",
    "vehicle_aerial_military_09_electronic_warfare_drone_crashed",
])
def test_tactical_albedo_grade_preserves_mesh_and_motion(key):
    from copy import deepcopy
    from finish_biological_albedo import grade_albedo
    from glb_document import Glb
    from portable_catalogue import LAB

    path = LAB / "current-catalogue/actors_3d/individual" / f"{key}.glb"
    if not path.is_file():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(path)
    original = deepcopy(model.doc)
    binary = bytes(model.bin)
    grade_albedo(model, key)
    for section in ("nodes", "meshes", "skins", "animations", "accessors", "materials"):
        assert model.doc.get(section) == original.get(section)
    assert model.bin[:len(binary)] == binary
    assert model.doc["images"] != original["images"]
    if key == "agent_diverse_16_heavy_breacher":
        body, = [node for node in original["nodes"] if node.get("name") == "geometry_0" and "skin" in node]
        primitive, = original["meshes"][body["mesh"]]["primitives"]
        texture = original["materials"][primitive["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        changed = [index for index, (old, new) in enumerate(zip(original["images"], model.doc["images"], strict=True))
                   if old != new]
        assert changed == [original["textures"][texture]["source"]]


def test_drone_handler_grade_preserves_cyan_helmet_and_neutral_details():
    from finish_biological_albedo import olive_fabric_mask
    from PIL import Image

    atlas = Image.new("RGB", (4, 1))
    atlas.putdata([(91, 83, 47), (15, 108, 104), (94, 94, 94), (141, 54, 41)])
    olive, cyan, neutral, red = olive_fabric_mask(atlas).tobytes()
    assert olive > 200
    assert (cyan, neutral, red) == (0, 0, 0)


def test_longcoat_grade_preserves_gold_trim_and_deep_shadows():
    from finish_biological_albedo import dark_fabric_mask
    from PIL import Image

    atlas = Image.new("RGB", (4, 1))
    atlas.putdata([(66, 63, 55), (123, 86, 21), (8, 8, 8), (166, 150, 133)])
    charcoal, gold, shadow, bright = dark_fabric_mask(atlas).tobytes()
    assert charcoal > 200
    assert (gold, shadow, bright) == (0, 0, 0)


def test_hover_drone_rotor_finish_preserves_hull_and_rotation():
    from copy import deepcopy
    from hashlib import sha256

    from finish_hover_drone_rotor import finish_rotor
    from glb_document import Glb
    from portable_catalogue import LAB

    key = "vehicle_aerial_military_05_attack_hover_drone.glb"
    source = LAB / "current-catalogue/actors_3d/individual" / key
    if not source.is_file():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(source)
    if any(m["name"] == "Worn rotor alloy" for m in model.doc["materials"]):
        source = LAB / "outputs/attack-hover-rotor" / ("original-" + key)
        if not source.is_file():
            pytest.skip("Original rotor export is unavailable")
        model = Glb(source)
    original = deepcopy(model.doc)
    binary = sha256(model.bin).digest()
    length = len(model.bin)
    finish_rotor(model)
    rotor, = (node["mesh"] for node in original["nodes"] if node["name"] == "TaxiRotor_1")
    for i, mesh in enumerate(model.doc["meshes"]):
        if i != rotor:
            assert mesh == original["meshes"][i]
    part, = model.doc["meshes"][rotor]["primitives"]
    before, = original["meshes"][rotor]["primitives"]
    assert {k: v for k, v in part["attributes"].items() if k != "TEXCOORD_1"} == before["attributes"]
    assert part["indices"] == before["indices"]
    assert model.doc["materials"][part["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["texCoord"] == 1
    assert model.doc["nodes"] == original["nodes"]
    assert model.doc["animations"] == original["animations"]
    assert sha256(model.bin[:length]).digest() == binary


def test_shared_portable_map_files_preserve_source_geometry():
    from collections import defaultdict
    from hashlib import file_digest
    from portable_catalogue import portable_catalogue

    if not Path("E:/CyberCity2085-3d-lab/current-catalogue/maps_3d").is_dir():
        pytest.skip("Experimental map catalogue is not installed")
    maps, _ = portable_catalogue()
    shared = defaultdict(list)
    for key, model in maps.items():
        shared[model].append(Path("assets/maps") / key)

    for identifiers in shared.values():
        reference, *aliases = identifiers
        if not aliases:
            continue
        with reference.with_suffix(".png").open("rb") as image:
            reference_digest = file_digest(image, "sha256").digest()
        for alias in aliases:
            with alias.with_suffix(".png").open("rb") as image:
                assert file_digest(image, "sha256").digest() == reference_digest, alias
            for suffix, metadata in ((".walls.json", "image"), (".wall-traces.json", "same_pixels_as")):
                original, duplicate = (
                    json.loads(path.with_suffix(suffix).read_text(encoding="utf-8-sig"))
                    for path in (reference, alias)
                )
                original.pop(metadata, None)
                duplicate.pop(metadata, None)
                assert original == duplicate, alias

def test_drone_carrier_rotor_joints_are_animated():
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()["individual/enemy_giant_robot_07_drone_carrier.glb"]).doc
    rotors = {i for i, node in enumerate(model["nodes"]) if node.get("name", "").startswith("CarrierRotor_")}
    assert len(rotors) == 4
    for clip in model["animations"]:
        animated = {channel["target"]["node"] for channel in clip["channels"]
                    if channel["target"]["path"] == "rotation"}
        assert rotors <= animated, clip["name"]

@pytest.mark.parametrize(("key", "wheel_count"), [
    ("vehicle_terrestrial_civil_01_neon_taxi", 4),
    ("vehicle_terrestrial_civil_02_courier_van", 4),
    ("vehicle_terrestrial_civil_03_street_food_truck", 4),
    ("vehicle_terrestrial_civil_04_armored_ambulance", 4),
    ("vehicle_terrestrial_civil_05_executive_sedan", 4),
    ("vehicle_terrestrial_civil_06_utility_crawler", 4),
    ("vehicle_terrestrial_civil_09_delivery_rover", 6),
    ("vehicle_terrestrial_civil_10_bus_shuttle", 4),
    ("vehicle_terrestrial_military_02_missile_truck", 8),
    ("vehicle_terrestrial_military_04_riot_crawler", 12),
    ("vehicle_terrestrial_military_05_railgun_destroyer", 10),
    ("vehicle_terrestrial_military_09_anti_air_truck", 6),
    ("vehicle_terrestrial_military_10_shield_generator_carrier", 4),
])
def test_ground_vehicle_wheel_animation_covers_every_wheel(key, wheel_count):
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"]).doc
    wheels = {i for i, node in enumerate(model["nodes"]) if node.get("name", "").startswith("VehicleWheel_")}
    assert len(wheels) == wheel_count
    clip = next(clip for clip in model["animations"] if clip["name"] == "Wheel_Roll")
    shoes = {i for i, node in enumerate(model["nodes"]) if node.get("name", "").startswith("TrackShoe_")}
    if key.endswith("_railgun_destroyer"):
        assert len(shoes) == 72
        for path in ("translation", "scale"):
            assert shoes == {channel["target"]["node"] for channel in clip["channels"]
                             if channel["target"]["path"] == path}
    assert wheels | shoes == {channel["target"]["node"] for channel in clip["channels"]
                              if channel["target"]["path"] == "rotation"}

@pytest.mark.parametrize(("key", "scanner_count"), [
    ("vehicle_terrestrial_military_07_drone_command_halftrack", 2),
    ("vehicle_terrestrial_military_08_mine_clearer", 1),
])
def test_tracked_vehicle_scanner_animation_covers_every_mount(key, scanner_count):
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"]).doc
    dishes = {i for i, node in enumerate(model["nodes"]) if node.get("name", "").startswith("CommandScanner_")}
    assert len(dishes) == scanner_count
    idle = next(clip for clip in model["animations"] if clip["name"] == "Idle")
    assert dishes == {channel["target"]["node"] for channel in idle["channels"]
                      if channel["target"]["path"] == "rotation"}

@pytest.mark.parametrize(("key", "rotor_count"), [
    ("vehicle_aerial_civil_05_commuter_skimmer", 2),
    ("vehicle_aerial_civil_06_aero_limo", 4),
    ("vehicle_aerial_civil_09_passenger_shuttle", 2),
    ("vehicle_aerial_civil_08_maintenance_hover_crane", 4),
    ("vehicle_aerial_civil_10_delivery_blimp_drone", 2),
    ("vehicle_aerial_military_02_vtol_troop_carrier", 2),
    ("vehicle_aerial_military_03_vtol_missile_interceptor", 2),
    ("vehicle_aerial_military_04_vtol_stealth_dropship", 2),
    ("vehicle_aerial_military_05_attack_hover_drone", 1),
])
def test_rotorcraft_spin_every_rotor(key, rotor_count):
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"]).doc
    rotors = {i for i, node in enumerate(model["nodes"]) if node.get("name", "").startswith("TaxiRotor_")}
    assert len(rotors) == rotor_count
    spin = next(clip for clip in model["animations"] if clip["name"] == "Rotor_Spin")
    assert rotors == {channel["target"]["node"] for channel in spin["channels"]
                      if channel["target"]["path"] == "rotation"}

@pytest.mark.parametrize("key", [
    "vehicle_aerial_military_06_railgun_strike_craft",
    "vehicle_aerial_military_08_heavy_bomber_skimmer",
    "vehicle_aerial_military_09_electronic_warfare_drone",
    "vehicle_aerial_military_10_command_airship_platform",
])
def test_thruster_airframes_have_hover_and_travel_motion(key):
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"]).doc
    hull = next(i for i, node in enumerate(model["nodes"]) if node.get("name") == "HoverAirframe")
    clips = {clip["name"]: clip for clip in model["animations"]}
    for name in ("Idle", "Walk"):
        assert {"translation", "rotation"} <= {
            channel["target"]["path"] for channel in clips[name]["channels"]
            if channel["target"]["node"] == hull
        }

@pytest.mark.parametrize("key, expected_clips", [
    ("enemy_raider_05_bike_scout", {"Wheel_Roll", "Death", "Hit", "Shoot", "Idle"}),
    ("vehicle_aerial_military_07_armored_recon_flyer", {"Rotor_Spin"}),
])
def test_scout_vehicle_paint_preserves_tactical_clips(key, expected_clips):
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()[f"individual/{key}.glb"]).doc
    painted = [
        material["pbrMetallicRoughness"]
        for material in model["materials"]
        if "baseColorTexture" in material.get("pbrMetallicRoughness", {})
    ]
    factors = {paint.get("metallicFactor", 1.0) for paint in painted}
    assert 0.48 in factors and 1.0 not in factors
    assert expected_clips <= {clip["name"] for clip in model["animations"]}


def test_aegis_shield_and_cannon_follow_separate_arms():
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    model = Glb(portable_actor_exports()["individual/power_armor_aegis.glb"]).doc
    nodes = {node["name"]: node for node in model["nodes"]}
    tripo_rig = "mixamorig:RightForeArm" in nodes
    right_arm, left_arm = (
        ("mixamorig:RightForeArm", "mixamorig:LeftForeArm") if tripo_rig else ("forearm.R", "forearm.L")
    )
    right_children = [model["nodes"][index]["name"] for index in nodes[right_arm]["children"]]
    left_children = [model["nodes"][index]["name"] for index in nodes[left_arm]["children"]]
    assert "AegisShield" in right_children
    assert "WeaponMuzzle" in left_children
    if tripo_rig:
        assert "EquipmentPlasma_Aegis" in left_children
        assert "mesh" in nodes["EquipmentPlasma_Aegis"]
    shield = model["meshes"][nodes["AegisShield"]["mesh"]]["primitives"][0]
    assert {"TEXCOORD_0", "COLOR_0"} & shield["attributes"].keys()
    assert {"Shoot", "Melee", "CoverStudy"} <= {clip["name"] for clip in model["animations"]}


def test_corporate_robot_snipers_use_distinct_armed_meshes():
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    exports = portable_actor_exports()
    meshes = []
    for faction in ("corp_37", "corp_samurai"):
        model = Glb(exports[f"individual/enemy_{faction}_robot_sniper.glb"])
        assert any(node["name"] == "WeaponMuzzle" for node in model.doc["nodes"])
        assert {"Idle", "Walk", "Shoot", "Hit", "Death"} <= {clip["name"] for clip in model.doc["animations"]}
        primitive = model.doc["meshes"][0]["primitives"][0]
        meshes.append(model.values(primitive["attributes"]["POSITION"]))
    assert meshes[0] != meshes[1]


def test_corporate_psi_specialists_have_a_moving_cast_gesture():
    from append_agent_hit import clip_tracks, samples
    from build_corporate_specialists import SPECIALISTS
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    exports = portable_actor_exports()
    for key in SPECIALISTS:
        if not key.endswith("_psi"):
            continue
        model = Glb(exports[f"individual/{key}.glb"])
        tracks = {
            model.doc["nodes"][target["node"]]["name"]: samples(model, sampler["output"])
            for target, sampler in clip_tracks(model, "PsiCast") if target["path"] == "rotation"
        }
        for joint in ("upper_arm.R", "forearm.R", "head"):
            values = tracks[joint]
            assert tuple(values[:4]) != tuple(values[12:16]), (key, joint)


def test_armored_snipers_have_a_visible_weapon_and_hand_bound_muzzle():
    from build_corporate_specialists import SNIPER_WEAPONS
    from glb_document import Glb
    from portable_catalogue import LAB, portable_actor_exports

    if not (LAB / "current-catalogue/actors_3d/individual").is_dir():
        pytest.skip("Experimental actor catalogue is not installed")
    exports = portable_actor_exports()
    for key, weapon in SNIPER_WEAPONS.items():
        model = Glb(exports[f"individual/{key}.glb"]).doc
        nodes = {node["name"]: node for node in model["nodes"]}
        assert "mesh" in nodes[weapon]
        assert "WeaponMuzzle" in [model["nodes"][index]["name"] for index in nodes["hand_r"]["children"]]
