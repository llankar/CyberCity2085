"""Check the cinematic cast against the same selection logic used by Arcade."""
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable
from game.ui.portraits import portrait_path_for_character


@pytest.mark.parametrize("name,role,sex,reference", [
    ("Rook", "samurai", "", "agent_male_14"),
    ("Longshot", "sniper", "", "agent_male_49"),
    ("Oracle", "psi", "", "agent_male_16"),
    ("Null", "psi", "female", "agent_female_06"),
    ("Wraith-7", "robot", "", "robot_66"),
])
def test_cinematic_identity(name, role, sex, reference):
    character = SimpleNamespace(name=name, role=role, sex=sex)
    portrait = Path(portrait_path_for_character(character))
    assert portrait.stem == reference
    assert portrait.is_file()


@pytest.mark.parametrize("mode,marker", [
    ([], "WRAITH_READY 2 true"),
    (["--clay"], "WRAITH_READY 0 false"),
])
def test_wraith_shot(mode, marker):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--fixed-fps", "24", "--quit-after", "168", "res://scenes/wraith_studio.tscn",
         "--", *mode],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and marker in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log


def test_intro_inventory_keeps_shared_and_unresolved_maps():
    from tools.cinematic_map_inventory import inventory

    entries = [SimpleNamespace(key=name, environment="city", path=name, filename=name+".png")
               for name in ("alpha", "beta", "gamma")]
    rows = list(inventory(entries, lambda key: "shared.glb" if key != "gamma" else None))
    assert [row[0] for row in rows] == ["alpha", "beta", "gamma"]
    assert [row[-1] for row in rows] == ["shared.glb", "shared.glb", ""]


@pytest.mark.parametrize("mode", [[], ["--clay"]])
def test_rook_shot(mode):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--fixed-fps", "24", "--quit-after", "168", "res://scenes/rook_studio.tscn",
         "--", *mode],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "STUDIO_READY RookBody 15" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
