"""Run a real mission handoff without opening a campaign save."""
from pathlib import Path
import csv
import json
import os
import subprocess

import pytest

from game.battle_maps import build_battle_map_catalog
from game.combat.godot_bridge import (
    GODOT_COMBAT_PROJECT_DIR, find_godot_executable, resolve_3d_map,
)
from tools.verify_studio_arrivals import assess, prepare, run, studio_deployment


@pytest.mark.parametrize("name,role,sex,profile", [
    ("Agent 4", "samurai", "", "oracle"),
    ("Ash", "samurai", "female", "female08"),
    ("Lumen", "sniper", "female", "female08"),
    ("Psi-30", "psi", "female", "female08"),
    ("Samurai-36", "samurai", "male", "male01"),
    ("Sniper-23", "sniper", "male", "male01"),
    ("Psi-66", "psi", "male", "male01"),
    ("Samurai-116", "samurai", "male", "male02"),
    ("Sniper-151", "sniper", "male", "male02"),
    ("Psi-2", "psi", "male", "male02"),
    ("Samurai-20", "samurai", "male", "male03"),
    ("Sniper-18", "sniper", "male", "male03"),
    ("Psi-44", "psi", "male", "male03"),
    ("Samurai-56", "samurai", "male", "male04"),
    ("Sniper-5", "sniper", "male", "male04"),
    ("Psi-12", "psi", "male", "male04"),
    ("Samurai-16", "samurai", "male", "male05"),
    ("Sniper-103", "sniper", "male", "male05"),
    ("Psi-14", "psi", "male", "male05"),
    ("Samurai-24", "samurai", "male", "male06"),
    ("Sniper-32", "sniper", "male", "male06"),
    ("Psi-41", "psi", "male", "male06"),
    ("Samurai-85", "samurai", "male", "male08"),
    ("Sniper-42", "sniper", "male", "male08"),
    ("Psi-129", "psi", "male", "male08"),
    ("Samurai-11", "samurai", "male", "male09"),
    ("Sniper-37", "sniper", "male", "male09"),
    ("Psi-140", "psi", "male", "male09"),
    ("Samurai-10", "samurai", "male", "male10"),
    ("Sniper-7", "sniper", "male", "male10"),
    ("Psi-22", "psi", "male", "male10"),
    ("Samurai-57", "samurai", "male", "male11"),
    ("Sniper-1", "sniper", "male", "male11"),
    ("Psi-85", "psi", "male", "male11"),
    ("Samurai-132", "samurai", "male", "male12"),
    ("Sniper-13", "sniper", "male", "male12"),
    ("Psi-57", "psi", "male", "male12"),
    ("Samurai-47", "samurai", "male", "male13"),
    ("Sniper-54", "sniper", "male", "male13"),
    ("Psi-35", "psi", "male", "male13"),
    ("Samurai-119", "samurai", "male", "male15"),
    ("Sniper-69", "sniper", "male", "male15"),
    ("Psi-288", "psi", "male", "male15"),
    ("Samurai-50", "samurai", "male", "male17"),
    ("Sniper-110", "sniper", "male", "male17"),
    ("Psi-9", "psi", "male", "male17"),
    ("Samurai-35", "samurai", "male", "male18"),
    ("Sniper-77", "sniper", "male", "male18"),
    ("Psi-139", "psi", "male", "male18"),
    ("Samurai-1", "samurai", "male", "male19"),
    ("Sniper-97", "sniper", "male", "male19"),
    ("Psi-63", "psi", "male", "male19"),
    ("Samurai-39", "samurai", "male", "male21"),
    ("Sniper-3", "sniper", "male", "male21"),
    ("Psi-33", "psi", "male", "male21"),
    ("Samurai-34", "samurai", "male", "male22"),
    ("Sniper-62", "sniper", "male", "male22"),
    ("Psi-86", "psi", "male", "male22"),
    ("Samurai-13", "samurai", "male", "male23"),
    ("Sniper-78", "sniper", "male", "male23"),
    ("Psi-3", "psi", "male", "male23"),
    ("Samurai-142", "samurai", "male", "male24"),
    ("Sniper-50", "sniper", "male", "male24"),
    ("Psi-13", "psi", "male", "male24"),
    ("Samurai-29", "samurai", "male", "male26"),
    ("Sniper-109", "sniper", "male", "male26"),
    ("Psi-36", "psi", "male", "male26"),
    ("Samurai-5", "samurai", "male", "male27"),
    ("Sniper-2", "sniper", "male", "male27"),
    ("Psi-37", "psi", "male", "male27"),
    ("Samurai-6", "samurai", "male", "male28"),
    ("Sniper-6", "sniper", "male", "male28"),
    ("Psi-328", "psi", "male", "male28"),
    ("Samurai-87", "samurai", "male", "male29"),
    ("Sniper-63", "sniper", "male", "male29"),
    ("Psi-1", "psi", "male", "male29"),
    ("Samurai-30", "samurai", "male", "male30"),
    ("Sniper-24", "sniper", "male", "male30"),
    ("Psi-17", "psi", "male", "male30"),
    ("Samurai-63", "samurai", "male", "male31"),
    ("Sniper-8", "sniper", "male", "male31"),
    ("Psi-7", "psi", "male", "male31"),
    ("Samurai-38", "samurai", "male", "male32"),
    ("Sniper-11", "sniper", "male", "male32"),
    ("Psi-101", "psi", "male", "male32"),
    ("Samurai-46", "samurai", "male", "male33"),
    ("Sniper-61", "sniper", "male", "male33"),
    ("Psi-77", "psi", "male", "male33"),
    ("Samurai-7", "samurai", "male", "male34"),
    ("Sniper-74", "sniper", "male", "male34"),
    ("Psi-21", "psi", "male", "male34"),
    ("Samurai-40", "samurai", "male", "male35"),
    ("Sniper-160", "sniper", "male", "male35"),
    ("Psi-18", "psi", "male", "male35"),
    ("Samurai-76", "samurai", "male", "male36"),
    ("Sniper-33", "sniper", "male", "male36"),
    ("Psi-130", "psi", "male", "male36"),
    ("Samurai-187", "samurai", "male", "male37"),
    ("Sniper-9", "sniper", "male", "male37"),
    ("Psi-67", "psi", "male", "male37"),
    ("Samurai-176", "samurai", "male", "male38"),
    ("Sniper-45", "sniper", "male", "male38"),
    ("Psi-27", "psi", "male", "male38"),
    ("Samurai-97", "samurai", "male", "male39"),
    ("Sniper-46", "sniper", "male", "male39"),
    ("Psi-74", "psi", "male", "male39"),
    ("Samurai-77", "samurai", "male", "male40"),
    ("Sniper-16", "sniper", "male", "male40"),
    ("Psi-155", "psi", "male", "male40"),
    ("Samurai-88", "samurai", "male", "male41"),
    ("Sniper-10", "sniper", "male", "male41"),
    ("Psi-82", "psi", "male", "male41"),
    ("Samurai-102", "samurai", "male", "male42"),
    ("Sniper-14", "sniper", "male", "male42"),
    ("Psi-53", "psi", "male", "male42"),
    ("Samurai-23", "samurai", "male", "male43"),
    ("Sniper-25", "sniper", "male", "male43"),
    ("Psi-51", "psi", "male", "male43"),
    ("Samurai-12", "samurai", "male", "male44"),
    ("Sniper-12", "sniper", "male", "male44"),
    ("Psi-16", "psi", "male", "male44"),
    ("Samurai-26", "samurai", "male", "male45"),
    ("Sniper-41", "sniper", "male", "male45"),
    ("Psi-60", "psi", "male", "male45"),
    ("Warden", "samurai", "male", "male46"),
    ("Sniper-29", "sniper", "male", "male46"),
    ("Psi-15", "psi", "male", "male46"),
    ("Samurai-21", "samurai", "male", "male48"),
    ("Sniper-40", "sniper", "male", "male48"),
    ("Psi-65", "psi", "male", "male48"),
    ("Samurai-14", "samurai", "male", "male50"),
    ("Sniper-58", "sniper", "male", "male50"),
    ("Psi-28", "psi", "male", "male50"),
    ("Samurai-6", "samurai", "female", "female50"),
    ("Sniper-57", "sniper", "female", "female50"),
    ("Psi-135", "psi", "female", "female50"),
    ("Samurai-85", "samurai", "female", "female49"),
    ("Sniper-209", "sniper", "female", "female49"),
    ("Psi-22", "psi", "female", "female49"),
    ("Samurai-2", "samurai", "female", "female48"),
    ("Sniper-10", "sniper", "female", "female48"),
    ("Psi-249", "psi", "female", "female48"),
    ("Samurai-30", "samurai", "female", "female47"),
    ("Sniper-35", "sniper", "female", "female47"),
    ("Psi-61", "psi", "female", "female47"),
    ("Samurai-45", "samurai", "female", "female46"),
    ("Sniper-16", "sniper", "female", "female46"),
    ("Psi-23", "psi", "female", "female46"),
    ("Samurai-4", "samurai", "female", "female45"),
    ("Sniper-147", "sniper", "female", "female45"),
    ("Psi-102", "psi", "female", "female45"),
    ("Samurai-8", "samurai", "female", "female43"),
    ("Sniper-77", "sniper", "female", "female43"),
    ("Psi-70", "psi", "female", "female43"),
    ("Samurai-26", "samurai", "female", "female42"),
    ("Sniper-76", "sniper", "female", "female42"),
    ("Psi-13", "psi", "female", "female42"),
    ("Samurai-32", "samurai", "female", "female41"),
    ("Sniper-55", "sniper", "female", "female41"),
    ("Psi-96", "psi", "female", "female41"),
    ("Samurai-48", "samurai", "female", "female40"),
    ("Sniper-5", "sniper", "female", "female40"),
    ("Psi-36", "psi", "female", "female40"),
    ("Samurai-53", "samurai", "female", "female38"),
    ("Sniper-25", "sniper", "female", "female38"),
    ("Psi-2", "psi", "female", "female38"),
    ("Samurai-15", "samurai", "female", "female37"),
    ("Sniper-15", "sniper", "female", "female37"),
    ("Psi-5", "psi", "female", "female37"),
    ("Samurai-154", "samurai", "female", "female36"),
    ("Sniper-22", "sniper", "female", "female36"),
    ("Psi-29", "psi", "female", "female36"),
    ("Samurai-49", "samurai", "female", "female35"),
    ("Sniper-11", "sniper", "female", "female35"),
    ("Psi-104", "psi", "female", "female35"),
    ("Samurai-231", "samurai", "female", "female34"),
    ("Sniper-45", "sniper", "female", "female34"),
    ("Psi-19", "psi", "female", "female34"),
    ("Samurai-256", "samurai", "female", "female33"),
    ("Sniper-33", "sniper", "female", "female33"),
    ("Psi-101", "psi", "female", "female33"),
    ("Samurai-44", "samurai", "female", "female32"),
    ("Sniper-108", "sniper", "female", "female32"),
    ("Psi-12", "psi", "female", "female32"),
    ("Samurai-21", "samurai", "female", "female31"),
    ("Sniper-21", "sniper", "female", "female31"),
    ("Psi-77", "psi", "female", "female31"),
    ("Samurai-16", "samurai", "female", "female30"),
    ("Sniper-12", "sniper", "female", "female30"),
    ("Psi-11", "psi", "female", "female30"),
    ("Samurai-9", "samurai", "female", "female28"),
    ("Sniper-36", "sniper", "female", "female28"),
    ("Psi-31", "psi", "female", "female28"),
    ("Vanta", "sniper", "female", "female27"),
    ("Samurai-43", "samurai", "female", "female27"),
    ("Psi-40", "psi", "female", "female27"),
    ("Mantis", "samurai", "female", "female26"),
    ("Sniper-163", "sniper", "female", "female26"),
    ("Psi-9", "psi", "female", "female26"),
    ("Samurai-13", "samurai", "female", "female25"),
    ("Sniper-60", "sniper", "female", "female25"),
    ("Psi-39", "psi", "female", "female25"),
    ("Samurai-59", "samurai", "female", "female24"),
    ("Sniper-100", "sniper", "female", "female24"),
    ("Psi-21", "psi", "female", "female24"),
    ("Morrow", "psi", "female", "female23"),
    ("Samurai-74", "samurai", "female", "female23"),
    ("Sniper-20", "sniper", "female", "female23"),
    ("Samurai-258", "samurai", "female", "female22"),
    ("Sniper-56", "sniper", "female", "female22"),
    ("Psi-97", "psi", "female", "female22"),
    ("Samurai-19", "samurai", "female", "female21"),
    ("Sniper-192", "sniper", "female", "female21"),
    ("Psi-129", "psi", "female", "female21"),
    ("Samurai-17", "samurai", "female", "female20"),
    ("Sniper-94", "sniper", "female", "female20"),
    ("Psi-55", "psi", "female", "female20"),
    ("Samurai-24", "samurai", "female", "female19"),
    ("Sniper-114", "sniper", "female", "female19"),
    ("Psi-169", "psi", "female", "female19"),
    ("Samurai-12", "samurai", "female", "female18"),
    ("Sniper-46", "sniper", "female", "female18"),
    ("Psi-25", "psi", "female", "female18"),
    ("Samurai-42", "samurai", "female", "female17"),
    ("Sniper-116", "sniper", "female", "female17"),
    ("Psi-48", "psi", "female", "female17"),
    ("Samurai-168", "samurai", "female", "female16"),
    ("Sniper-24", "sniper", "female", "female16"),
    ("Psi-57", "psi", "female", "female16"),
    ("Oracle", "psi", "female", "female15"),
    ("Samurai-31", "samurai", "female", "female15"),
    ("Sniper-156", "sniper", "female", "female15"),
    ("Iris", "sniper", "female", "female14"),
    ("Samurai-22", "samurai", "female", "female14"),
    ("Psi-54", "psi", "female", "female14"),
    ("Samurai-56", "samurai", "female", "female13"),
    ("Sniper-69", "sniper", "female", "female13"),
    ("Psi-46", "psi", "female", "female13"),
    ("Samurai-131", "samurai", "female", "female12"),
    ("Sniper-85", "sniper", "female", "female12"),
    ("Psi-26", "psi", "female", "female12"),
    ("Samurai-23", "samurai", "female", "female11"),
    ("Sniper-51", "sniper", "female", "female11"),
    ("Psi-37", "psi", "female", "female11"),
    ("Samurai-96", "samurai", "female", "female09"),
    ("Sniper-65", "sniper", "female", "female09"),
    ("Psi-10", "psi", "female", "female09"),
    ("Samurai-46", "samurai", "female", "female05"),
    ("Sniper-88", "sniper", "female", "female05"),
    ("Psi-14", "psi", "female", "female05"),
    ("Samurai-76", "samurai", "female", "female03"),
    ("Sniper-102", "sniper", "female", "female03"),
    ("Psi-18", "psi", "female", "female03"),
    ("Samurai-33", "samurai", "female", "female01"),
    ("Sniper-119", "sniper", "female", "female01"),
    ("Psi-20", "psi", "female", "female01"),
    ("Viper", "samurai", "female", "female10"),
    ("Sniper-9", "sniper", "female", "female10"),
    ("Psi-15", "psi", "female", "female10"),
    ("Echo", "sniper", "female", "female07"),
    ("Samurai-92", "samurai", "female", "female07"),
    ("Psi-62", "psi", "female", "female07"),
    ("Static", "sniper", "female", "female04"),
    ("Samurai-25", "samurai", "female", "female04"),
    ("Psi-17", "psi", "female", "female04"),
    ("Warden", "samurai", "female", "female02"),
    ("Sniper-19", "sniper", "female", "female02"),
    ("Psi-60", "psi", "female", "female02"),
    ("Hex", "psi", "female", "female39"),
    ("Nova", "psi", "female", "female39"),
    ("Samurai-71", "samurai", "female", "female39"),
    ("Sniper-49", "sniper", "female", "female39"),
    ("Kestrel", "samurai", "female", "female44"),
    ("Wisp", "psi", "female", "female44"),
    ("Sniper-13", "sniper", "female", "female44"),
    ("Katana", "samurai", "female", "female29"),
    ("Pulse", "sniper", "female", "female29"),
    ("Psi-16", "psi", "female", "female29"),
    ("Static", "sniper", "male", "male25"),
    ("Morrow", "psi", "male", "male25"),
    ("Samurai-9", "samurai", "male", "male25"),
    ("Kestrel", "samurai", "male", "male20"),
    ("Echo", "sniper", "male", "male20"),
    ("Psi-197", "psi", "male", "male20"),
    ("Katana", "samurai", "male", "male07"),
    ("Wisp", "psi", "male", "male07"),
    ("Sniper-22", "sniper", "male", "male07"),
    ("Vanta", "sniper", "male", "male47"),
    ("Iris", "sniper", "male", "male47"),
    ("Null", "psi", "male", "male47"),
    ("Siren", "psi", "male", "male47"),
    ("Robot-133", "robot", "", "robot02"),
    ("Robot-26", "robot", "", "robot03"),
    ("Robot-90", "robot", "", "robot04"),
    ("Robot-32", "robot", "", "robot05"),
    ("Robot-37", "robot", "", "robot06"),
    ("Robot-33", "robot", "", "robot07"),
    ("Robot-97", "robot", "", "robot08"),
    ("Robot-308", "robot", "", "robot09"),
    ("Rampart", "robot", "", "robot10"),
    ("Robot-16", "robot", "", "robot11"),
    ("Robot-64", "robot", "", "robot12"),
    ("Robot-11", "robot", "", "robot13"),
    ("Robot-31", "robot", "", "robot14"),
    ("Robot-51", "robot", "", "robot15"),
    ("Robot-43", "robot", "", "robot16"),
    ("Robot-15", "robot", "", "robot17"),
    ("Robot-113", "robot", "", "robot18"),
    ("Robot-65", "robot", "", "robot19"),
    ("Robot-30", "robot", "", "robot01"),
])
def test_renamed_recruit_keeps_arcade_face_in_arrival(tmp_path, name, role, sex, profile):
    from unittest.mock import patch
    from game.character import Character
    from game.combat.godot_bridge import write_godot_combat_handoff
    from game.management.equipment import equip_starter_loadout

    engine = find_godot_executable()
    entry = next(m for m in build_battle_map_catalog() if m.filename == "cybercity_inner_08_police_records.png")
    if not engine or not resolve_3d_map(entry.path):
        pytest.skip("Godot and native catalogue required")
    member = Character(name, role=role, sex=sex)
    equip_starter_loadout(member.loadout, member.role)
    state, mission = studio_deployment(("oracle",))
    state.characters = [member]
    state.selected_agent_names = [member.name]
    with patch("game.combat.godot_bridge.select_battle_map_entry", return_value=entry):
        path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "recruit.json")
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "200", "--fixed-fps", "24",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--script", "res://tests/studio_arrival_playback.gd", "--",
         str(path.resolve()), "--review-arrival", "--check-cast", "--verify-tactical"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SCRIPT ERROR" not in log, log
    assert f"ARRIVAL_LEAD {profile}" in log and "CAST_PRESENT 1" in log and "MAP true 1" in log, log
    assert f"CAST p0 {profile} {role} true pick=true" in log and "BOARD_REVEALED" in log, log


