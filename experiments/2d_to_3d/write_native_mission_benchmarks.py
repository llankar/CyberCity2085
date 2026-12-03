"""Prepare isolated Godot performance fixtures through the real mission bridge."""

import argparse
import json
import os
from pathlib import Path

from game.campaign.story_missions import STORY_MISSIONS
from game.character import Character
from game.combat.godot_bridge import build_godot_combat_payload
from game.gamestate import GameState
from game.mission_generation import _regional_missions, story_mission_to_template


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogue", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--story", action="store_true", help="Prepare authored story encounters")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write benchmark evidence on E:")
    os.environ["CYBERCITY_DEV_3D_CATALOGUE"] = str(args.catalogue.resolve(strict=True))
    state = GameState()
    state.characters = [
        Character("Rook", role="samurai"),
        Character("Longshot", role="sniper"),
        Character("Oracle", role="psi"),
    ]
    state.selected_agent_names = [agent.name for agent in state.characters]
    missions = (
        [story_mission_to_template(story, state) for story in STORY_MISSIONS]
        if args.story else _regional_missions("Chrome Warrens")
    )
    for mission in missions:
        payload = build_godot_combat_payload(state, mission)
        if not payload["map"].get("model_3d") or not payload["map"].get("geometry"):
            raise RuntimeError(f"Missing native model or tactical survey for {mission.id}")
        payload["audio"]["enabled"] = False
        directory = args.output / mission.id
        directory.mkdir(parents=True, exist_ok=True)
        (directory / "source.json").write_text(json.dumps(payload), encoding="utf-8")
        print(mission.id, payload["map"]["path"], payload["mission"]["enemy_theme"])


if __name__ == "__main__":
    main()
