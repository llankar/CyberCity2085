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
