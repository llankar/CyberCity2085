"""Receipt checks for arrival GPU captures. Art approval stays manual."""
import os
from pathlib import Path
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
        ("reveal-market", "oracle", "(-13.5, 0, -12.5) (-13.5, 0, -10.22)"),
        ("reveal-south", "null", "(13.5, 0, 12.5) (13.5, 0, 10.22)"),
        ("reveal-west", "rook", "(-18.5, 0, 8.5) (-16.22, 0, 8.5)"),
        ("reveal-east", "longshot", "(18.5, 0, -8.5) (16.22, 0, -8.5)"),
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
    assert result.returncode == 0 and "CHECKED 8 ERRORS 0" in log, log
    assert "ERROR:" not in log, log

@pytest.mark.parametrize("lead,data,result,visible", [
    ("rook", b"frame", "CAPTURED", True),
    ("null", b"frame", "CAPTURED", False),
    ("rook", b"new", "CAPTURED", False),
    ("rook", b"frame", "FAIL", False),
])
def test_review_only_follows_exact_capture(tmp_path, lead, data, result, visible):
    import hashlib

    digest = hashlib.sha256(b"frame").hexdigest()
    notes = tmp_path / "notes.csv"
    notes.write_text("map_key,lead,strip_sha256,review,note\n"
                     f"market,rook,{digest},REWORK,<edge>\n", encoding="utf-8")
    (tmp_path / "captures.csv").write_text(
        f"map_key,lead,capture,art\nmarket,{lead},{result},NOT VERIFIED\n", encoding="utf-8")
    (tmp_path / "market.png").write_bytes(data)
    review.gallery(tmp_path, notes)
    page = (tmp_path / "index.html").read_text(encoding="utf-8")
    assert ("&lt;edge&gt;" in page) is visible
    assert "<edge>" not in page


@pytest.mark.parametrize("states", [("PASS",), ("REWORK", "MOTION_PENDING")])
def test_stills_cannot_approve_motion_or_replace_a_duplicate(tmp_path, states):
    notes = tmp_path / "reviews.csv"
    notes.write_text(
        "map_key,lead,strip_sha256,review,note\n"
        + "".join(f"market,rook,{'0' * 64},{state},edge\n" for state in states),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Invalid frame review for market"):
        review.frame_notes(notes)


def test_frame_reviews_belong_to_mapped_cast():
    import csv

    with review.REVIEWS.with_name("cinematic_arrival_checks.csv").open(encoding="utf-8-sig") as file:
        leads = {row["map_key"]: row["lead"] for row in csv.DictReader(file)}
    notes = review.frame_notes(review.REVIEWS)
    assert list(notes) == list(leads)
    for key, row in notes.items():
        assert leads[key] == row["lead"]
        assert len(bytes.fromhex(row["strip_sha256"])) == 32
        assert row["note"].strip()


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_cast_turntable_renders_four_distinct_full_cast_views(tmp_path):
    from PIL import Image, ImageChops

    engine = review.find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    result = subprocess.run(
        [engine, "--path", str(review.GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "100",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={tmp_path.as_posix()}/view", "--turntable"],
        capture_output=True, text=True, timeout=100,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "TURNTABLE 5 4" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log
    views = []
    for index in range(4):
        with Image.open(tmp_path / f"view{index:03d}.png") as image:
            assert image.size == (2560, 1080)
            frame = image.convert("RGB")
            assert frame.crop((0, 0, 2560, 24)).getcolors(1)
            # The lit floor has a small gradient even clear of boots.
            floor = frame.crop((0, 1056, 2560, 1080))
            assert all(high - low < 12 for low, high in floor.getextrema())
            for x in (280, 760, 1230, 1710, 2210):
                # Each position has garment detail between the collar and waist.
                assert frame.crop((x-80, 460, x+80, 580)).getcolors(32) is None
            views.append(frame.resize((256, 108)))
    assert all(ImageChops.difference(a, b).getbbox() for i, a in enumerate(views) for b in views[:i])
