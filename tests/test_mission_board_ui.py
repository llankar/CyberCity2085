"""Mission board presentation rules."""

import unittest

from game.consequences import Consequence
from game.mission_templates import create_mission_templates
from game.gamestate import GameState
from game.mission_system import launch_selected_mission
from game.ui.mission_board import (
    build_mission_board_lines,
    build_selected_mission_lines,
    mission_outcome_pressure_lines,
    objective_label,
    risk_label,
)


class MissionBoardUITest(unittest.TestCase):
    def test_outcome_pressure_preview_uses_authored_effects_without_story_text(self):
        mission = create_mission_templates("Chrome Warrens")[0]
        mission.district_pressure = {"stability": 3}
        district = GameState().district
        district.stability = 95
        district.unrest = 20
        district.media_heat = 1
        mission.success_consequences = [
            Consequence(narrative_text="Hidden reveal", mechanical_effects={"stability": 4}),
            Consequence(mechanical_effects={"stability": 2, "unrest": -1}),
        ]
        mission.failure_consequences = [
            Consequence(mechanical_effects={"unrest": 3, "media_heat": -2}),
            Consequence(mechanical_effects={"media_heat": 2}),
        ]
        self.assertEqual(mission_outcome_pressure_lines(mission, district), [
            "ON VICTORY // District effects: Stability +2, Unrest -1",
            "ON FAILURE // District effects: Unrest +3, Media Heat +1",
        ])
        self.assertEqual((district.stability, district.unrest, district.media_heat), (95, 20, 1))

    def test_launch_journal_records_actual_district_changes(self):
        state = GameState()
        mission = create_mission_templates(state.district.name)[0]
        mission.district_pressure = {"stability": 5, "unrest": -4, "media_heat": 3}
        state.mission_templates = [mission]
        state.mission_board_generated_day = state.calendar.current_day
        state.mission_board_version = 2
        state.district.stability = 99
        state.district.unrest = 0
        state.district.media_heat = 20
        forecast = state.mission_launch_pressure_summary(mission)
        self.assertEqual(forecast, f"{state.district.name}: Stability +1, Media Heat +3")
        self.assertEqual(state.district.stability, 99)
        self.assertEqual(state.district.media_heat, 20)
        launch_selected_mission(state)
        self.assertEqual(state.district.stability, 100)
        self.assertEqual(state.district.unrest, 0)
        self.assertEqual(state.district.media_heat, 23)
        self.assertEqual(
            state.event_log[-1],
            f"Mission launched: {mission.title} against {mission.target_faction}. "
            f"{state.district.name}: Stability +1, Media Heat +3.",
        )

    def test_risk_and_objective_labels_keep_mission_rows_readable(self):
        self.assertEqual(risk_label(1), "contained")
        self.assertEqual(risk_label(3), "elevated")
        self.assertEqual(risk_label(4), "severe")
        self.assertEqual(objective_label("data_theft"), "DATA THEFT")
        self.assertEqual(objective_label("containment"), "CONTAIN")
        self.assertEqual(objective_label("civilian_rescue"), "RESCUE")
        self.assertEqual(objective_label("recon_scan"), "RECON")
        self.assertEqual(objective_label("unknown"), "ELIMINATE")

    def test_mission_board_lines_mark_selected_mission(self):
        missions = create_mission_templates("Chrome Warrens")
        lines = build_mission_board_lines(missions, selected_index=1)
        self.assertIn(">2. Sabotage: Jackal Relay Burn", lines[1])
        self.assertIn("Duration: 1 day", lines[1])

    def test_selected_mission_lines_are_split_in_sections(self):
        mission = create_mission_templates("Chrome Warrens")[0]
        lines = build_selected_mission_lines(mission)
        self.assertEqual(lines[0], "Risk: 2 (elevated)")
        self.assertEqual(lines[4], "Consequence: Moderate civilian tension")
        self.assertEqual(lines[6], "[Mission Summary]")
        self.assertEqual(lines[10], "[Risk & Complications]")

    def test_selected_mission_lines_fallback_when_data_missing(self):
        mission = create_mission_templates("Chrome Warrens")[0]
        mission.tags = []
        mission.possible_complications = []
        mission.emotional_impact_hint = {}

        lines = build_selected_mission_lines(mission)

        self.assertIn("Complications: none", lines)
        self.assertIn("Mission tags (normalized): none", lines)
        self.assertIn("Stress: UNKNOWN", lines)

    def test_selected_mission_lines_show_multiple_tags_and_high_stress(self):
        mission = create_mission_templates("Chrome Warrens")[2]
        mission.emotional_impact_hint = {
            "emotional_impact_summary": "Heavy emotional burden: rapid extraction required.",
            "risk_explanation": "Risk amplified by media spread.",
            "expected_stress_band": "critical",
            "normalized_tags": ["ghost_signal", "media_swarm"],
        }

        lines = build_selected_mission_lines(mission)

        self.assertTrue(any("Emotional summary: Heavy emotional burden" in line for line in lines))
        self.assertIn("Stress: CRITICAL", lines)
        self.assertIn("Mission tags (normalized): ghost_signal, media_swarm", lines)

    def test_selected_mission_lines_include_recommended_action(self):
        mission = create_mission_templates("Chrome Warrens")[0]
        lines = build_selected_mission_lines(mission)
        self.assertTrue(any(line.startswith("Recommended action:") for line in lines))

    def test_locked_mission_state_is_explicit(self):
        mission = create_mission_templates("Chrome Warrens")[1]
        mission.launch_block_reason = "Requires squad medic"

        lines = build_selected_mission_lines(mission)

        self.assertIn("Launch status: LOCKED (Requires squad medic)", lines)


if __name__ == "__main__":
    unittest.main()
