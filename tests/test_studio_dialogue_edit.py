"""Timing checks for the five-agent radio exchange."""
import json
import os
from pathlib import Path
import subprocess
from unittest.mock import patch

import pytest

from tools.cut_studio_dialogue import TAKES, verify, windows


def test_radio_edit_keeps_whole_lines_and_reactions():
    # Caption intervals in seconds from the five studio scenes.
    lines = {"Longshot": (2.2, 4.9), "Oracle": (2.03, 4.96), "Null": (1.77, 5.13),
             "Wraith-7": (1.92, 4.5), "Rook": (1.82, 5.24)}
    assert list(lines) == [name for name, _, _ in TAKES]
    selected = [n for a, b in windows() for n in range(a, b)]
    assert len(selected) == 24 * 24 and selected == sorted(set(selected))
    assert selected[0] == 0 and selected[-1] == 839
    for i, (start, end) in enumerate(lines.values()):
        active = [f for f in range(168) if start < (f + 1) / 24 < end]
        assert set(range(i*168 + min(active)-6, i*168 + max(active)+7)) <= set(selected)


@pytest.mark.parametrize("change", [{"nb_read_frames": "839"}, {"r_frame_rate": "25/1"}, {"width": 1280}])
def test_radio_edit_rejects_mistimed_or_scaled_master(change):
    stream = dict(codec_type="video", width=1920, height=1080, r_frame_rate="24/1", nb_read_frames="840")
    with patch("subprocess.check_output", return_value=json.dumps({"streams": [stream | change]})):
        with pytest.raises(ValueError):
            verify("study.mp4", 840)


REVIEWED = {
    "Longshot": ("longshot300", "agent_male_49"),
    "Oracle": ("oracle300", "agent_male_16"),
    "Null": ("null300", "agent_female_06"),
    "Wraith-7": ("wraith284", "robot_66"),
    "Rook": ("rook300", "agent_male_14"),
}


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_REEL_DIR"), reason="requires exported studio reels")
def test_review_sheet(tmp_path):
    import numpy as np
    from PIL import Image
    from tools.cut_studio_dialogue import review_sheet

    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    output = tmp_path / "cast.png"
    with pytest.raises(ValueError):
        review_sheet(root / "canal300.mp4", output)
    review_sheet(root / "cast300.mp4", output)
    with Image.open(output) as sheet:
        assert sheet.size == (1480, 1480)
        grid = np.asarray(sheet.convert("RGB"), dtype=float)
        for i, (_, portrait) in enumerate(REVIEWED.values()):
            row = grid[i*296:(i+1)*296]
            with Image.open(Path("assets/ui/portraits") / (portrait + ".png")) as source:
                assert np.abs(row[:, :296] - source.convert("RGB").resize((296, 296))).mean() < 7
            for j in range(1, 5):
                assert row[:, j*296:(j+1)*296].std() > 10


def _frames(path, count, filters, width, height):
    import numpy as np

    verify(path, count)
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path), "-vf", filters,
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
    ])
    return np.frombuffer(raw, dtype=np.uint8).reshape(count, height, width, 3)


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_REEL_DIR"), reason="requires exported studio reels")
def test_oracle_mouth_corner_stays_in_shadow_during_pause():
    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    path = root / (REVIEWED["Oracle"][0] + ".mp4")
    # The blue edge light used to trace the recessed lip even at rest.
    corner = _frames(path, 168, "crop=58:28:870:542", 58, 28)[72:77].astype(int)
    blue = corner[..., 2]
    assert ((blue > 80) & (blue > corner[..., 0] + 10)).sum() < 5


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_REEL_DIR"), reason="requires exported studio reels")
def test_oracle_blink_shades_lid_without_losing_catchlight():
    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    path = root / (REVIEWED["Oracle"][0] + ".mp4")
    eye = _frames(path, 168, "crop=80:30:840:410", 80, 30)
    # Cool rim light formed a white line below the near eye during closure.
    assert (eye[30:34, :, :, 2] > 100).sum() < 5
    for frame in (28, 35):
        assert eye[frame, :, :, 2].max() > 200


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_REEL_DIR"), reason="requires exported studio reels")
def test_radio_edit_matches_reviewed_takes():
    import numpy as np

    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    reel = _frames(root / "canal300.mp4", 576, "scale=240:136", 240, 136)
    offset = 0
    for actor, start, end in TAKES:
        path = root / (REVIEWED[actor][0] + ".mp4")
        take = _frames(path, 168, "scale=240:136", 240, 136)[start:end]
        section = reel[offset:offset+len(take)]
        error = np.abs(section.astype(np.int16)-take).mean(axis=(1, 2, 3))
        assert error.max() < 2, (actor, offset + error.argmax(), error.max())
        offset += len(take)
    assert offset == len(reel)