def test_squad_probe_changes_only_two_robot_visuals(tmp_path):
    from tools.studio_squad_probe import prepare_pair

    before, after = [json.loads(p.read_text(encoding="utf8")) for p in prepare_pair(tmp_path)]
    assert [u["studio_profile"] for u in before["squad"]] == ["rook", "longshot", "oracle", "", ""]
    assert [u["studio_profile"] for u in after["squad"][3:]] == ["robot10", "robot13"]
    for old, unit in zip(before["squad"][3:], after["squad"][3:]):
        assert old["visual_asset"].startswith("robot_recruit_")
        assert unit["visual_asset"] == "robot_combat"
        unit["visual_asset"] = old["visual_asset"]
        unit["studio_profile"] = ""
    assert after == before


def test_robot_panels_keep_geometry_and_paint_per_joint():
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "10",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--script", "res://tests/studio_robot_panels.gd"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    assert "PLATES wraith " in log and "PLATES robot13 " in log, log


def test_all_equipped_visuals_in_godot():
    from game.management.equipment import default_equipment_catalog

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    catalog = default_equipment_catalog()
    items = [item.id for slot in ("primary_weapon", "sidearm") for item in catalog[slot]]
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "5", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--script", "res://tests/studio_equipment.gd", "--", *items],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SCRIPT ERROR" not in log, log
    assert [line.split()[1] for line in log.splitlines() if line.startswith("ITEM_VISUAL ")] == items


