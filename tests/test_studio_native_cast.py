"""Run a real mission handoff without opening a campaign save."""
from pathlib import Path
import json
import subprocess
from unittest.mock import patch

import pytest

from game.battle_maps import build_battle_map_catalog
from game.character import Character
from game.combat.godot_bridge import (
    GODOT_COMBAT_PROJECT_DIR, find_godot_executable, resolve_3d_map,
    write_godot_combat_handoff,
)
from game.gamestate import GameState
from game.mission_templates import MissionTemplate


def studio_handoff(path: Path, filename: str) -> Path:
    entry = next(m for m in build_battle_map_catalog() if m.filename == filename)
    if not resolve_3d_map(entry.path):
        pytest.skip(f"3D catalogue unavailable for {filename}")
    squad = [Character(name, role=role) for name, role in (
        ("Rook", "samurai"), ("Longshot", "sniper"), ("Oracle", "psi"),
        ("Null", "psi"), ("Wraith-7", "robot"),
    )]
    state = GameState(characters=squad, selected_agent_names=[c.name for c in squad])
    mission = MissionTemplate(
        id="studio_native", title="Neon Breach", objective_text="Extract the witness.",
        target_faction="Corp 37", district="Chrome Warrens", district_pressure={},
        starting_enemy_count=2, risk_level=3, objective_type="extract",
    )
    with patch("game.combat.godot_bridge.select_battle_map_entry", return_value=entry):
        return write_godot_combat_handoff(state, mission, handoff_path=path)


@pytest.mark.parametrize("filename", [
    "cybercity_inner_08_police_records.png", "wasteland_city_01_ruined_downtown.png",
])
def test_native_studio_cast(tmp_path, filename):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", filename)
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "200", "--path",
         str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_native_cast.gd", "--", str(handoff)],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "NATIVE_CAST_PASS" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    assert "MAP true 5" in log and log.count("MOVE_RETURN p") == 5, log
    for i, name in enumerate(("rook", "longshot", "oracle", "null", "wraith-7")):
        assert f"CAST p{i} {name} " in log, log


@pytest.mark.parametrize("filename,option", [
    ("cybercity_inner_08_police_records.png", ""),
    ("wasteland_city_01_ruined_downtown.png", "--skip"),
    ("cybercity_inner_08_police_records.png", "--expect-bypass"),
])
def test_arrival_returns_to_same_mission(tmp_path, filename, option):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    handoff = studio_handoff(tmp_path / "mission.json", filename)
    if option == "--expect-bypass":
        payload = json.loads(handoff.read_text(encoding="utf-8"))
        payload["accessibility"]["reduced_motion"] = True
        handoff.write_text(json.dumps(payload), encoding="utf-8")
    result = subprocess.run(
        [engine, "--headless", "--quit-after", "200", "--fixed-fps", "24",
         "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--script",
         "res://tests/studio_arrival_playback.gd", "--", str(handoff),
         "--review-arrival", *([option] if option else [])],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    expected = "ARRIVAL_BYPASS" if option == "--expect-bypass" else "PLAYBACK_RETURN"
    assert result.returncode == 0 and expected in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
