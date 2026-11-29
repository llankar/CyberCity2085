import unittest

from game.gamestate import GameState
from game.mission_system import resolve_mission_outcome
from game.mission_templates import MissionTemplate
from game.missions.complications import select_complications
from game.ui.screens.battle_debrief_view import build_battle_debrief_summary


class MissionComplicationsTest(unittest.TestCase):
    def test_counterintel_complication_applies_heat_on_mission_return(self):
        state = GameState()
        state.district.media_heat = 30
        complication = next(
            item for item in select_complications(80, ["data"], seed=1)
            if item.key == "mod_counterintel_ping"
        )
        complication.consequence.affected_district = state.district.name
        mission = MissionTemplate(
            id="district_fallout", title="Counterintel test", objective_text="Extract",
            target_faction="Corp 37", district=state.district.name, district_pressure={},
            starting_enemy_count=1, risk_level=3, possible_complications=[complication],
        )

        self.assertEqual(resolve_mission_outcome(state, mission, True), complication)
        self.assertEqual(state.district.media_heat, 33)
        self.assertIsNone(complication.consequence.affected_faction)
        report = build_battle_debrief_summary(state, True, mission, [], complication)
        self.assertEqual(report["district_changes"], [f"{state.district.name}: Media attention +3"])
        self.assertEqual(report["faction_changes"], [])

    def test_selection_varies_by_pressure_bucket(self):
        low = select_complications(district_pressure=10, mission_tags=["stealth"], seed=1)
        high = select_complications(district_pressure=80, mission_tags=["stealth"], seed=1)

        self.assertEqual(1, len(low))
        self.assertEqual(2, len(high))
        self.assertTrue(all(item.risk_threshold == 1 for item in low))
        self.assertTrue(all(item.risk_threshold == 3 for item in high))

    def test_selection_is_deterministic_with_seed(self):
        first = select_complications(district_pressure=55, mission_tags=["data", "infiltration"], seed=42)
        second = select_complications(district_pressure=55, mission_tags=["data", "infiltration"], seed=42)

        self.assertEqual([c.key for c in first], [c.key for c in second])

    def test_selection_works_without_tags(self):
        selected = select_complications(district_pressure=45, mission_tags=None, seed=8)

        self.assertTrue(selected)
        self.assertLessEqual(len(selected), 2)


if __name__ == "__main__":
    unittest.main()
