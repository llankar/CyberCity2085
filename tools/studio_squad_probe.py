"""Create paired real mission handoffs for the native squad frame-time probe."""
import argparse
import json
from pathlib import Path
from unittest.mock import patch

from game.battle_maps import build_battle_map_catalog
from game.character import Character
from game.combat.godot_bridge import STUDIO_PORTRAITS, write_godot_combat_handoff
from game.management.equipment import equip_starter_loadout
from tools.verify_studio_arrivals import studio_deployment


def prepare_pair(output: Path, robots=("Rampart", "Robot-11")):
    output.mkdir(parents=True, exist_ok=True)
    entry = next(m for m in build_battle_map_catalog() if m.filename == "cybercity_inner_08_police_records.png")
    state, mission = studio_deployment(("rook", "longshot", "oracle"))
    squad = state.characters[:3]
    for name in robots:
        member = Character(name, role="robot")
        equip_starter_loadout(member.loadout, member.role)
        squad.append(member)
    state.characters = squad
    state.selected_agent_names = [m.name for m in squad]
    with patch("game.combat.godot_bridge.select_battle_map_entry", return_value=entry):
        current = write_godot_combat_handoff(state, mission, handoff_path=output / "current.json")
        data = json.loads(current.read_text(encoding="utf8"))
        with patch.dict(STUDIO_PORTRAITS):
            for unit in data["squad"][3:]:
                del STUDIO_PORTRAITS[Path(unit["portrait_path"]).stem]
            prior = write_godot_combat_handoff(state, mission, handoff_path=output / "prior.json")
    return prior, current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    prepare_pair(args.output)
