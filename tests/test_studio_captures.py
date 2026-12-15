"""Receipt checks for arrival GPU captures. Art approval stays manual."""
import subprocess

import pytest

from tools import capture_studio_arrivals as review


@pytest.mark.parametrize("lead,returned,image,expected", [
    ("oracle", True, True, "CAPTURED"),
    ("oracle", False, True, "FAIL"),
    ("rook", True, True, "FAIL"),
    ("oracle", True, False, "FAIL"),
])
def test_capture_requires_current_strip_and_matching_actor(tmp_path, monkeypatch, lead, returned, image, expected):
    target = tmp_path / "market.png"
    target.write_bytes(b"old")

    def render(command, **kwargs):
        assert command[-1] == "--strip"
        assert "--headless" not in command
        if image:
            from pathlib import Path
            Path(command[-2]).write_bytes(b"new")
        log = "ARRIVAL_LEAD "+lead+"\n"
        if returned:
            log += "ARRIVAL_RETURN\n"
        return subprocess.CompletedProcess(command, 0, log, "")

    monkeypatch.setattr(review.subprocess, "run", render)
    result = review.capture("engine", tmp_path, tmp_path, {"map_key":"market","lead":"oracle"})
    assert result == ("market","oracle",expected,"NOT VERIFIED")
    assert target.read_bytes() == (b"new" if expected == "CAPTURED" else b"old")


def test_gallery_keeps_failed_attempts_out_of_image_links(tmp_path):
    (tmp_path / "captures.csv").write_text(
        "map_key,lead,capture,art\nmarket,rook,CAPTURED,NOT VERIFIED\n"
        "clinic,null,FAIL,NOT VERIFIED\n", encoding="utf-8")
    review.gallery(tmp_path)
    page = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert page.count("<article>") == 2
    assert "market.png" in page and "clinic.png" not in page



def test_recorded_camera_paths_stay_over_the_grid(tmp_path):
    engine = review.find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    # Include the inward approach from Tech Market, an outside row and
    # a lateral shot where the taller robot can see over the far edge.
    paths = [
        ("market", "oracle", "(-13.5, 0, -12.5) (-13.5, 0, -10.22)"),
        ("clinic", "rook", "(-15.5, 0, -13.5) (-17.78, 0, -13.5)"),
        ("control", "wraith-7", "(-16.5, 0, -0.5) (-16.5, 0, -2.78)"),
        ("atrium", "wraith-7", "(-10.5, 0, -2.5) (-12.78, 0, -2.5)"),
        ("medbay", "rook", "(-19.5, 0, -13.5) (-18.8, 0, -13.5)"),
    ]
    with (tmp_path / "captures.csv").open("w", encoding="utf-8") as file:
        file.write("map_key,lead,capture,art\n")
        for key, lead, route in paths:
            file.write(f"{key},{lead},CAPTURED,NOT VERIFIED\n")
            (tmp_path / (key+".log")).write_text("ENTRY_PATH "+route+"\n", encoding="utf-8")
    result = subprocess.run(
        [engine, "--headless", "--path", str(review.GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "--script", "res://tests/studio_camera_routes.gd", "--", str(tmp_path)],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "CHECKED 5 ERRORS 0" in log, log
    assert "ERROR:" not in log, log
