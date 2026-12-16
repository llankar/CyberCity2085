"""Timing checks for the five-agent radio exchange."""
import json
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