def studio_handoff(path: Path, filename: str) -> Path:
    entry = next(m for m in build_battle_map_catalog() if m.filename == filename)
    if not resolve_3d_map(entry.path):
        pytest.skip(f"3D catalogue unavailable for {filename}")
    return prepare(path, entry)


@pytest.mark.parametrize("squad", [(), ("rook", "rook"), ("unknown",)])
def test_invalid_studio_formation(squad):
    with pytest.raises(ValueError):
        studio_deployment(squad)


@pytest.mark.parametrize("squad", [
    ("wraith-7",),
    ("null", "oracle"),
    ("wraith-7", "longshot", "rook"),
    ("oracle", "rook", "null", "longshot"),
])
def test_partial_studio_formation(tmp_path, squad):
    engine = find_godot_executable()
    entry = next(m for m in build_battle_map_catalog() if m.filename == "cybercity_inner_08_police_records.png")
    if not engine or not resolve_3d_map(entry.path):
        pytest.skip("Godot and native catalogue required")
    path = prepare(tmp_path / (entry.key + ".json"), entry, squad)
    units = json.loads(path.read_text(encoding="utf-8-sig"))["squad"]
    assert tuple(unit["name"].lower() for unit in units) == squad
    result = run(engine, tmp_path, entry, squad)
    log = path.with_suffix(".log").read_text(encoding="utf-8")
    assert result[6] == "PASS" and result[5] in squad, log
    assert assess(entry.key, result[1], log, 0)[6] == "FAIL"
    if len(squad) > 1:
        assert assess(entry.key, result[1], log, 0, squad[::-1])[6] == "FAIL"


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_persistent_studio_arrivals(tmp_path, monkeypatch):
    """Use the production host and session mailbox without a campaign window."""
    import time
    from game.combat.godot_bridge import write_godot_combat_handoff
    from game.combat.persistent_runtime import CombatRuntime
    from game.combat.session_protocol import atomic_json, create_session
    from game.combat.tactical_recovery import prepare_resume_payload
    from game.ui.screens.settings_screen import SettingsState
    from tools.verify_studio_arrivals import studio_deployment

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    maps = {entry.filename: entry for entry in build_battle_map_catalog()}
    cases = [("city_district_apartment_block.png", "wraith-7"),
             ("city_district_holo_square.png", None),
             ("city_exterior_elevated_freeway.png", "null")]
    if not all(resolve_3d_map(maps[name].path) for name, _ in cases):
        pytest.skip("3D catalogue unavailable")
    runtime = CombatRuntime(directory=tmp_path, executable=engine)
    monkeypatch.setattr("game.combat.godot_bridge.copy_audio_assets", lambda: None)
    monkeypatch.setattr("game.combat.win32_embed.get_current_process_hwnd", lambda: None)
    log = tmp_path / "host.log"
    launch = subprocess.Popen

    def recorded(command, **kwargs):
        return launch([command[0], "--log-file", str(log), "--audio-driver", "Dummy",
                       *command[1:]], **kwargs)

    def trace():
        return log.read_text(encoding="utf-8", errors="replace") if log.exists() else ""

    def wait(state, session_id="", ready=lambda: True):
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            runtime.tick()
            status = runtime.status()
            assert status["state"] not in ("stopped", "error"), (status, trace())
            if status["state"] == state and status["session_id"] == session_id and ready():
                assert status["pid"] == runtime.process.pid
                return
            time.sleep(.05)
        pytest.fail(f"{runtime.status()} {trace()}")

    try:
        with monkeypatch.context() as startup:
            startup.setattr(subprocess, "Popen", recorded)
            assert runtime.start(), runtime.error
        wait("idle")
        def play(path, lead, resume=None):
            path, session = create_session(state, mission, path)
            sid = session["session_id"]
            snapshot = Path(session["snapshot_path"])
            status = Path(session["status_path"])
            offset = len(trace())

            def acknowledged():
                try:
                    ack = json.loads(status.read_text(encoding="utf-8"))
                    saved = json.loads(snapshot.read_text(encoding="utf-8"))
                except (FileNotFoundError, PermissionError, json.JSONDecodeError):
                    return False
                return (ack["event"] == "combat_started" and ack["session_id"] == saved["session_id"] == sid
                        and (not lead or "ARRIVAL_FINISHED " in trace()[offset:]))

            runtime.submit(path, sid, (1280, 720))
            wait("busy", sid, acknowledged)
            runtime.park(sid)
            wait("idle", sid)
            segment = trace()[offset:]
            assert f"Combat renderer: native 3D | map: {entry.key} |" in segment, segment
            assert segment.count("TACTICAL COMBAT UI READY") == int(resume is None)
            assert segment.count("TACTICAL COMBAT UI RESUMED") == int(resume is not None)
            assert segment.count("ARRIVAL_STARTED ") == segment.count("ARRIVAL_FINISHED ") == int(bool(lead))
            if lead:
                assert f"ARRIVAL_STARTED {entry.key} {lead}" in segment
                assert float(segment.split("ARRIVAL_FINISHED ")[1].split()[0]) >= 4.2
            if resume:
                restored = json.loads(snapshot.read_text(encoding="utf-8"))["state"]
                for key in ("turn_side", "turn_number", "player_units", "enemy_units"):
                    assert restored[key] == resume["state"][key]
            return sid

        for i, (filename, lead) in enumerate(cases):
            entry = maps[filename]
            state, mission = studio_deployment()
            state.active_mission = mission
            settings = SettingsState(audio_enabled=False, reduced_motion=lead is None)
            monkeypatch.setattr("game.ui.screens.settings_screen.load_settings", lambda: settings)
            monkeypatch.setattr("game.combat.godot_bridge.select_battle_map_entry", lambda _: entry)
            path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / f"{i}.json")
            sid = play(path, lead)
        payload = prepare_resume_payload(state, mission, sid)
        path = tmp_path / "resume.json"
        atomic_json(path, payload)
        play(path, None, payload["resume_snapshot"])
    finally:
        runtime.close()
    assert runtime.process.returncode == 0
    assert "SCRIPT ERROR" not in trace() and "SHADER ERROR" not in trace(), trace()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("options", [[], ["--lower"]])
