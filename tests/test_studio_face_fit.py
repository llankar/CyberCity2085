"""Regression coverage for the dialogue portraits introduced from Pulse onwards."""
import json
from pathlib import Path
import re
import subprocess

import pytest

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable


def test_fitted_cast_matches_released_portraits():
    root = Path(GODOT_COMBAT_PROJECT_DIR)
    table = (root / "scripts/studio_landmarks.gd").read_text(encoding="utf8")
    marks = dict(re.findall(r'"(\w+)": (\[.*?\])', table))
    releases = (Path(__file__).parents[1] / "docs/cinematic_cast.md").read_text(encoding="utf8")
    expected = {
        gender + index for version, gender, index in
        re.findall(r"^### v(\d+) - Arcade agent_(female|male)_(\d+)", releases, re.M)
        if 320 <= int(version)
    }
    assert len(expected) >= 85
    assert expected <= marks.keys()
    for profile, data in marks.items():
        assert (root / f"cinematics/{profile}_studio.glb").is_file()
        ex, ey, iris, lx, ly, mouth, nose, edge, chin = json.loads(data)
        assert 0 < ey < nose < ly < chin < 1.1, profile
        assert abs(ex - lx) < .035, profile
        assert 0 < mouth < iris < edge < min(ex, 1-ex), profile


def test_fitted_morph_offsets():
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required to inspect the imported face targets")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--script", "res://tests/studio_face_fit.gd", "--", "female29", "female44", "male42", "male43"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    assert log.count("FACE_FIT ") == 4, log