@pytest.mark.skipif(not os.getenv("CYBERCITY_STUDIO_REEL_DIR"), reason="requires exported studio reels")
def test_arcade_review_matches_both_godot_passes():
    import numpy as np
    from PIL import Image

    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    portraits = Path(__file__).resolve().parents[1] / "assets/ui/portraits"
    # The panels are 592 pixels square with a 24 pixel gutter.
    reel = _frames(root / "cast300.mp4", 840, "crop=1824:592:48:260,scale=228:74", 228, 74)
    for i, (actor, _, _) in enumerate(TAKES):
        name, portrait = REVIEWED[actor]
        segment = reel[i*168:(i+1)*168].astype(np.int16)
        with Image.open(portraits / (portrait+".png")) as image:
            reference = np.asarray(image.convert("RGB").resize((74, 74)))
        assert np.abs(segment[:, :, :74]-reference).mean(axis=(1, 2, 3)).max() < 6, actor
        for suffix, left in [(".mp4", 77), ("clay.mp4", 154)]:
            take = _frames(root / (name+suffix), 168, "crop=1080:1080:420:0,scale=74:74", 74, 74)
            error = np.abs(segment[:, :, left:left+74]-take).mean(axis=(1, 2, 3))
            assert error.max() < 4, (actor, suffix, error.argmax(), error.max())

@pytest.mark.skipif(not all(os.getenv(key) for key in ("CYBERCITY_STUDIO_REEL_DIR", "CYBERCITY_STUDIO_PROOF_DIR")),
                    reason="requires fresh Godot samples and exported studio reels")
def test_batch_samples_match_individual_takes():
    """Catch stale takes, cross-scene state and off-by-one frame selections."""
    import numpy as np
    from PIL import Image

    root = Path(os.environ["CYBERCITY_STUDIO_REEL_DIR"])
    proof = Path(os.environ["CYBERCITY_STUDIO_PROOF_DIR"])
    for actor, (name, _) in REVIEWED.items():
        slug = "wraith" if actor == "Wraith-7" else actor.lower()
        for suffix, folder in [("", slug), ("clay", slug + "_clay")]:
            video = root / (name + suffix + ".mp4")
            raw = subprocess.check_output([
                "ffmpeg", "-v", "error", "-i", str(video), "-vf",
                "select='eq(n,24)+eq(n,81)+eq(n,131)',scale=240:135", "-fps_mode", "passthrough",
                "-pix_fmt", "rgb24", "-f", "rawvideo", "-",
            ])
            samples = np.frombuffer(raw, dtype=np.uint8).reshape(3, 135, 240, 3)
            for index, frame in enumerate((24, 81, 131)):
                with Image.open(proof / folder / f"{frame:03}.jpg") as image:
                    assert image.size == (1920, 1080)
                    fresh = np.asarray(image.convert("RGB").resize((240, 135)), dtype=np.int16)
                error = np.abs(samples[index] - fresh).mean()
                assert error < 4, (folder, frame, error)
