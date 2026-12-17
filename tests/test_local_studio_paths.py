"""Check developer defaults without requiring the local Windows installation."""
from pathlib import Path

from game.combat.godot_bridge import _DEFAULT_DEV_3D_CATALOGUE

ROOT = Path(__file__).resolve().parents[1]


def test_local_studio_defaults_share_one_root():
    assert _DEFAULT_DEV_3D_CATALOGUE == "E:/CyberCity2085/3D/current-catalogue"
    paths = {
        "experiments/2d_to_3d/portable_catalogue.py": "3D",
        "tools/studio_roster_audit.py": "3D",
        "tools/build_windows.ps1": "Builds",
        "tools/run_windows_gpu_benchmark.ps1": "Outils/Godot_v4.6.3",
        "godot/combat_missions_ui/launch_windows.bat": "Outils/Godot_v4.6.3",
    }
    for script, folder in paths.items():
        text = (ROOT / script).read_text(encoding="utf-8-sig").replace("\\", "/")
        assert "E:/CyberCity2085/" + folder in text, script
        assert "E:/CyberCity2085-" not in text, script