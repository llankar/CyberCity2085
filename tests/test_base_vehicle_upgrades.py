import pytest

from game.gamestate import GameState
from game.character import Character
from game.combat.godot_bridge import build_godot_combat_payload, write_godot_combat_handoff
from game.combat.godot_resolution import resolve_godot_result
from game.combat.session_protocol import create_session
from game.combat_system import create_player_units
from game.combat_actions import available_combat_actions
from game.management.equipment import default_equipment_catalog, equipment_purchase_price
from game.mission_system import deployment_duration_days, launch_selected_mission
from game.mission_templates import MissionTemplate
from game.ui.screens.mission_briefing_view import build_mission_briefing_facts
from game.ui.screens.battle_debrief_view import build_consequence_summary_lines
from game.ui.screens.mission_board import build_mission_board_lines
from test_unified_mission_resolution import scenario
from pathlib import Path
from unittest.mock import Mock, patch
from game.ui.components import briefing_scene
from game.ui.layouts.world_map_beacons import Rect


def test_base_and_vehicle_upgrades_purchase_atomically_and_persist(tmp_path):
    state = GameState()
    state.funds.current_funds = 100_000
    assert state.purchase_base_upgrade("trauma_center")[0]
    assert state.purchase_base_upgrade("field_medevac", vehicle=True)[0]
    balance = state.available_funds
    assert not state.purchase_base_upgrade("field_medevac", vehicle=True)[0]
    assert state.available_funds == balance
    path = tmp_path / "upgrades.json"
    state.save(path)
    restored = GameState.load(path)
    assert restored.base_upgrade_ids == ["trauma_center"]
    assert restored.vehicle_upgrade_ids == ["field_medevac"]


def test_rapid_fabricator_discount_is_used_by_real_purchase():
    item = default_equipment_catalog()["primary_weapon"][0]
    state = GameState(base_upgrade_ids=["rapid_fabricator"])
    expected = max(1, int(round(equipment_purchase_price(item) * .9 / 10) * 10))
    state.funds.current_funds = expected
    assert state.equipment_price(item) == expected
    assert state.purchase_equipment(item)[0]
    assert state.available_funds == 0


def test_vector_engines_shorten_launched_mission_and_boost_both_combat_clients():
    agent = Character("Rook", role="samurai")
    mission = MissionTemplate(
        id="vector", title="Vector", objective_text="Deploy",
        target_faction="Starvers", district="Chrome", district_pressure={},
        starting_enemy_count=3, duration_days=3, objective_type="defend",
    )
    state = GameState(
        characters=[agent], selected_agent_names=[agent.name],
        mission_templates=[mission], vehicle_upgrade_ids=["vector_engines", "armored_cradle"],
    )
    state.mission_board_generated_day = state.calendar.current_day
    state.mission_board_version = 2
    launched = launch_selected_mission(state)
    assert launched.duration_days == 2
    assert launched.defense_turns == 12
    assert MissionTemplate.from_dict(launched.to_dict()).defense_turns == 12
    assert deployment_duration_days(state, mission) == launched.duration_days
    assert mission.duration_days == 3
    assert build_mission_briefing_facts(state, launched)["duration_days"] == 2
    mission.duration_days = 1
    assert deployment_duration_days(state, mission) == 1
    bonuses = state.deployment_combat_bonuses()
    unit = create_player_units([agent], deployment_bonuses=bonuses)[0]
    baseline = create_player_units([agent])[0]
    assert unit.stats.defense == baseline.stats.defense + 2
    assert unit.initiative_bonus == baseline.initiative_bonus + 1
    payload = build_godot_combat_payload(state, launched)
    assert payload["mission"]["objective_geometry"]["defend_turns_required"] == 12
    assert payload["squad"][0]["defense"] == baseline.stats.defense + 2
    assert payload["squad"][0]["initiative"] > 0
    assert payload["combat_ui"]["deployment_upgrades"] == ["vector_engines", "armored_cradle"]


def test_signal_array_reveals_real_hostile_estimate_in_briefing():
    from game.management.base_upgrades import BASE_UPGRADES

    signal_array = next(upgrade for upgrade in BASE_UPGRADES if upgrade.id == "signal_array")
    assert signal_array.effect == "HOSTILE ESTIMATE UNLOCKED"
    mission = MissionTemplate(
        id="signal", title="Signal", objective_text="Inspect signals",
        target_faction="Starvers", district="Chrome", district_pressure={},
        starting_enemy_count=6,
    )
    limited = build_mission_briefing_facts(GameState(), mission)
    informed = build_mission_briefing_facts(
        GameState(base_upgrade_ids=["signal_array"]), mission
    )
    assert limited["mission_intel_level"] == 0 and "Limited" in limited["hostile_estimate"]
    assert informed["mission_intel_level"] == 1
    assert informed["hostile_estimate"] == "6 hostiles // Starvers doctrine"
    from game.ui.screens.world_map_view import signal_array_hostile_estimate

    assert signal_array_hostile_estimate(GameState(), mission) is None
    assert signal_array_hostile_estimate(
        GameState(base_upgrade_ids=["signal_array"]), mission
    ) == informed["hostile_estimate"]
    assert "Enemies 6" not in build_mission_board_lines([mission], 0)[0]
    for facts in (limited, informed):
        presenter = Mock(u=1, mission=mission, facts=facts, lines={"objective": []}, regions={})
        presenter.view._elapsed = 0
        with patch.object(briefing_scene.arcade, "draw_lrbt_rectangle_outline"), patch.object(
            briefing_scene.arcade, "draw_line"
        ):
            briefing_scene.draw_scene(presenter, Rect(0, 0, 800, 600))
        intel_call = presenter.scroll_text.call_args
        assert intel_call.args[0] == "intel"
        assert intel_call.args[2][0] == facts["hostile_estimate"]
        assert f"MISSION DURATION // {mission.duration_days}d" in intel_call.args[2]


