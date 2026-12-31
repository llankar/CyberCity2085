import json
import pytest

from game.campaign.ending import evaluate_campaign_ending
from game.campaign.service import record_story_mission_complete, tick_campaign
from game.character import Character
from game.gamestate import GameState
from game.ui.screens.campaign_ending_view import build_ending_summary


ACT_MISSIONS = {
    1: ("sm_act1_espionage", "sm_act1_recon", "sm_act1_witnesses"),
    2: ("sm_act2_drone", "sm_act2_data", "sm_act2_breakwater"),
    3: ("sm_act3_perf", "sm_act3_delhi", "sm_act3_names_below"),
    4: ("sm_act4_hungry", "sm_act4_archive", "sm_act4_two_voices"),
    5: ("sm_act5_citadel", "sm_act5_expose", "sm_act5_seven_minutes"),
}


def test_campaign_can_progress_from_act_one_to_a_finale() -> None:
    state = GameState(characters=[Character("Mara", nickname="Ghost")])

    for act, mission_ids in ACT_MISSIONS.items():
        assert state.campaign.current_act == act
        for mission_id in mission_ids:
            record_story_mission_complete(state, mission_id)

    assert state.campaign.current_act == 5
    assert state.campaign.ending is not None
    assert state.campaign.ending.outcome_id
    assert any("Mara" in line for line in state.campaign.ending.agent_epilogues)
    assert "campaign_complete" in state.campaign.act_triggers_seen


def test_each_act_has_exactly_the_story_missions_required_to_progress() -> None:
    from game.campaign.campaign_state import CampaignState
    from game.campaign.story_missions import story_missions_for_act

    campaign = CampaignState()
    all_ids: list[str] = []
    for act in range(1, 6):
        campaign.current_act = act
        missions = story_missions_for_act(act)
        assert len(missions) == campaign.missions_required == 3
        assert all(mission.briefing and mission.objective_text for mission in missions)
        all_ids.extend(mission.id for mission in missions)
    assert len(all_ids) == len(set(all_ids)) == 15


def test_story_mission_completion_is_idempotent() -> None:
    state = GameState()

    record_story_mission_complete(state, "sm_act1_espionage")
    record_story_mission_complete(state, "sm_act1_espionage")

    assert state.campaign.act_progress == 1
    assert state.campaign.completed_story_missions == ["sm_act1_espionage"]


def test_finale_evaluation_uses_world_and_agent_history() -> None:
    state = GameState(characters=[Character("Iris", reputation=["the Warsaw witness"])])
    state.campaign.discovered_intel = [f"intel_{index}" for index in range(18)]
    state.campaign.world.pharmacorp_secret = "exposed"
    state.campaign.world.ai_factions_status = "confirmed"
    state.campaign.world.perfs_status = "understood"
    state.campaign.world.new_delhi_status = "revealed"

    ending = evaluate_campaign_ending(state)

    assert ending.outcome_id == "human_coalition"
    assert any("P-77" in line for line in ending.world_lines)
    assert any("Iris" in line and "Warsaw witness" in line for line in ending.agent_epilogues)


def test_isolated_finale_accounts_for_starver_conversion() -> None:
    vera = Character("Vera", role="starver", starver_transformed=True)
    state = GameState(characters=[vera])
    ending = evaluate_campaign_ending(state)
    assert ending.outcome_id == "legacy_in_ashes"
    assert ending.agent_epilogues == ["Vera was lost to the squad after becoming a Starving."]

    state.characters.append(Character("Iris", relationships={"Vera": 3}))
    ending = evaluate_campaign_ending(state)
    assert ending.outcome_id != "legacy_in_ashes"
    assert "Iris carries the memory of who Vera was before the conversion." in ending.agent_epilogues


@pytest.mark.parametrize(
    ("alive", "exposed", "siege", "expected"),
    [
        (False, True, True, "legacy_in_ashes"),
        (True, False, True, "corporate_hegemony"),
        (True, False, False, "guarded_survival"),
        (True, True, False, "human_coalition"),
    ],
)
def test_isolated_finale_outcome_is_preserved_in_the_saved_summary(
    tmp_path, alive, exposed, siege, expected
) -> None:
    state = GameState(characters=[Character("Rook")] if alive else [])
    for faction in state.factions:
        faction.hostility_to_player = 0
    if siege:
        state.campaign.world.new_york_status = "siege"
        state.campaign.world.hungry_tide_progress = 100
    if exposed:
        state.campaign.world.pharmacorp_secret = "exposed"
        state.campaign.discovered_intel = [f"intel_{index}" for index in range(18)]
    state.campaign.ending = evaluate_campaign_ending(state)
    assert state.campaign.ending.outcome_id == expected

    path = tmp_path / "ending.json"
    state.save(path)
    assert build_ending_summary(GameState.load(path)) == build_ending_summary(state)


