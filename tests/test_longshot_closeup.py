import os
from pathlib import Path
import subprocess

import pytest

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable


def test_longshot_closeup_loads_native_scene():
    executable = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE",
        "E:/CyberCity2085-3d-runtime/current-catalogue",
    ))
    model = catalogue / "actors_3d/individual/agent_diverse_04_trench_sniper.glb"
    if not executable or not model.is_file():
        pytest.skip("Godot and the Longshot catalogue GLB are required")

    result = subprocess.run(
        [
            executable, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
            "--fixed-fps", "24", "--quit-after", "168", "res://scenes/longshot_closeup.tscn",
            "--", f"--catalogue={catalogue.resolve().as_posix()}",
        ],
        capture_output=True, text=True, timeout=30,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "LONGSHOT_CLOSEUP_READY" in output
    assert "SCRIPT ERROR" not in output

def test_longshot_neck_anchor():
    executable = find_godot_executable()
    if not executable:
        pytest.skip("Godot required")
    result = subprocess.run(
        [executable, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "5", "--script", "res://tests/longshot_head.gd"],
        capture_output=True, text=True, timeout=30,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output
    assert "LONGSHOT_NECK_ANCHORED" in output
    assert "SCRIPT ERROR" not in output


def test_costume_samples_bound_uvs():
    shader = GODOT_COMBAT_PROJECT_DIR / "shaders/longshot_coat.gdshader"
    source = shader.read_text(encoding="utf-8")
    assert "vec2 uv = UV2;" in source
    assert "reference_view" not in source
