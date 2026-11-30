"""Mission board generation keeps daily flavor while staying deterministic."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from game.gamestate import GameState
from game.combat.godot_bridge import build_godot_combat_payload
from game.mission_generation import _regional_missions, generate_mission_board
from game.mission_templates import MissionComplication, create_mission_templates
from game.mission_system import ensure_mission_templates, resolve_mission_outcome


class MissionGenerationTest(unittest.TestCase):
    def test_same_day_board_replaces_story_completed_under_legacy_rules(self):
        state = GameState()
        state.campaign.current_act = 5
        ensure_mission_templates(state)
        self.assertIn("sm_act5_citadel", {mission.id for mission in state.mission_templates})
        state.campaign.record_trigger("story_complete_sm_act5_citadel")
        self.assertEqual(state.mission_board_generated_day, state.calendar.current_day)
        ensure_mission_templates(state)
        story_ids = [mission.id for mission in state.mission_templates if mission.id.startswith("sm_")]
        self.assertEqual(story_ids, ["sm_act5_expose"])

    def test_story_board_refreshes_after_same_day_progress_and_reload(self):
        from game.campaign.service import record_story_mission_complete

        state = GameState()
        state.campaign.current_act = 5
        ensure_mission_templates(state)
        self.assertIn("sm_act5_citadel", {mission.id for mission in state.mission_templates})

        record_story_mission_complete(state, "sm_act5_citadel")
        with TemporaryDirectory() as directory:
            path = Path(directory) / "story.json"
            state.save(path)
            restored = GameState.load(path)
        self.assertEqual(restored.calendar.current_day, state.calendar.current_day)
        ensure_mission_templates(restored)
        story_ids = [mission.id for mission in restored.mission_templates if mission.id.startswith("sm_")]
        self.assertEqual(story_ids, ["sm_act5_expose"])

    def test_district_complication_reaches_board_with_two_authored_entries(self):
        state = GameState()
        template = create_mission_templates(state.district.name)[0]
        signature = template.possible_complications[0]
        situational = MissionComplication("district_test", "District complication", "District event", 1)
        with (
            patch("game.mission_generation.create_mission_templates", return_value=[template]),
            patch("game.mission_generation._regional_missions", return_value=[]),
            patch("game.mission_generation._inject_story_mission"),
            patch("game.mission_generation.select_complications", return_value=[signature, situational]),
        ):
            mission = next(m for m in generate_mission_board(state, 2) if m.id.startswith(template.id + "_d"))
        self.assertEqual(
            [complication.key for complication in mission.possible_complications],
            [signature.key, situational.key],
        )

    def test_archive_command_applies_and_preserves_samurai_faction_pressure(self):
        mission = next(m for m in _regional_missions("Chrome Warrens") if m.id == "samurai_intercept")
        state = GameState()
        self.assertIsNone(state.get_faction(mission.target_faction))
        resolve_mission_outcome(state, mission, True)
        faction = state.get_faction(mission.target_faction)
        self.assertEqual((faction.influence, faction.hostility_to_player), (51, 52))
        resolve_mission_outcome(state, mission, False)
        self.assertEqual((faction.influence, faction.hostility_to_player), (54, 52))
        self.assertEqual(sum(entry.name == faction.name for entry in state.factions), 1)

    def test_regional_outcomes_apply_contract_specific_district_effects(self):
        missions = {mission.id: mission for mission in _regional_missions("Chrome Warrens")}
        for contract, victory, field, delta in (
            ("shelter_perimeter", True, "stability", 5),
            ("clinic_breach", False, "media_heat", 5),
            ("samurai_intercept", False, "media_heat", 2),
        ):
            with self.subTest(contract=contract):
                state = GameState()
                setattr(state.district, field, 30)
                resolve_mission_outcome(state, missions[contract], victory)
                self.assertEqual(getattr(state.district, field), 30 + delta)

    def test_regional_contracts_offer_defense_containment_and_priority_targets(self):
        missions = {mission.id: mission for mission in _regional_missions("Chrome Warrens")}
        expected = {
            "shelter_perimeter": "defend",
            "clinic_breach": "containment",
            "samurai_intercept": "assassination",
        }
        state = GameState()
        for contract, objective in expected.items():
            with self.subTest(contract=contract):
                mission = missions[contract]
                payload = build_godot_combat_payload(state, mission)
                self.assertEqual(payload["mission"]["objective_type"], objective)
                self.assertTrue(payload["map"]["path"])

    def test_daily_generation_creates_day_tagged_board(self):
        game_state = GameState(mission_templates=[])

        ensure_mission_templates(game_state)

        self.assertEqual(game_state.mission_board_generated_day, game_state.calendar.current_day)
        self.assertTrue(game_state.mission_templates)
        self.assertGreaterEqual(len(game_state.mission_templates), 3)
        self.assertLessEqual(len(game_state.mission_templates), 6)
        self.assertTrue(
            any(f"Day {game_state.calendar.current_day}" in m.title for m in game_state.mission_templates)
        )
        self.assertTrue(
            all(
                f"Day {game_state.calendar.current_day}" in m.title or m.title.startswith("[STORY]")
                for m in game_state.mission_templates
            )
        )

    def test_same_day_generation_is_stable(self):
        game_state = GameState(mission_templates=[])

        ensure_mission_templates(game_state)
        first_ids = [m.id for m in game_state.mission_templates]
        ensure_mission_templates(game_state)
        second_ids = [m.id for m in game_state.mission_templates]

        self.assertEqual(first_ids, second_ids)

    def test_next_day_regenerates_board(self):
        game_state = GameState(mission_templates=[])

        ensure_mission_templates(game_state)
        day_one_ids = [m.id for m in game_state.mission_templates]

        game_state.advance_one_day("test")
        ensure_mission_templates(game_state)
        day_two_ids = [m.id for m in game_state.mission_templates]

        self.assertNotEqual(day_one_ids, day_two_ids)


if __name__ == "__main__":
    unittest.main()