def test_finale_formats_a_stored_reputation_award() -> None:
    state = GameState(characters=[Character("Rook", reputation=["elite_breaker"])])
    ending = evaluate_campaign_ending(state)
    assert "Rook leaves the war with a reputation as Elite Breaker." in ending.agent_epilogues
    assert state.characters[0].reputation == ["elite_breaker"]


def test_finale_surfaces_tactical_memory_but_ignores_unrelated_history() -> None:
    remembered = Character("Vera", relationships={"Mako": 3})
    remembered.history = [
        "Joined the squad on day 2.",
        "Ghost Order Cache: held on at 2 HP and neutralized a hostile.",
    ]
    ordinary = Character("Mako")
    ordinary.history = ["Joined the squad on day 3."]

    ending = evaluate_campaign_ending(GameState(characters=[remembered, ordinary]))

    vera_epilogue = next(line for line in ending.agent_epilogues if line.startswith("Vera"))
    assert "watching Mako's back" in vera_epilogue and "held on at 2 HP" in vera_epilogue
    assert any("Mako survives, carrying" in line for line in ending.agent_epilogues)


def test_finale_acknowledges_operatives_still_recovering() -> None:
    state = GameState(characters=[
        Character("Mako", recovery_turns=1),
        Character("Vera", recovery_turns=3),
    ])
    ending = evaluate_campaign_ending(state)
    assert "Mako survives and has 1 day left before returning to duty." in ending.agent_epilogues
    assert "Vera survives and has 3 days left before returning to duty." in ending.agent_epilogues


def test_finale_remembers_the_fatal_mission_and_the_surviving_bond(tmp_path) -> None:
    from game.mission_templates import create_mission_templates

    fallen = Character("Mara", nickname="Ghost")
    survivor = Character("Vera", relationships={"Mara": 7, "Former recruit": 10})
    rival = Character("Iris", relationships={"Vera": -10})
    state = GameState(characters=[fallen, survivor, rival])
    state.active_mission = create_mission_templates()[0]
    title = state.active_mission.title
    state.record_agent_death(fallen)
    state.active_mission = None
    path = tmp_path / "memorial.json"
    state.save(str(path))
    loaded = GameState.load(str(path))

    epilogues = evaluate_campaign_ending(loaded).agent_epilogues
    assert f'Mara "Ghost" fell during {title} and lives on in the squad\'s roll of honour.' in epilogues
    assert "Vera carries Mara's memory into the new city." in epilogues
    assert any(line.startswith("Iris survives") for line in epilogues)


def test_finale_round_trips_and_old_saves_default_safely(tmp_path) -> None:
    state = GameState(characters=[Character("Kade")])
    state.campaign.ending = evaluate_campaign_ending(state)
    save_path = tmp_path / "finale.json"
    state.save(str(save_path))

    loaded = GameState.load(str(save_path))
    assert loaded.campaign.ending == state.campaign.ending

    payload = json.loads(save_path.read_text(encoding="utf-8"))
    payload["campaign"].pop("ending")
    payload["campaign"].pop("completed_story_missions")
    save_path.write_text(json.dumps(payload), encoding="utf-8")
    legacy = GameState.load(str(save_path))
    assert legacy.campaign.ending is None
    assert legacy.campaign.completed_story_missions == []


def test_resolved_campaign_stops_ticking_and_builds_ui_payload() -> None:
    state = GameState(characters=[Character("Nyx")])
    state.campaign.ending = evaluate_campaign_ending(state)
    before = state.campaign.world.hungry_tide_progress
    state.calendar.current_day = 14

    tick_campaign(state)
    summary = build_ending_summary(state)

    assert state.campaign.world.hungry_tide_progress == before
    assert summary["outcome_id"] == state.campaign.ending.outcome_id
    assert summary["continue_action"] == "TitleView"
    assert any("Nyx" in line for line in summary["agent_epilogues"])


def test_fallen_agent_is_remembered_after_save_reload(tmp_path) -> None:
    fallen = Character("Rook", nickname="Ghost")
    state = GameState(characters=[fallen, Character("Nyx")])
    state.record_agent_death(fallen)
    state.record_agent_death(fallen)
    path = tmp_path / "memorial.json"
    state.save(str(path))

    loaded = GameState.load(str(path))
    ending = evaluate_campaign_ending(loaded)
    assert [agent.name for agent in loaded.characters] == ["Nyx"]
    assert ending.agent_epilogues.count('Rook "Ghost" lives on in the squad\'s roll of honour.') == 1
