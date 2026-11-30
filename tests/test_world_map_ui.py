"""World map mission selection helpers."""

import unittest

from game.mission_templates import MissionTemplate
from game.ui.navigation import active_shortcuts_for_screen
from game.ui.screens.world_map import (
    WORLD_MAP_PATH,
    build_world_map_mission_nodes,
    infer_world_map_site,
    mission_label_text,
    mission_site_name,
)
from game.ui.screens.world_map_view import (
    build_world_map_layout, _compact_briefing_lines, _story_briefing, _story_retry_line,
)


def _mission(title: str, district: str = "Chrome Warrens", objective_text: str = "Test the map flow.") -> MissionTemplate:
    return MissionTemplate(
        id=title.lower().replace(" ", "_"),
        title=title,
        objective_text=objective_text,
        target_faction="Test Faction",
        district=district,
        district_pressure={},
        starting_enemy_count=1,
        risk_level=2,
        fund_reward=40,
        duration_days=1,
    )


class WorldMapUITest(unittest.TestCase):
    def test_world_map_asset_reference_stays_on_the_expected_image(self):
        self.assertEqual(WORLD_MAP_PATH.name, "Player_World_Map_1778155726161.png")
        self.assertTrue(WORLD_MAP_PATH.exists())

    def test_site_inference_uses_explicit_attribute_before_keywords(self):
        mission = _mission("Harbor Echo")
        mission.world_map_site = "Tokyo"

        self.assertEqual(infer_world_map_site(mission), "tokyo")
        self.assertEqual(mission_site_name("new_york"), "NEW YORK")
        self.assertEqual(mission_label_text(mission), "HARBOR ECHO")

    def test_world_map_nodes_stay_within_the_display_area(self):
        missions = [_mission("North Grid"), _mission("East Gate", district="Badlands")]
        missions[0].world_map_site = "new_york"
        missions[1].world_map_site = "tokyo"

        nodes = build_world_map_mission_nodes(missions, 1, 100, 200, 500, 700)

        self.assertEqual(len(nodes), 2)
        self.assertEqual(nodes[1].site_key, "tokyo")
        self.assertTrue(all(100 <= node.pin_x <= 500 for node in nodes))
        self.assertTrue(all(200 <= node.pin_y <= 700 for node in nodes))
        self.assertTrue(all(node.hit_left <= node.pin_x <= node.hit_right for node in nodes))
        self.assertTrue(all(node.hit_bottom <= node.pin_y <= node.hit_top for node in nodes))

    def test_world_map_layout_keeps_the_map_nearly_full_screen(self):
        right_layout = build_world_map_layout(1280, 720, selected_pin_x=1120)
        left_layout = build_world_map_layout(1280, 720, selected_pin_x=160)

        self.assertGreaterEqual(right_layout.map_right - right_layout.map_left, 1250)
        self.assertGreaterEqual(right_layout.map_top - right_layout.map_bottom, 560)
        self.assertLessEqual(right_layout.briefing_right - right_layout.briefing_left, 420)
        self.assertLess(right_layout.briefing_left, 220)
        self.assertGreater(left_layout.briefing_left, 800)
        self.assertGreater(left_layout.briefing_right, left_layout.briefing_left)

    def test_world_map_briefing_summary_stays_compact(self):
        mission = _mission("Sabotage: Jackal Relay", objective_text="Test the map flow.")
        mission.emotional_impact_hint = {
            "short_text": "High emotional stakes",
            "text": "A very long emotional summary that should not spill across the panel.",
        }

        lines = _compact_briefing_lines(mission)

        self.assertEqual(len(lines), 4)
        self.assertTrue(lines[0].startswith("Risk:"))
        self.assertTrue(all(len(line) <= 80 for line in lines))

    def test_final_mission_briefing_includes_authored_story_context(self):
        from game.campaign.story_missions import STORY_MISSIONS_BY_ID

        mission = _mission("Seven Minutes to Dawn")
        self.assertEqual(_story_briefing(mission), "")
        mission.id = "sm_act5_seven_minutes"
        self.assertEqual(_story_briefing(mission), STORY_MISSIONS_BY_ID[mission.id].briefing)
        self.assertIn("emergency authority", _story_briefing(mission))

    def test_story_retry_uses_last_applied_attempt_for_the_selected_mission(self):
        from game.gamestate import GameState

        state = GameState()
        mission = _mission("Seven Minutes to Dawn")
        mission.id = "sm_act5_seven_minutes"
        state.combat_sessions = {
            "earlier": {"mission_id": mission.id, "status": "applied", "confirmed_result": {"outcome": "defeat"}},
            "last": {"mission_id": mission.id, "status": "applied", "confirmed_result": {"outcome": "retreat"}},
            "pending": {"mission_id": mission.id, "status": "pending"},
        }
        self.assertIn("Tactical retreat", _story_retry_line(state, mission))
        mission.id = "sm_act5_expose"
        self.assertEqual(_story_retry_line(state, mission), "")

    def test_mission_board_shortcuts_mention_map_pins(self):
        shortcuts = active_shortcuts_for_screen("mission_board", has_room_open=False)

        self.assertIn("Select mission", shortcuts)

    def test_back_returns_to_closed_headquarters_base(self):
        from unittest.mock import patch
        from game.ui.screens.world_map_view import MissionWorldMapView

        class Window:
            width, height, shown_view = 1280, 720, None
            def show_view(self, view):
                self.shown_view = view

        class Room:
            is_open = False
        class Management:
            def __init__(self, state):
                self.game_state, self.room_ui = state, Room()
            def setup(self):
                pass

        window = Window()
        world = object.__new__(MissionWorldMapView)
        world.game_state = object()
        world.window = window
        with patch("game.ui.screens.management_screen.ManagementView", Management):
            world._back_to_management()
        self.assertIsInstance(world.window.shown_view, Management)
        self.assertFalse(world.window.shown_view.room_ui.is_open)

    def test_unarmed_warning_keeps_launch_button_name(self):
        from game.gamestate import GameState
        from game.recruitment import recruit_agent
        from game.ui.screens.world_map_view import MissionWorldMapView

        state = GameState()
        agent = recruit_agent(state.characters, "samurai")
        agent.loadout.primary_weapon = None
        state.selected_agent_names = [agent.name]
        view = object.__new__(MissionWorldMapView)
        view.game_state = state
        view._selection_type = "combat"
        label, color = view._launch_button_presentation()
        self.assertEqual(label, "LAUNCH MISSION")
        self.assertGreater(min(color[:3]), 70)
        from game.campaign.story_missions import STORY_MISSIONS_BY_ID
        state.selected_mission_index = next(
            i for i, mission in enumerate(state.mission_templates)
            if mission.id not in STORY_MISSIONS_BY_ID
        )
        mission = state.mission_templates[state.selected_mission_index]
        state.unavailable_mission_ids.append(mission.id)
        self.assertEqual(view._launch_button_presentation()[0], "ROUTE CLOSED")
        state.unavailable_mission_ids.clear()
        self.assertEqual(view._launch_button_presentation()[0], "LAUNCH MISSION")



