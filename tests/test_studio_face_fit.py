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
         "--script", "res://tests/studio_face_fit.gd", "--", "female29", "female44", "male42", "male43", "male44", "male45", "male46", "male48", "male50"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    assert log.count("FACE_FIT ") == 9, log

def test_head_controls_cover_each_human_portrait():
    root = Path(GODOT_COMBAT_PROJECT_DIR)
    table = (root / "scripts/studio_head_shapes.gd").read_text(encoding="utf8")
    shapes = dict(re.findall(r'"(\w+)": (\[.*?\])', table))
    portraits = Path(__file__).parents[1] / "assets/ui/portraits"
    expected = {p.stem[6:].replace("_", "") for sex in ("male", "female")
                for p in portraits.glob(f"agent_{sex}_[0-9][0-9].png")}
    assert shapes.keys() == expected
    assert len(set(shapes.values())) == len(expected)
    for controls in shapes.values():
        values = json.loads(controls)
        assert len(values) == 6 and all(abs(v) <= 1 for v in values)


def test_roster_tracks_arcade_equipment_and_fallbacks(tmp_path):
    import csv
    from tools.studio_roster_audit import inventory

    with (Path(__file__).parents[1] / "docs/studio_roster.csv").open(encoding="utf8") as file:
        rows = list(csv.DictReader(file))
    actual = list(inventory(tmp_path))
    fields = ("portrait", "role", "example", "primary", "sidearm", "profile")
    assert [[r[k] for k in fields] for r in rows] == [[r[k] for k in fields] for r in actual]
    assert len({r["portrait"] for r in rows}) == 175
    assert all(r["model"] == "TODO" for r in rows if r["profile"] == "fallback")

    humans = [r for r in rows if r["portrait"].startswith("agent_")]
    assert len({r["portrait"] for r in humans}) == 100
    assert len({r["profile"] for r in humans}) == 100
    for row in humans:
        assert row["model"] == "DONE" and row["profile"] != "fallback", row
        model = Path(GODOT_COMBAT_PROJECT_DIR) / "cinematics" / (row["profile"] + "_studio.glb")
        assert model.is_file(), row
    for row in rows:
        if row["profile"].startswith(("male", "female")):
            assert row["profile"] == row["portrait"].removeprefix("agent_").replace("_", "")


@pytest.mark.parametrize("profile,lock", [
    ("male43", "Lock Sweep"), ("male44", "Lock Sweep"), ("male45", "Lock Sweep"),
    ("male46", "Lock Sweep"), ("male48", "Lock Sweep"), ("male50", "Lock Sweep"), ("female29", "Lock Veil")
])
def test_pilot_head_preserves_animation_and_embedded_portrait(profile, lock):
    from tools.studio_roster_audit import blender_master

    path = Path(GODOT_COMBAT_PROJECT_DIR) / "cinematics" / f"{profile}_studio.glb"
    with path.open("rb") as stream:
        assert stream.read(4) == b"glTF"
        stream.seek(12)
        length = int.from_bytes(stream.read(4), "little")
        assert stream.read(4) == b"JSON"
        data = json.loads(stream.read(length))

    assert len(data["skins"]) == 1 and len(data["skins"][0]["joints"]) == 17
    assert [image["name"] for image in data["images"]] == [profile+"_face"]
    assert "bufferView" in data["images"][0]
    meshes = {n["name"]: data["meshes"][n["mesh"]] for n in data["nodes"] if "mesh" in n}
    assert not any(name.startswith("FBHead") for name in meshes)
    body = meshes[profile.capitalize()+"Body"]
    assert {"Blink", "Speak", "Focus", "Round"} <= set(body["extras"]["targetNames"])
    locks = [mesh for name, mesh in meshes.items() if name.startswith(lock)]
    assert len(locks) >= 3
    for mesh in locks:
        assert "Sway" in mesh["extras"]["targetNames"]
        assert all("JOINTS_0" in p["attributes"] and p["targets"] for p in mesh["primitives"])
    assert blender_master(Path("lab"), profile).name == profile.capitalize()+".blend"