def test_tactical_zoom(tmp_path, options):
    from PIL import Image, ImageStat

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", "city_interior_server_room.png")
    result = subprocess.run(
        [engine, "--quit-after", "150", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--audio-driver", "Dummy", "--fixed-fps", "24", "--resolution", "1920x1080",
         "--script", "res://tests/studio_tactical_zoom.gd", "--", str(handoff),
         str(tmp_path / "zoom-"), *options], capture_output=True, text=True, timeout=120,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "TACTICAL_ZOOM 5" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    views = set()
    for name in ("rook", "longshot", "oracle", "null", "wraith-7"):
        with Image.open(tmp_path / f"zoom-{name}.png") as frame:
            assert frame.size == (1600, 1200)
            centre = frame.crop((500, 300, 1100, 900)).convert("L")
            assert ImageStat.Stat(centre).stddev[0] > 12
            views.add(centre.resize((12, 12)).tobytes())
    assert len(views) == 5


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_MATRIX_DIR"), reason="requires full arrival run")
def test_complete_arrival_matrix():
    from game.management.equipment import STARTER_LOADOUT_IDS

    directory = Path(os.environ["CYBERCITY_STUDIO_MATRIX_DIR"])
    entries = build_battle_map_catalog()
    with (directory / "results.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(entries) == len({row["map_key"] for row in rows})
    by_key = {row["map_key"]: row for row in rows}
    assert {row["lead"] for row in rows} == {"rook", "longshot", "oracle", "null", "wraith-7"}
    for entry in entries:
        row = by_key[entry.key]
        model = Path(resolve_3d_map(entry.path) or "").name
        assert model and row["model"] == model
        assert row["native"] == row["cast_playback_return"] == row["cast_pick_move_return"] == "PASS", row
        log = (directory / (entry.key + ".log")).read_text(encoding="utf-8")
        # Reject old runs that silently used a shared demonstration prop.
        fixture = json.loads((directory / (entry.key + ".json")).read_text(encoding="utf-8-sig"))
        assert len(fixture["squad"]) == 5
        for member in fixture["squad"]:
            expected = STARTER_LOADOUT_IDS[member["role"]]
            assert member["primary_visual"] == expected["primary_weapon"]
            assert member["sidearm_visual"] == expected["sidearm"]
            assert member["sidearm_action"] in member["available_actions"]
        # A recorded pass must also have the per-actor evidence for that map.
        assert assess(entry.key, model, log, 0) == (
            entry.key, model, "PASS", "PASS", "NOT VERIFIED", row["lead"], "PASS"
        ), entry.key


def closing_frame(tmp_path, filename, actor, *options):
    from PIL import Image

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", filename)
    result = subprocess.run(
        [engine, "--quit-after", "200", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--audio-driver", "Dummy", "--borderless", "--resolution", "1920x1080", "--script",
         "res://tests/studio_arrival_review.gd", "--", str(handoff), str(tmp_path / "shot-"), *options],
        capture_output=True, text=True, timeout=120,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and f"ARRIVAL_LEAD {actor}" in log and "ARRIVAL_RETURN" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(tmp_path / "shot-3.7.png") as frame:
        assert frame.size == (1920, 1080)
        return frame.convert("RGB")


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,actor,footprint", [
    ("city_interior_server_room.png", "oracle", (100, 755, 485, 844)),
    ("cybercity_inner_05_server_room.png", "null", (1700, 770, 1900, 1010)),
])
def test_server_duct_covers_cutaway_only(tmp_path, filename, actor, footprint):
    from PIL import Image, ImageChops, ImageStat

    closing_frame(tmp_path, filename, actor, "--check-apron", "--bare-duct", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot, Image.open(tmp_path / "shot-bare.png") as bare:
        delta = ImageChops.difference(shot.convert("RGB"), bare.convert("RGB")).convert("L")
        # Replace the blurred wall imprint without painting across the aisle.
        patch = delta.crop(footprint)
        assert sum(patch.histogram()[6:]) > .65 * patch.width * patch.height
        assert ImageStat.Stat(delta.crop((1140, 450, 1380, 660))).mean[0] < 1
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_clinic_bed_plates_and_cutaway_drain(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "city_interior_medical_clinic.png", "oracle",
                  "--check-apron", "--clinic", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Dark recessed plate under the near bed and grooves in the west duct.
        plate = shot.crop((40, 844, 172, 917)).convert("L")
        duct = shot.crop((1800, 893, 1910, 1020)).convert("L")
        assert ImageStat.Stat(plate).mean[0] < 65
        assert ImageStat.Stat(duct).stddev[0] > 6
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,actor", [
    ("city_district_tech_market.png", "oracle"),
    ("city_exterior_corporate_plaza.png", "wraith-7"),
])
def test_arrival_pavement_under_cutaway(tmp_path, filename, actor):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, filename, actor, "--check-apron", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # The old hidden building footprint was nearly constant grey.
        patch = shot.crop((1620, 630, 1850, 840)).convert("L")
        assert ImageStat.Stat(patch).stddev[0] > 6
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_warehouse_cases_and_return(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "cybercity_inner_13_warehouse_floor.png", "null",
                  "--cargo", "--check-apron", "--return-frame")
    with Image.open(tmp_path / "shot-2.1.png") as shot:
        # Warning tape, side straps and inset grip on the near blue case.
        case = shot.crop((225, 125, 744, 334)).convert("RGB")
        assert sum(r > 100 and r > g+35 and g > b+15 for r, g, b in case.getdata()) > 80
        assert ImageStat.Stat(case.convert("L")).stddev[0] > 15
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_cafe_terminal_backs_and_desk_return(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "cybercity_inner_11_cyber_cafe.png", "wraith-7",
                  "--cafe-stations", "--return-frame")
    with Image.open(tmp_path / "shot-2.1.png") as shot:
        # Rear face of the screen immediately to the right of Wraith.
        panel = shot.crop((1470, 210, 1690, 334)).convert("RGB")
        assert sum(b > 95 and g > r+38 and b > g for r, g, b in panel.getdata()) > 90
        assert ImageStat.Stat(panel.convert("L")).stddev[0] > 7
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_control_center_desk_contacts_and_return(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "cybercity_inner_01_control_center.png", "longshot",
                  "--check-bases", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # The blue-grey patch below the desk is now a recessed steel plate.
        plate = shot.crop((1550, 736, 1760, 798)).convert("L")
        assert ImageStat.Stat(plate).mean[0] < 60
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,actor,flags,box", [
    ("city_interior_command_deck.png", "wraith-7", [], (1590, 715, 1770, 820)),
    ("cybercity_inner_07_corporate_lobby.png", "longshot", ["--office"], (409, 560, 544, 642)),
])
def test_table_bases_and_thresholds(tmp_path, filename, actor, flags, box):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, filename, actor, "--check-bases", "--check-apron", *flags)
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        patch = shot.crop(box).convert("L")
        assert ImageStat.Stat(patch).stddev[0] > 4


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_west_market_robot_optics_and_ruins(tmp_path):
    from PIL import ImageStat

    frame = closing_frame(tmp_path, "wasteland_city_07_burned_market_block.png", "wraith-7",
                          "--west-market", "--return-frame")
    # The wider arrival shot puts both strips above the collar. Check
    # their length and white core separately so armour glints cannot pass.
    for left, right in ((875, 936), (943, 1005)):
        eye = frame.crop((left, 230, right, 280))
        magenta = [i % eye.width for i, (r, g, b) in enumerate(eye.getdata())
                   if r > 185 and b > 115 and g < 160]
        assert len(set(magenta)) >= 25 and len(magenta) >= 120
        assert sum(min(rgb) > 185 for rgb in eye.getdata()) >= 80
    cap = frame.crop((1430, 200, 1760, 409)).convert("L")
    assert 8 < ImageStat.Stat(cap).stddev[0] < 28
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_ruined_downtown_oracle_car_contact_and_return(tmp_path):
    from PIL import Image, ImageChops, ImageStat

    closing_frame(tmp_path, "wasteland_city_06_ruined_downtown.png", "oracle",
                  "--check-downtown", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as lit, Image.open(tmp_path / "shot-bare.png") as bare:
        delta = ImageChops.subtract(bare.convert("L"), lit.convert("L"))
        # Local shadow beneath the car must not darken the opposite facade.
        assert 6 < ImageStat.Stat(delta.crop((1310, 215, 1550, 295))).mean[0] < 24
        assert ImageStat.Stat(delta.crop((110, 440, 280, 560))).mean[0] < 1
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_scavenger_plaza_stall_contacts_and_return(tmp_path):
    from PIL import Image, ImageChops, ImageStat

    closing_frame(tmp_path, "wasteland_city_05_scavenger_plaza.png", "longshot",
                  "--check-stall", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as lit, Image.open(tmp_path / "shot-bare.png") as bare:
        # A shadow under the pavement still exists in the scene tree.
        # Measure the actual darkening at the trestle and the canopy post.
        delta = ImageChops.subtract(bare.convert("L"), lit.convert("L"))
        for box in [(1610, 455, 1820, 576), (1085, 212, 1202, 310)]:
            assert 12 < ImageStat.Stat(delta.crop(box)).mean[0] < 34
        tray = (1620, 40, 1860, 175)
        assert ImageStat.Stat(delta.crop(tray)).mean[0] < 1
        assert ImageStat.Stat(lit.crop(tray).convert("L")).stddev[0] > 18
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_flooded_civic_square_rook_current_and_dry_paving(tmp_path):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    closing_frame(tmp_path, "wasteland_city_09_flooded_civic_square.png", "rook",
                  "--check-flood", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot, Image.open(tmp_path / "shot-current.png") as later:
        # Half a second of current with a locked camera and actor.
        delta = ImageChops.difference(shot.convert("L"), later.convert("L"))
        pool = (1250, 220, 1550, 400)
        assert 2 < ImageStat.Stat(delta.crop(pool)).mean[0] < 9
        for box in [(890, 260, 1000, 510), (1550, 720, 1770, 860)]:
            assert ImageStat.Stat(delta.crop(box)).mean[0] < .15
        # Mixing height fields instead of normals caused thousands of bright specks.
        water = shot.crop(pool).convert("L")
        detail = ImageChops.difference(water, water.filter(ImageFilter.GaussianBlur(1)))
        assert sum(detail.histogram()[12:]) < 100
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_flooded_civic_square_oracle_and_water_return(tmp_path):
    from PIL import Image, ImageStat

    frame = closing_frame(tmp_path, "wasteland_city_04_flooded_civic_square.png", "oracle",
                          "--check-flood", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Inspect the water under the car and past the edge of its contact shadow.
        for box in [(1170, 550, 1420, 666), (1530, 550, 1640, 635)]:
            patch = ImageStat.Stat(shot.crop(box).convert("RGB"))
            r, g, b = patch.mean
            assert 25 < r < 67 and b > g > r + 12
            assert 5 < patch.stddev[2] < 23
    # Sample the eyes and cheek above the raised collar in the wider shot.
    r, g, b = ImageStat.Stat(frame.crop((900, 335, 1040, 445))).mean
    assert r > 110 and r > g + 30 and g > b + 15
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_overpass_longshot_diagonal_kerb(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "wasteland_city_08_collapsed_overpass.png", "longshot",
                  "--check-overpass", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # A diagonal projection flattened the concrete into a near-black strip.
        for box in [(170, 485, 300, 514), (560, 514, 755, 542)]:
            patch = shot.crop(box).convert("RGB")
            levels = ImageStat.Stat(patch.convert("L"))
            assert 20 < levels.mean[0] < 55 and levels.stddev[0] > 8
            assert sum(r > g+18 and g > b+12 for r, g, b in patch.getdata()) > 150
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_overpass_dust_and_rook_closeup(tmp_path):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    frame = closing_frame(tmp_path, "wasteland_city_03_collapsed_overpass.png", "rook",
                          "--check-overpass", "--return-frame")
    # Compare identical pixels with the temporary dust layer toggled.
    def detail(name):
        with Image.open(tmp_path / name) as image:
            patch = image.crop((430, 780, 650, 940)).convert("L")
        soft = patch.filter(ImageFilter.GaussianBlur(2))
        return ImageStat.Stat(ImageChops.difference(patch, soft)).mean[0]

    assert detail("shot-original.png") + 1.5 < detail("shot-0.54.png") < 6
    # Small pieces of aggregate should break up the soft patch near
    # the boots, without covering it with a uniform dotted pattern.
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        ground = shot.crop((430, 780, 650, 940)).convert("L")
        texture = ImageChops.difference(ground, ground.filter(ImageFilter.GaussianBlur(2)))
        assert 60 < sum(texture.histogram()[20:]) < 220
    # Hold the bridge of the nose and both eyes near the centre of the frame.
    r, g, b = ImageStat.Stat(frame.crop((880, 350, 1040, 480))).mean
    assert r > 115 and r > g + 35 and g > b + 15
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,lead", [
    ("wasteland_inner_04_bunker_command_post.png", "null"),
    ("wasteland_inner_05_looted_vault.png", "wraith-7"),
])
def test_service_deck_under_removed_partition(tmp_path, filename, lead):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    closing_frame(tmp_path, filename, lead, "--check-apron", "--bare-duct", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot, Image.open(tmp_path / "shot-bare.png") as bare:
        # The panel fills the soft strip without repainting the agent.
        def grain(frame):
            patch = frame.crop((270, 730, 445, 945)).convert("L")
            soft = patch.filter(ImageFilter.GaussianBlur(2))
            return ImageStat.Stat(ImageChops.difference(patch, soft)).mean[0]

        assert grain(bare) + .8 < grain(shot) < 4
        actor = (850, 220, 1060, 670)
        # Allow isolated edge pixels to round differently between draws.
        delta = ImageChops.difference(shot.crop(actor), bare.crop(actor)).convert("RGB")
        assert max(ImageStat.Stat(delta).mean) < .01
        if lead == "null":
            r, g, b = ImageStat.Stat(shot.crop((600, 938, 744, 1040))).mean[:3]
            assert r > max(g, b) + 22
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,actor,flag", [
    ("wasteland_city_02_burned_market_block.png", "longshot", "--burned"),
    ("wasteland_city_11_ruined_transit_plaza.png", "oracle", "--station-edge"),
])
def test_concrete_returns(tmp_path, filename, actor, flag):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, filename, actor, flag, "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        if flag == "--burned":
            assert ImageStat.Stat(shot.crop((86, 322, 710, 471)).convert("L")).stddev[0] > 6
        else:
            edge = shot.crop((1243, 407, 1693, 733)).convert("RGB")
            assert sum(r > 85 and g > 35 and r > g+35 and g > b+15
                       for r, g, b in edge.getdata()) > 200


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_substation_arrival_grating_and_cabinet_return(tmp_path):
    from PIL import Image, ImageStat

    frame = closing_frame(tmp_path, "city_industrial_power_substation.png", "null",
                          "--check-apron", "--check-switchgear")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Inside the former wall footprint, clear of the red ground lights.
        grate = shot.crop((1660, 770, 1730, 850)).convert("L")
        assert ImageStat.Stat(grate).stddev[0] > 6
    front = frame.crop((205, 274, 480, 442))
    assert sum(b > 100 and g > r+30 for r, g, b in front.getdata()) > 60


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_metro_arrival_platform_and_return(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "city_transit_metro_interchange.png", "rook", "--check-apron")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Painted edge and studded strip below the west track bed.
        coping = shot.crop((465, 45, 645, 221)).convert("RGB")
        assert sum(r > g+35 and g > b+22 for r, g, b in coping.getdata()) > 800
        studs = shot.crop((513, 157, 611, 195)).convert("L")
        assert ImageStat.Stat(studs).stddev[0] > 4


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_lobby_arm_keeps_fine_grain_in_light_and_shadow(tmp_path):
    from PIL import ImageChops, ImageFilter, ImageStat

    frame = closing_frame(tmp_path, "cybercity_inner_07_corporate_lobby.png", "longshot")
    # Sample the plum sleeve on both sides of the deltoid shadow.
    # The lower window includes the double stripe. The upper window
    # rejects the concentric ridges from a single planar projection.
    for box, low, high, contrast in [
        ((1001, 442, 1069, 488), 48, 71, 4.1),
        ((950, 490, 1018, 558), 26, 48, 6.5),
    ]:
        fabric = frame.crop(box)
        r, g, b = ImageStat.Stat(fabric).mean
        assert b > g + 9 and b > r - 4
        patch = fabric.convert("L")
        assert low < ImageStat.Stat(patch).mean[0] < high
        blurred = patch.filter(ImageFilter.GaussianBlur(2))
        detail = ImageChops.difference(patch, blurred)
        assert 1.2 < ImageStat.Stat(detail).mean[0] < contrast


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_bridge_arm_and_temple_fade(tmp_path):
    from PIL import ImageStat

    frame = closing_frame(tmp_path, "cybercity_street_15_bridge_access.png", "longshot")
    # The dark sleeve must stay distinct from the temple under the sun.
    temple = ImageStat.Stat(frame.crop((901, 278, 938, 304))).median
    arm = ImageStat.Stat(frame.crop((904, 470, 968, 531))).median
    assert 135 < temple[0] < 235 and temple[0] > temple[1] > temple[2]
    assert arm[2] > arm[1]+9 and arm[0] < temple[0]-55, (arm, temple)
    # Keep the lateral skin close to the portrait dye across the edge of
    # the projection. A warm orange patch appeared just before the ear.
    cheek = ImageStat.Stat(frame.crop((877, 300, 897, 320))).median
    assert max(abs(a - b) for a, b in zip(cheek, temple)) < 34, (cheek, temple)
    # Compare the bottom of the undercut with exposed skin above the ear.
    root, bare = [ImageStat.Stat(frame.crop((938, y, 954, y+5))).median for y in (275, 281)]
    assert max(abs(a - b) for a, b in zip(root, bare)) < 20, (root, bare)
    # Follow the same narrow column from the auburn crop to the temple.
    # An opaque hair cap leaves the middle sample as dark as the crown.
    hair, roots, skin = [
        ImageStat.Stat(frame.crop((921, y, 932, y+4))).mean[0]
        for y in (265, 274, 282)
    ]
    assert hair + 25 < roots < skin - 15, (hair, roots, skin)
    # The inner lapel should retain its pebbled grain away from the piping.
    lapel = ImageStat.Stat(frame.crop((996, 366, 1039, 389)))
    assert 4.5 < lapel.stddev[0] < 12, lapel.stddev
    # The turned edge sits above the harness. Check the mauve thread
    # separately so its highlight cannot masquerade as leather grain.
    seam = frame.crop((960, 354, 1030, 365))
    assert 20 < sum(r > 117 and r > g+18 for r, g, b in seam.getdata()) < 90


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_oracle_neck_grain_is_not_streaked(tmp_path):
    from PIL import Image, ImageChops, ImageStat

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    frame = tmp_path / "profile.png"
    result = subprocess.run(
        [engine, "--audio-driver", "Dummy", "--resolution", "960x540",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_oracle_neck.gd", "--", str(frame)],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(frame) as shot:
        grey = shot.convert("L")
        # Compare two-pixel differences below the ear, clear of the beard.
        horizontal, vertical = (
            ImageStat.Stat(ImageChops.difference(grey, ImageChops.offset(grey, dx, dy))
                           .crop((260, 225, 336, 313))).mean[0]
            for dx, dy in ((2, 0), (0, 2))
        )
        assert .7 < vertical < 2.8
        assert .7 < horizontal / vertical < 1.5


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("script, marker, size", [
    ("studio_oracle_lining", "ORACLE_COLLAR 168 leaks=0", "1920x1080"),
    ("studio_oracle_jaw", "ORACLE_JAW 168 lost=0", "960x540"),
])
def test_oracle_collar_visibility(script, marker, size):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--audio-driver", "Dummy", "--borderless", "--resolution", size,
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         f"res://tests/{script}.gd", "--", "--clay"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and marker in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_rook_lip_fold_screens_green_light(tmp_path):
    from PIL import Image

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--audio-driver", "Dummy", "--borderless", "--resolution", "1920x1080",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_question.gd", "--", str(tmp_path / "lip-")],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "QUESTION_POSES_OK 168 x 3" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    # Screen-right lip corner during the wider opening camera move.
    for frame, box in [(49, (1009, 454, 1044, 474)), (76, (1026, 500, 1061, 517))]:
        with Image.open(tmp_path / f"lip-{frame}.png") as shot:
            assert shot.size == (1920, 1080)
            red, green, _ = shot.crop(box).convert("RGB").split()
            assert max(red.tobytes()) > 75
            assert max(g-r for g, r in zip(green.tobytes(), red.tobytes())) < 10


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,lead", [
    ("city_interior_safehouse.png", "rook"),
    ("cybercity_inner_02_safehouse.png", "oracle"),
    ("cybercity_inner_07_corporate_lobby.png", "longshot"),
    ("city_interior_corporate_lobby.png", "longshot"),
])
def test_arrival_furniture_is_local_to_the_shot(tmp_path, filename, lead):
    options = ["--check-cushions"] if filename.endswith("safehouse.png") else []
    if filename == "cybercity_inner_02_safehouse.png":
        options.append("--armchair")
    if filename == "city_interior_corporate_lobby.png":
        options.extend(["--lobby-sofa", "--check-cushions", "--check-apron"])
    closing_frame(tmp_path, filename, lead, "--check-furniture", "--return-frame", *options)
    assert (tmp_path / "shot-tactical.png").is_file()
    if "--lobby-sofa" in options:
        from PIL import Image, ImageStat

        with Image.open(tmp_path / "shot-0.54.png") as shot:
            # Sample both runs of the threshold where the blurred blue
            # floor atlas was exposed by the camera cutaway.
            for box in ((72, 809, 192, 1030), (220, 613, 272, 631)):
                steel = ImageStat.Stat(shot.crop(box).convert("RGB"))
                assert 30 < steel.mean[2] < 80
                assert steel.stddev[2] > 2
            back = ImageStat.Stat(shot.crop((1310, 434, 1380, 486)).convert("RGB"))
            assert back.mean[2] > 2 * back.mean[0] and back.stddev[2] > 2


@pytest.mark.parametrize("number,lead", [("06", "longshot"), ("01", "null")])
def test_abandoned_safehouse_upholstery(tmp_path, number, lead):
    closing_frame(tmp_path, f"wasteland_inner_{number}_abandoned_safehouse.png", lead,
                  "--salvage", "--check-cushions", "--check-bases", "--check-apron",
                  "--check-furniture", "--return-frame")
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_civic_center_bench_has_pressed_channels(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "city_district_civic_center.png", "wraith-7", "--check-bench", "--check-plants")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Inside the nearest seat, away from the border and fasteners.
        panel = shot.crop((675, 168, 723, 211))
        red, green, blue = ImageStat.Stat(panel).mean[:3]
        assert blue > green > red
        assert ImageStat.Stat(panel.convert("L")).stddev[0] > 4


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_garage_rail_along_null_approach(tmp_path):
    from PIL import Image

    closing_frame(tmp_path, "city_exterior_parking_garage.png", "null", "--check-garage")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Two amber markers flank the joint on the long west rail.
        for box in [(268, 482, 346, 562), (467, 399, 553, 488)]:
            marker = shot.crop(box).convert("RGB")
            assert sum(r > 80 and r > 1.8*g and b < 38 for r, g, b in marker.getdata()) > 900


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_neon_market_bench_return(tmp_path):
    frame = closing_frame(tmp_path, "city_exterior_neon_market_alley.png", "longshot", "--check-market-seat")
    # The left two bays were a single bright white area behind the shoulder.
    panel = frame.crop((110, 340, 400, 540))
    assert sum(b > r + 16 and b > 49 for r, g, b in panel.getdata()) > 12000
    assert sum(r > 104 and r > g + 46 and b > g + 20 for r, g, b in panel.getdata()) > 350


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_apartment_block_bays_and_board_return(tmp_path):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    closing_frame(tmp_path, "city_district_apartment_block.png", "wraith-7", "--check-residential")
    with Image.open(tmp_path / "shot-0.54.png") as lit, Image.open(tmp_path / "shot-bare.png") as bare:
        # The northwest footprint has a diagonal corner. Shadows should
        # follow that corner without crossing the open strip of pavement.
        delta = ImageChops.subtract(bare.convert("L"), lit.convert("L"))
        assert ImageStat.Stat(delta.crop((270, 472, 552, 599))).mean[0] > 4
        assert ImageStat.Stat(delta.crop((320, 760, 540, 860))).mean[0] < .1
        # Compare the same stretch of pavement, with contacts in both
        # frames. Retain the painted colours while recovering small detail.
        with Image.open(tmp_path / "shot-original.png") as original:
            area = (160, 645, 750, 1010)
            panels = lit.convert("RGB").crop(area)
            source = original.convert("RGB").crop(area)
            for a, b in zip(ImageStat.Stat(panels).mean, ImageStat.Stat(source).mean):
                assert abs(a - b) < 9

            def detail(image):
                diff = ImageChops.difference(image, image.filter(ImageFilter.GaussianBlur(2)))
                return ImageStat.Stat(diff.convert("L")).mean[0]

            assert 2 * detail(source) < detail(panels) < 5
    with Image.open(tmp_path / "shot-2.1.png") as shot:
        # Sample between the corner and the pipe, above the panel joint.
        slab = shot.crop((20, 65, 160, 262)).convert("L")
        grain = ImageChops.difference(slab, slab.filter(ImageFilter.GaussianBlur(3)))
        assert 1.1 < ImageStat.Stat(grain).mean[0] < 3.2
        rail = shot.crop((52, 560, 270, 677)).convert("RGB")
        assert 1300 < sum(r > 125 and r > g + 40 and g > b + 20
                          for r, g, b in rail.getdata()) < 3000


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_holo_square_leaves_above_original_flat_bed(tmp_path):
    from PIL import Image

    closing_frame(tmp_path, "city_district_holo_square.png", "oracle", "--check-plants")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Count green tips against the blue paving above the old top edge.
        canopy = shot.crop((771, 100, 896, 157)).convert("RGB")
        assert sum(g > b + 22 and g > r and g > 65 for r, g, b in canopy.getdata()) > 260


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_data_vault_shadow_and_tactical_return(tmp_path):
    from PIL import Image, ImageChops, ImageStat

    closing_frame(tmp_path, "city_industrial_data_vault.png", "rook", "--clean-plate", "--return-frame",
                  "--check-industrial")
    with Image.open(tmp_path / "shot-0.54.png") as actor, Image.open(tmp_path / "shot-plate.png") as plate:
        # The grille behind Rook should have lit steel between the slots.
        grille = actor.crop((1260, 331, 1450, 409)).convert("L")
        assert ImageStat.Stat(grille).stddev[0] > 9
        # Sample the floor between the boots, outside the silhouette.
        area = (845, 980, 898, 1030)
        shadow = ImageStat.Stat(actor.crop(area).convert("L")).mean[0]
        bare = ImageStat.Stat(plate.crop(area).convert("L")).mean[0]
        assert 0 < .4 * bare < shadow < .93 * bare
        with Image.open(tmp_path / "shot-tactical.png") as restored:
            assert restored.size == (1920, 1080)
            delta = ImageChops.difference(actor.convert("RGB"), restored.convert("RGB"))
            assert sum(delta.convert("L").histogram()[20:]) > 500000


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("filename,actor,region,options", [
    ("cybercity_inner_03_research_lab.png", "wraith-7", (1130, 939, 1370, 1060), []),
    ("cybercity_inner_06_blacksite_lab.png", "rook", (1220, 545, 1410, 626),
     ["--west-pods", "--check-bases"]),
])
def test_lab_floor_cutaways_and_return(tmp_path, filename, actor, region, options):
    from PIL import Image, ImageChops

    closing_frame(tmp_path, filename, actor, "--check-apron", "--bare-duct", "--return-frame", *options)
    with Image.open(tmp_path / "shot-0.54.png") as shot, Image.open(tmp_path / "shot-bare.png") as bare:
        delta = ImageChops.difference(shot.convert("RGB"), bare.convert("RGB")).convert("L")
        patch = delta.crop(region)
        assert sum(patch.histogram()[6:]) > .64 * patch.width * patch.height
        assert delta.crop((870, 300, 970, 440)).getextrema()[1] < 5
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_blacksite_chambers_and_return(tmp_path):
    from PIL import Image

    closing_frame(tmp_path, "city_interior_blacksite_lab.png", "rook", "--check-chambers")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # The near window was a single flat blue panel. Require the pale
        # scale marks against a still visible teal interior.
        pixels = shot.crop((0, 205, 220, 515)).convert("RGB")
        assert sum(g > 125 and b > 140 and g > r+35 for r, g, b in pixels.getdata()) > 120
        assert sum(30 < g < 110 and b > g and g > r+20 for r, g, b in pixels.getdata()) > 18000


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_west_lab_benches(tmp_path):
    from PIL import Image

    closing_frame(tmp_path, "city_interior_research_lab.png", "wraith-7", "--check-lab", "--return-frame")
    assert (tmp_path / "shot-tactical.png").is_file()
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        # Cyan inset on the near cabinet must remain visible against the steel.
        pixels = shot.crop((156, 650, 290, 740)).convert("RGB")
        assert sum(g > 45 and b > 48 and g > r+30 for r, g, b in pixels.getdata()) > 80


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_dockside_finish_and_return(tmp_path):
    from PIL import Image, ImageStat

    closing_frame(tmp_path, "city_industrial_dockside_terminal.png", "oracle", "--check-industrial", "--dock")
    with Image.open(tmp_path / "shot-0.54.png") as shot:
        tread = shot.crop((1326, 355, 1370, 410)).convert("L")
        assert ImageStat.Stat(tread).stddev[0] > 3


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_apartment_block_reveals_wraith_chest_inside_map(tmp_path):
    frame = closing_frame(tmp_path, "city_district_apartment_block.png", "wraith-7")
    # The amber core was hidden behind the near shoulder in profile.
    core = frame.crop((760, 650, 850, 752))
    assert sum(r > 230 and g > 125 and b < 100
               for r, g, b in core.getdata()) > 350
    # A wider arc exposed the unrendered exterior at lower right.
    floor = frame.crop((1820, 960, 1900, 1010))
    assert sum(max(pixel) < 15 for pixel in floor.getdata()) < 50
    # Keep detail in the blue paving behind the shoulder without letting
    # its baked highlights compete with the emissive core above.
    paving = frame.crop((1490, 600, 1750, 870))
    assert sum(max(pixel) > 190 for pixel in paving.getdata()) < 100
    low, high = paving.convert("L").getextrema()
    assert high - low > 45


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_holo_square_oracle_crown(tmp_path):
    frame = closing_frame(tmp_path, "city_district_holo_square.png", "oracle", "--check-west")
    # An intruding facade used to cover the pink pavement strip beside Oracle.
    street = frame.crop((1400, 170, 1900, 600)).convert("RGB")
    assert sum(r > 110 and b > 90 and r > g + 55 for r, g, b in street.getdata()) > 3500
    # The final push brings the gold shoulder into the lower left of the
    # portrait. A wide shot put it above and to the right of this patch.
    shoulder = frame.crop((740, 480, 840, 660))
    assert sum(r > 185 and 120 < g < r and b < 85
               for r, g, b in shoulder.getdata()) > 2500
    # Blue pavement showed through a split directly under the highest lock.
    crown = frame.crop((940, 210, 995, 240))
    red, _, blue = crown.split()
    assert sum(b > r + 22 for r, b in zip(red.tobytes(), blue.tobytes())) < 4


def studio_portrait(tmp_path, agent):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    target = tmp_path / f"{agent}.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "10",
         "--borderless", "--audio-driver", "Dummy", "--resolution", "1920x1080",
         f"res://scenes/{agent}_studio.tscn",
         "--", "--capture-1080p", f"--capture={target.as_posix()}"],
        capture_output=True, text=True, timeout=60,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and f"STUDIO_READY {agent.title()}Body" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    return target


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_oracle_waxed_facing_holds_cool_rim_and_snap_fold(tmp_path):
    from PIL import Image, ImageStat

    with Image.open(studio_portrait(tmp_path, "oracle")) as frame:
        # Scar-side camera at 5.5 s. Sample the raised roll, then the
        # amber fold towards the strap, clear of the dark binding.
        def sample(x, y):
            return ImageStat.Stat(frame.crop((x-6, y-5, x+6, y+5))).mean[:3]

        red, green, blue = sample(1116, 803)
        assert 10 < blue-red < 32 and 0 < green-blue < 15
        trough = sample(1138, 864)
        crest = sample(1138, 888)
        assert 8 < crest[0]-trough[0] < 30
        assert crest[0] > crest[2]+12


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("agent", ["null", "rook"])
def test_reviewed_studio_closeup(tmp_path, agent):
    from PIL import Image, ImageChops, ImageStat

    # Frame 131 of each 24 fps take uses pose((131+1)/24), like studio_portrait.
    # Average over small areas to tolerate codec noise and GPU edge differences.
    reference = Path(__file__).with_name("studio_references") / f"{agent}.png"
    with Image.open(reference) as expected, Image.open(studio_portrait(tmp_path, agent)) as shot:
        assert shot.size == (1920, 1080)
        crop = shot.crop((420, 0, 1500, 1080)).convert("RGB")
        actual = crop.resize(expected.size, Image.Resampling.BOX)
        diff = ImageChops.difference(actual, expected)
        for region in [(36, 8, 102, 52), (40, 52, 100, 96), (0, 96, 144, 144)]:
            error = ImageStat.Stat(diff.crop(region)).mean
            assert max(error) < 6, (agent, region, error)


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_portrait_light(tmp_path):
    from PIL import Image, ImageStat

    with Image.open(studio_portrait(tmp_path, "longshot")) as image:
        assert image.size == (1920, 1080)
        # Preserve the copper highlights at the end of the camera push.
        crown = image.crop((903, 108, 1060, 195))
        red, green, blue = ImageStat.Stat(crown).mean[:3]
        assert 72 < red < 118 and red > 2 * green > 2 * blue
        # Copper stubble should remain darker and warmer than the
        # lower lip during the final close-up, without tinting the lip.
        chin = ImageStat.Stat(image.crop((951, 689, 990, 709)))
        lip = ImageStat.Stat(image.crop((951, 642, 990, 654)))
        r, g, b = chin.mean[:3]
        assert 110 < r < 155 and r > 1.9*g and g > 1.3*b
        # Keep the copper grain without the black specks of the first pass.
        assert 9 < chin.stddev[0] < 19
        assert lip.mean[2] > lip.mean[1] and lip.mean[0] > r + 20
        # The pink strip belongs on the temple. Avoid a clipped band
        # there and prevent a second pink patch on the sternum.
        # No opaque triangular edge where the undercut meets the lit ear.
        rim = ImageStat.Stat(image.crop((794, 383, 800, 396))).mean
        assert rim[0] > 170 and rim[2] > 160 and rim[1] < 165, rim
        temple = image.crop((771, 372, 824, 519))
        assert ImageStat.Stat(temple).mean[2] > 110
        assert sum(temple.getchannel("R").histogram()[245:]) < 1150
        chest = image.crop((915, 780, 980, 898)).convert("RGB")
        # Ribbed crew neck below the exposed neck.
        assert 36 < ImageStat.Stat(chest).mean[0] < 77
        assert ImageStat.Stat(chest.crop((0, 80, 65, 118))).mean[2] > 28
        # Follow the curved seam on the opposite sleeve. At each
        # height the recessed channel lies between two brighter edges.
        shoulder = image.convert("L")
        for x, y in [(1555, 865), (1554, 894), (1549, 928), (1540, 960), (1522, 999)]:
            left, groove, right = [
                ImageStat.Stat(shoulder.crop((u-2, y-3, u+2, y+3))).mean[0]
                for u in (x-10, x, x+12)
            ]
            assert min(left, right) > groove+6, (x, y, left, groove, right)
        # Scan the right deltoid. The fine pinions should stay separate
        # through mip filtering instead of merging into a solid patch.
        arm = image.getchannel("R")
        edges = []
        for y in range(810, 961, 30):
            row = [arm.getpixel((x, y)) for x in range(405, 520)]
            edges.append(sum(a < 62 <= b for a, b in zip(row, row[1:])))
        assert sum(count >= 3 for count in edges) >= 5, edges


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("agent,columns,start,end,contrast,step", [
    ("null", (880, 898, 928, 950), 236, 285, 35, 28),
    # Include bare forehead below the descending temple on the right.
    ("oracle", (801, 826, 869, 893, 961, 982), 264, 356, 65, 55),
])
def test_hairline_gradient(tmp_path, agent, columns, start, end, contrast, step):
    from PIL import Image, ImageStat

    target = studio_portrait(tmp_path, agent)
    # Sample strips away from the loose curl at 5.5 seconds. The charcoal
    # hair has a larger contrast with the brow than the silver undercut.
    with Image.open(target) as frame:
        assert frame.size == (1920, 1080)
        if agent == "oracle":
            # Keep the cool reflected strip and the single loose curl.
            crown = ImageStat.Stat(frame.crop((793, 137, 1008, 224)))
            red, green, blue = crown.mean[:3]
            assert red < green < blue and 6 < blue-red < 24
            forehead = ImageStat.Stat(frame.crop((880, 339, 921, 379)))
            curl = ImageStat.Stat(frame.crop((925, 345, 955, 395)))
            assert forehead.mean[0] > curl.mean[0] + 8
        if agent == "null":
            # The outer silver locks used to leave a bright pinhole
            # where they met the darker roots at the top of the part.
            part = frame.crop((987, 142, 1010, 165)).convert("L")
            assert 45 < ImageStat.Stat(part).mean[0] < 105
            assert sum(part.histogram()[165:]) < 4
        for x in columns:
            red = [ImageStat.Stat(frame.crop((x, y, x+22, y+4))).mean[0]
                   for y in range(start, end, 4)]
            assert red[-1]-red[0] > contrast, (x, red)
            assert max(abs(a-b) for a,b in zip(red, red[1:])) < step, (x, red)


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("street,lead", [(10, "rook"), (11, "longshot")])
def test_civic_glazing_returns_to_board(tmp_path, street, lead):
    closing_frame(tmp_path, f"cybercity_street_{street}_civic_plaza.png", lead,
                  "--check-civic", "--return-frame")
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_street_08_feeder_deck(tmp_path):
    frame = closing_frame(tmp_path, "cybercity_street_08_elevated_freeway.png", "oracle",
                          "--check-feeder", "--return-frame")
    # Follow the amber lip alongside the formerly blurred outer lane.
    lane = frame.crop((45, 600, 540, 1040))
    assert sum(r > 140 and r > 1.65*g and g > 2*b for r, g, b in lane.getdata()) > 1800
    assert (tmp_path / "shot-tactical.png").is_file()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_freeway_silver_hair_exposure(tmp_path):
    from PIL import Image, ImageStat

    frame = closing_frame(tmp_path, "city_exterior_elevated_freeway.png", "null",
                          "--check-islands", "--return-frame")
    with Image.open(tmp_path / "shot-0.54.png") as opening:
        curb = opening.crop((1230, 0, 1920, 360)).convert("RGB")
        assert sum(r > 95 and r > 1.8*g and g > 1.5*b for r, g, b in curb.getdata()) > 18000
    crown = frame.crop((821, 233, 921, 293))
    red, green, blue = ImageStat.Stat(crown).mean
    assert 95 < green < 175 and blue > red
    assert sum(crown.convert("L").histogram()[240:]) < .03 * crown.width * crown.height


