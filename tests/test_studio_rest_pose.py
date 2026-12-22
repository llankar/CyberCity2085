"""Protect the three portrait-specific resting expressions."""
from pathlib import Path


def test_relaxed_studio_eyes():
    root = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    script = (root / "scripts/studio_rebuilt.gd").read_text(encoding="utf-8")
    shader = (root / "shaders/studio_rebuilt.gdshader").read_text(encoding="utf-8")
    assert 'var relaxed := identity in ["female26","female50","female22"]' in script
    assert 'if relaxed:\n        model.set_meta("rest_squint_gain",.08)' in script
    assert 'skin.set_shader_parameter("relaxed",relaxed)' in script
    assert "uniform bool relaxed = false;" in shader
    assert shader.index("1.-lid_closure") < shader.index("eye*=smoothstep") < shader.index("float glint=")
    assert ")*eye;" in shader.split("float glint=")[1].splitlines()[0]