@pytest.mark.parametrize("has_center", [False, True])
def test_trauma_center_removes_one_additional_recovery_day(tmp_path, has_center):
    state, mission, session, result = scenario(tmp_path)
    if has_center:
        state.base_upgrade_ids.append("trauma_center")
    result["agents"][0]["hp"] = 0
    with patch("game.battle_outcomes.random.choice", return_value="critically injured"):
        resolve_godot_result(state, mission, result, session["session_id"])
    assert state.characters[0].recovery_turns == (0 if has_center else 1)
    lines = build_consequence_summary_lines(state, True, mission, [])
    assert ("Trauma Center reduced Vera's recovery by one day." in lines) == has_center


def test_field_medevac_prevents_exactly_one_fatality_per_mission(tmp_path):
    state, mission, _, result = scenario(tmp_path)
    second = Character("Rook", role="samurai")
    state.characters.append(second)
    state.selected_agent_names.append(second.name)
    state.vehicle_upgrade_ids.append("field_medevac")
    path = write_godot_combat_handoff(
        state, mission, handoff_path=tmp_path / "medevac-handoff.json"
    )
    _, session = create_session(state, mission, path)
    result["session_id"] = session["session_id"]
    result["outcome"] = "defeat"
    result["agents"][0]["hp"] = 0
    result["agents"].append({
        "name": second.name, "hp": 0, "max_hp": second.stats.max_hp,
    })

    with patch("game.battle_outcomes.random.choice", return_value="killed"):
        resolve_godot_result(state, mission, result, session["session_id"])

    assert [character.name for character in state.characters] == ["Vera"]
    assert any("Field Medevac" in line for line in state.characters[0].history)
    vehicle = state.latest_mission_debrief["deployment_vehicle"]
    assert vehicle["field_medevac_available"] and vehicle["field_medevac_used"]
    assert vehicle["field_medevac_patient"] == "Vera"
    assert "Field Medevac stabilized Vera." in build_consequence_summary_lines(state, False, mission, [])
    assert any(
        line["agent_name"] == "Vera" and line["consequence_type"] in {"injured", "recovering"}
        for line in state.latest_mission_debrief["lines"]
    )
    assert not any(
        "No surviving agents" in line
        for line in state.latest_mission_debrief["rpg_links"]
    )
    vehicle.pop("field_medevac_patient")  # Reports from older saves only stored the usage flag.
    assert "Field Medevac stabilized a critically wounded operative." in build_consequence_summary_lines(
        state, False, mission, []
    )


def test_medevac_purchased_after_deployment_cannot_rescue_this_squad(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    state.vehicle_upgrade_ids.append("field_medevac")
    result["outcome"] = "defeat"
    result["agents"][0]["hp"] = 0
    with patch("game.battle_outcomes.random.choice", return_value="killed"):
        resolve_godot_result(state, mission, result, session["session_id"])

    assert state.characters == []
    vehicle = state.latest_mission_debrief["deployment_vehicle"]
    assert not vehicle["field_medevac_available"]
    assert not vehicle["field_medevac_used"]


def test_heavy_strike_is_exposed_only_while_vehicle_charge_is_available():
    agent = Character("Rook", role="samurai")
    unit = create_player_units([agent])[0]
    normal = {action.key for action in available_combat_actions(unit)}
    supported = {
        action.key
        for action in available_combat_actions(unit, heavy_strike_available=True)
    }
    assert "heavy_strike" not in normal
    assert "heavy_strike" in supported


def test_godot_heavy_strike_usage_reaches_mission_debrief(tmp_path):
    state, mission, _, result = scenario(tmp_path)
    state.vehicle_upgrade_ids.append("heavy_strike")
    path = write_godot_combat_handoff(
        state, mission, handoff_path=tmp_path / "heavy-strike-handoff.json"
    )
    _, session = create_session(state, mission, path)
    result["session_id"] = session["session_id"]
    result["heavy_strike_used"] = True
    resolve_godot_result(state, mission, result, session["session_id"])
    vehicle = state.latest_mission_debrief["deployment_vehicle"]
    assert vehicle["heavy_strike_available"]
    assert vehicle["heavy_strike_used"]
    assert "Nighthawk support strike used." in build_consequence_summary_lines(state, True, mission, [])


def test_godot_rejects_heavy_strike_unavailable_at_deployment(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    state.vehicle_upgrade_ids.append("heavy_strike")
    result["heavy_strike_used"] = True

    with pytest.raises(ValueError, match="unavailable at deployment"):
        resolve_godot_result(state, mission, result, session["session_id"])

    assert state.combat_sessions[session["session_id"]]["status"] == "pending"


def test_nighthawk_uses_existing_local_vtol_art():
    art = Path("assets/units/vehicle_aerial_military_04_vtol_stealth_dropship_512.png")
    assert art.is_file() and art.stat().st_size > 0
    source = Path("game/ui/components/departments/research.py").read_text(encoding="utf-8")
    assert art.as_posix() in source