@pytest.mark.parametrize("change,code,native,played", [
    ("", 0, "PASS", "PASS"),
    ("CAST_PRESENT 5", 0, "PASS", "FAIL"),
    ("ARRIVAL_LEAD rook", 0, "PASS", "FAIL"),
    ("PLAYBACK_RETURN 101", 0, "PASS", "FAIL"),
    ("BOARD_REVEALED", 0, "PASS", "FAIL"),
    ("ARRIVAL_FLOOR_RAYS 404", 0, "PASS", "FAIL"),
    ("map: records", 0, "FAIL", "FAIL"),
    ("records.glb", 0, "FAIL", "FAIL"),
    ("", 1, "PASS", "FAIL"),
    ("SCRIPT ERROR", 0, "PASS", "FAIL"),
])
def test_arrival_evidence(change, code, native, played):
    log = ("Combat renderer: native 3D | map: records | GLB: E:/maps/records.glb\n"
           "ARRIVAL_STARTED records rook\nARRIVAL_LEAD rook\nCAST_PRESENT 5\n"
           "ARRIVAL_FINISHED 4.24166666\nARRIVAL_FLOOR_RAYS 404\nPLAYBACK_RETURN 101 2.25\nBOARD_REVEALED\n")
    if change:
        log = log + change if change == "SCRIPT ERROR" else log.replace(change, change + "0")
    result = assess("records", "records.glb", log, code)
    assert result[2:5] == (native, played, "NOT VERIFIED")
    assert result[6] == "FAIL"
    if played == "PASS":
        assert result[5] == "rook"


