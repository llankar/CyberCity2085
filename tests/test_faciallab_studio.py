"""Static portrait routing and live asset contract. Does not launch a battle."""
import json
from pathlib import Path
import struct

import pytest

from game.character import Character
from game.combat.godot_bridge import _agent_payload


@pytest.mark.parametrize("name,role", [("Echo", "sniper"), ("Samurai-92", "samurai"), ("Psi-62", "psi")])
def test_f07_portrait_aliases(name, role):
    payload = _agent_payload(Character(name, role=role, sex="female"))
    assert payload["portrait_path"] == "assets/ui/portraits/agent_female_07.png"
    assert payload["studio_profile"] == "female07"


def test_local_f07_studio_asset():
    project = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    with (project / "cinematics/female07_studio.glb").open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, version, kind) == (b"glTF", 2, b"JSON")
        doc = json.loads(stream.read(length))
        assert stream.seek(0, 2) == size
    nodes = {node["name"]: node for node in doc["nodes"]}
    if "FacialLabHead" not in nodes:
        pytest.skip("Local FacialLab export required, large GLBs excluded from source checkpoints")
    head = nodes["FacialLabHead"]
    assert head["skin"] == nodes["Female07Body"]["skin"] == nodes["Lock Atelier F07"]["skin"]
    mesh = doc["meshes"][head["mesh"]]
    assert {"Blink", "Round", "Speak", "Concern", "Spread"} <= set(mesh["extras"]["targetNames"])
    assert {"COLOR_0", "TEXCOORD_0", "TEXCOORD_1", "WEIGHTS_0"} <= mesh["primitives"][0]["attributes"].keys()
    assert not any(name.startswith(("Globe", "Incisors", "Pupil")) for name in nodes)