if __name__ == "__main__":
    unittest.main()

def test_closed_routes_suggest_open_contracts_in_the_same_environment_first():
    from types import SimpleNamespace
    from game.ui.screens.world_map_view import _open_route_alternatives

    closed, blocked, active, other, nearby = [
        _mission(title) for title in ("Closed", "Blocked", "Active", "Other", "Nearby")
    ]
    for index, mission in enumerate((closed, blocked, active, other, nearby)):
        mission.id = f"route_{index}"
        mission.battle_environment = "city"
    other.battle_environment = "wasteland"
    state = SimpleNamespace(
        active_mission=active,
        unavailable_mission_ids=[closed.id, blocked.id],
        mission_templates=[closed, blocked, active, other, nearby],
    )
    assert _open_route_alternatives(state, closed) == [nearby, other]

def test_breakdown_preview_lists_only_deployable_agents_over_the_threshold():
    from game.character import Character
    from game.ui.screens.world_map_view import _breakdown_warning

    mission = _mission("Risky operation")
    mission.risk_level = 4
    ready = Character("Vera", stress=71)
    steady = Character("Rook", stress=70)
    recovering = Character("Echo", stress=90, recovery_turns=1)
    assert _breakdown_warning([ready, steady, recovering], mission) == (
        "BREAKDOWN RISK // Projected stress: Vera 85%."
    )
    assert not _breakdown_warning([steady, recovering], mission)

def test_changed_squad_requires_new_breakdown_confirmation():
    from unittest.mock import patch
    from game.character import Character
    from game.gamestate import GameState
    from game.ui.screens.world_map_view import MissionWorldMapView

    state = GameState(characters=[Character("Vera", stress=90), Character("Rook", stress=90)])
    state.selected_agent_names = ["Vera"]
    view = object.__new__(MissionWorldMapView)
    view.game_state = state
    view._selection_type = "combat"
    view._pending_launch_risk = None

    with patch("game.ui.screens.world_map_view._launch_mission") as launch:
        view._launch_selected_mission()
        assert "Vera" in view._message
        state.selected_agent_names = ["Rook"]
        view._launch_selected_mission()
        assert "Rook" in view._message and "Vera" not in view._message
        launch.assert_not_called()