@pytest.mark.parametrize("old,new", [
    ("", ""),
    ("MOVE_RETURN p3", ""),
    ("BOARD_REVEALED", ""),
    ("BOARD_REVEALED", "BOARD_REVEALED\nBOARD_REVEALED"),
    ("BOARD_REVEALED\nMAP true 5", "MAP true 5\nBOARD_REVEALED"),
    ("PLAYBACK_RETURN 101 2.25", "PLAYBACK_RETURN 101 nan"),
    ("PLAYBACK_RETURN 101 2.25", "PLAYBACK_RETURN 101 0"),
    ("PLANTED p0 0.00001", "PLANTED p0 0.003"),
    ("PLANTED p2 0.00001", "PLANTED p2 nan"),
    ("PLANTED p4 0.00001", ""),
    ("ROUTE_STOP p2 -1 30", "ROUTE_STOP p2 -1 60"),
    ("ROUTE_STOP p1 1 60", "ROUTE_STOP p3 1 60"),
    ("ROUTE_STOP p0 1 30 0 0.1 0 0 Idle", "ROUTE_STOP p0 1 30 Idle"),
    ("ROUTE_STOP p2 1 60 0 0.1 0", "ROUTE_STOP p2 1 60 0 0.1 0.02"),
    ("ROUTE_STOP p3 1 30 0 0.1", "ROUTE_STOP p3 1 30 0 inf"),
    ("IMPACT p2 false Idle 0.2 0", "IMPACT p2 false Idle 0.2 0.05"),
    ("IMPACT p1 true CoverStudy 0.15 0", "IMPACT p1 true CoverStudy nan 0"),
    ("IMPACT p4 true CoverStudy", "IMPACT p4 true Idle"),
    ("IMPACT p2 false Idle", ""),
    ("COVER_RETURN p4", ""),
    ("COAT_RETURN p1", ""),
    ("COAT_RETURN p3", "COAT_RETURN p3\nCOAT_RETURN p4"),
    ("MOVE_RETURN p4", "MOVE_RETURN p4\nMOVE_RETURN p4"),
    ("CAST p0 rook pick=true", "CAST p0 rook pick=false"),
    ("CAST p1 longshot", "CAST p1 oracle"),
    ("MAP true 5", "MAP true 4\nMAP true 5"),
    ("CAST_PRESENT 5", "CAST_PRESENT 5\nCAST_PRESENT 4"),
    ("CAST p1 longshot", "CAST p5 null pick=true\nCAST p1 longshot"),
    ("NATIVE_CAST_PASS", ""),
    ("MAP true 5", ""),
    ("ARRIVAL_STARTED records rook", "ARRIVAL_STARTED records null"),
    ("ARRIVAL_STARTED records rook", "ARRIVAL_STARTED freeway rook"),
    ("ARRIVAL_STARTED records rook", ""),
    ("ARRIVAL_FINISHED 4.24166666", ""),
    ("ARRIVAL_FINISHED 4.24166666", "ARRIVAL_FINISHED 4.2\nARRIVAL_FINISHED 4.2"),
    ("ARRIVAL_FINISHED 4.24166666", "ARRIVAL_FINISHED 3.9"),
    ("ARRIVAL_FINISHED 4.24166666", "ARRIVAL_FINISHED 4.5"),
    ("ARRIVAL_FINISHED 4.24166666", "ARRIVAL_FINISHED malformed"),
    ("ARRIVAL_STARTED records rook\nARRIVAL_LEAD rook", "ARRIVAL_LEAD rook\nARRIVAL_STARTED records rook"),
    ("ARRIVAL_FLOOR_RAYS 404", ""),
    ("NATIVE_CAST_PASS", "NATIVE_CAST_PASS\nSCRIPT ERROR"),
])
def test_post_arrival_evidence(old, new):
    log = ("Combat renderer: native 3D | map: records | GLB: E:/maps/records.glb\n"
           "ARRIVAL_STARTED records rook\nARRIVAL_LEAD rook\nCAST_PRESENT 5\n"
           "ARRIVAL_FINISHED 4.24166666\nARRIVAL_FLOOR_RAYS 404\nPLAYBACK_RETURN 101 2.25\nBOARD_REVEALED\nMAP true 5\n")
    for i, name in enumerate(("rook", "longshot", "oracle", "null", "wraith-7")):
        log += f"CAST p{i} {name} pick=true tex=3\nPLANTED p{i} 0.00001\nMOVE_RETURN p{i}\n"
        for turn in (1, -1):
            for fps in (0, 30, 60):
                log += f"ROUTE_STOP p{i} {turn} {fps} 0 0.1 0 0 Idle\n"
        log += f"IMPACT p{i} true CoverStudy 0.15 0\nCOVER_RETURN p{i}\nIMPACT p{i} false Idle 0.2 0\n"
        if name != "wraith-7":
            log += f"COAT_RETURN p{i}\n"
    log += "NATIVE_CAST_PASS\n"
    result = assess("records", "records.glb", log.replace(old, new), 0)
    assert result[6] == ("FAIL" if old else "PASS")


@pytest.mark.parametrize("filename,render", [
    ("cybercity_inner_08_police_records.png", False),
    ("wasteland_city_01_ruined_downtown.png", False),
    pytest.param("cybercity_inner_08_police_records.png", True,
                 marks=pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1",
                                          reason="requires GPU display")),
])
def test_native_studio_cast(tmp_path, filename, render):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", filename)
    capture = tmp_path / "squad.png"
    display = ["--audio-driver", "Dummy", "--borderless", "--resolution", "1920x1080"] if render else ["--headless"]
    result = subprocess.run(
        [engine, *display, "--quit-after", "200", "--path",
         str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_native_cast.gd", "--", str(handoff), *([str(capture)] if render else [])],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "NATIVE_CAST_PASS" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    assert "MAP true 5" in log and log.count("MOVE_RETURN p") == 5, log
    assert log.count("COVER_RETURN p") == 5, log
    assert log.count("COAT_RETURN p") == 4, log
    assert log.count("PLANTED p") == 5, log
    assert log.count("ROUTE_STOP p") == 30, log
    if render:
        from PIL import Image, ImageStat
        # Fixed squad framing at Police Records. Retain the folds on Rook's
        # lit sleeve without lifting the adjacent strip of baked wall.
        with Image.open(capture) as shot:
            assert shot.size == (1920, 1080)
            luminance = shot.convert("L")
            sleeve = ImageStat.Stat(luminance.crop((1214, 259, 1234, 301)))
            wall = ImageStat.Stat(luminance.crop((1140, 199, 1160, 210)))
            assert 46 < sleeve.mean[0] < 80 and sleeve.stddev[0] > 12
            assert 97 < wall.mean[0] < 122
            # At board scale the copper crowns are only a few pixels wide.
            # Check the interiors so the blue wall cannot trigger the test.
            for box in ((1110, 281, 1124, 292), (1195, 220, 1211, 232)):
                crown = shot.crop(box).convert("RGB")
                red, green, blue = crown.split()
                assert ImageStat.Stat(red).mean[0] > 45
                assert all(max(g, b) <= r + 15 for r, g, b in zip(
                    red.tobytes(), green.tobytes(), blue.tobytes()))
    for i, name in enumerate(("rook", "longshot", "oracle", "null", "wraith-7")):
        assert f"CAST p{i} {name} " in log, log
        assert f"IMPACT p{i} true CoverStudy " in log, log
        assert f"IMPACT p{i} false Idle " in log, log


@pytest.mark.parametrize("filename,option,solo", [
    ("city_district_apartment_block.png", "--check-border --check-footfall", None),
    ("cybercity_inner_04_medical_clinic.png", "--check-border --check-footfall", None),
    ("cybercity_inner_10_penthouse_atrium.png", "--check-border --check-footfall", None),
    ("cybercity_street_10_civic_plaza.png", "--check-border --check-footfall", None),
    ("city_interior_command_deck.png", "--check-footfall", None),
    ("city_industrial_data_vault.png", "--check-footfall", None),
    ("city_exterior_neon_market_alley.png", "--check-footfall", None),
    ("city_exterior_billboard_avenue.png", "--check-border --check-footfall --check-shell", None),
    ("cybercity_street_15_bridge_access.png", "--check-border --check-shell", None),
    ("city_interior_medical_clinic.png", "--check-footfall", None),
    ("city_district_holo_square.png", "--check-border", None),
    ("city_district_tech_market.png", "--check-border", None),
    ("wasteland_inner_11_emergency_medbay.png", "--check-border --check-footfall", None),
    ("wasteland_city_03_collapsed_overpass.png", "--check-border --check-footfall", None),
    ("wasteland_city_04_flooded_civic_square.png", "--check-border --check-footfall --check-shell", None),
    ("wasteland_city_05_scavenger_plaza.png", "--check-border --check-footfall", None),
    ("wasteland_city_01_ruined_downtown.png", "--check-border --check-footfall", None),
    ("wasteland_city_06_ruined_downtown.png", "--check-border --check-footfall", None),
    ("wasteland_city_07_burned_market_block.png", "--check-border --check-footfall --check-shell", None),
    ("wasteland_city_08_collapsed_overpass.png", "--check-border --check-footfall", None),
    ("wasteland_city_09_flooded_civic_square.png", "--check-border --check-footfall", None),
    ("city_district_riot_square.png", "--check-facade", None),
    ("city_exterior_neon_market_alley.png", "", None),
    ("cybercity_inner_08_police_records.png", "", None),
    ("wasteland_city_01_ruined_downtown.png", "--skip", None),
    ("cybercity_inner_08_police_records.png", "--expect-bypass", None),
    *(("city_exterior_neon_market_alley.png", "", name)
      for name in ("Longshot", "Rook", "Null", "Oracle", "Wraith-7")),
    ("wasteland_city_01_ruined_downtown.png", "--skip", "Null"),
    ("city_exterior_neon_market_alley.png", "--skip-glance", "Rook"),
    ("city_exterior_neon_market_alley.png", "--skip-glance", "Null"),
    ("city_exterior_neon_market_alley.png", "--skip-glance", "Longshot"),
    ("city_exterior_neon_market_alley.png", "--skip-glance", "Oracle"),
    ("city_exterior_elevated_freeway.png", "--check-divider", None),
    ("city_exterior_billboard_avenue.png", "--check-divider", None),
])
def test_arrival_returns_to_same_mission(tmp_path, filename, option, solo):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", filename)
    if solo:
        payload = json.loads(handoff.read_text(encoding="utf-8"))
        payload["squad"] = [c for c in payload["squad"] if c["name"] == solo]
        handoff.write_text(json.dumps(payload), encoding="utf-8")
    if option == "--expect-bypass":
        payload = json.loads(handoff.read_text(encoding="utf-8"))
        payload["accessibility"]["reduced_motion"] = True
        handoff.write_text(json.dumps(payload), encoding="utf-8")
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "200", "--fixed-fps", "24",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_arrival_playback.gd", "--", str(handoff),
         "--review-arrival", *option.split(),
         *(["--check-cast", "--verify-tactical"] if not solo and not option else [])],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    expected = "ARRIVAL_BYPASS" if option == "--expect-bypass" else "PLAYBACK_RETURN"
    assert result.returncode == 0 and expected in log, log
    assert log.count("BOARD_REVEALED") == int(option not in ("--expect-bypass", "--skip", "--skip-glance")), log
    if "--check-shell" in option:
        assert "SHELL_AREA 101 " in log and "ARRIVAL_FLOOR_RAYS 404" in log, log
    assert log.count("ARRIVAL_SHELL ") == int(option != "--expect-bypass"), log
    if solo:
        assert f"ARRIVAL_LEAD {solo.lower()}" in log and "inconsistent" not in log, log
        if solo in ("Null", "Longshot", "Rook", "Oracle") and option != "--skip":
            assert f"ARRIVAL_FOCUS {solo.lower()}" in log, log
    elif option == "--check-footfall":
        lead = {"city_interior_command_deck.png": "wraith-7",
                "city_industrial_data_vault.png": "rook",
                "city_exterior_neon_market_alley.png": "longshot",
                "city_interior_medical_clinic.png": "oracle"}[filename]
        assert f"ARRIVAL_LEAD {lead}" in log and log.count("FULL_FIGURE ") >= 9, log
    elif option == "--check-divider":
        dividers = 2 if "freeway" in filename else 0
        assert f"FREEWAY_DIVIDERS {dividers}" in log and "ARRIVAL_FOCUS null" in log, log
    elif "--check-border" in option:
        lead = {"city_district_apartment_block.png": "wraith-7",
                "cybercity_street_15_bridge_access.png": "longshot",
                "wasteland_city_03_collapsed_overpass.png": "rook",
                "wasteland_city_01_ruined_downtown.png": "rook",
                "city_exterior_billboard_avenue.png": "null",
                "wasteland_city_07_burned_market_block.png": "wraith-7",
                "wasteland_city_08_collapsed_overpass.png": "longshot",
                "wasteland_city_09_flooded_civic_square.png": "rook",
                "wasteland_city_05_scavenger_plaza.png": "longshot",
                "cybercity_inner_04_medical_clinic.png": "rook",
                "cybercity_inner_10_penthouse_atrium.png": "wraith-7",
                "cybercity_street_10_civic_plaza.png": "rook",
                "wasteland_inner_11_emergency_medbay.png": "longshot"}.get(filename, "oracle")
        assert f"ARRIVAL_LEAD {lead}" in log, log
        if "--check-footfall" in option:
            assert log.count("FULL_FIGURE ") >= 9, log
    elif option == "--check-facade":
        assert "ARRIVAL_LEAD longshot" in log, log
    elif not option:
        assert "NATIVE_CAST_PASS" in log and log.count("MOVE_RETURN p") == 5, log
        expected_lead = "longshot" if "neon_market" in filename else "null"
        assert f"ARRIVAL_LEAD {expected_lead}" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
