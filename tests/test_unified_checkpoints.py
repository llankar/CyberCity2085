"""Durable recovery must replay presentation, never campaign rewards."""
import copy
import json
import shutil
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
from test_unified_mission_resolution import scenario
from game.combat.checkpoints import checkpoint_info, latest_combat_checkpoint, load_combat_checkpoint
from game.combat.godot_resolution import resolve_godot_result
from game.combat.return_snapshot import resume_return, complete_return
from game.combat.session_protocol import create_session


def test_before_checkpoint_recovers_pending_mission(tmp_path):
    state, mission, session, _ = scenario(tmp_path)
    path = Path(state.combat_sessions[session['session_id']]['checkpoints']['before'])
    restored, sid = load_combat_checkpoint(path)
    assert sid == session['session_id']
    assert restored.active_mission.id == mission.id
    assert restored.combat_sessions[sid]['status'] == 'pending'
    assert restored.available_funds == state.available_funds
    assert latest_combat_checkpoint(path.parent.parent) == path


def test_continue_skips_newer_checkpoint_with_unreadable_campaign_data(tmp_path):
    from game.combat.checkpoints import iter_combat_checkpoints
    from game.ui.screens.title_screen import TitleView

    state, mission, session, result = scenario(tmp_path)
    sid = session["session_id"]
    resolve_godot_result(state, mission, result, sid)
    paths = state.combat_sessions[sid]["checkpoints"]
    after = Path(paths["after"])
    invalid = json.loads(after.read_text(encoding="utf-8"))
    invalid["campaign"] = "broken"
    after.write_text(json.dumps(invalid), encoding="utf-8")
    with patch("game.combat.checkpoints.checkpoint_info") as inspect_checkpoint:
        candidates = list(iter_combat_checkpoints(after.parent.parent, validate=False))
    inspect_checkpoint.assert_not_called()
    assert candidates == [after, Path(paths["before"])]
    title = Mock(
        _continue_available=True, _continue_path=after, _continue_candidates=candidates,
    )
    TitleView._activate(title, "continue")
    restored = title._go_management.call_args.args[0]
    assert restored.combat_sessions[sid]["status"] == "pending"
    assert "Loaded campaign_before.json" in restored.event_log[-1]


@pytest.mark.parametrize('outcome', ['victory', 'defeat', 'retreat'])
def test_after_checkpoint_replays_debrief_without_reapplying_result(tmp_path, outcome):
    state, mission, session, result = scenario(tmp_path)
    result['outcome'] = outcome
    resolve_godot_result(state, mission, result, session['session_id'])
    path = Path(state.combat_sessions[session['session_id']]['checkpoints']['after'])
    restored, sid = load_combat_checkpoint(path)
    before = copy.deepcopy(restored.__dict__)
    assert resolve_godot_result(restored, mission, result, sid) is None
    assert restored.__dict__ == before
    context, survivors, units = resume_return(restored, mission, sid)
    assert context._victory == (outcome == 'victory')
    assert units[0].health == 7
    assert units[0].extraction_max_hp == result['agents'][0]['max_hp']
    original_delta = units[0].character.stress - units[0].character._pre_battle_stress
    original_injuries = list(units[0].character.injuries)
    original_level = units[0].character.stats.level
    original_hp = units[0].character.stats.max_hp
    original_points = units[0].character.pending_points
    original_talent = units[0].character.talent_points
    units[0].character.stats.level += 1
    units[0].character.stats.recalculate_hp()
    units[0].character.pending_points += 5
    units[0].character.talent_points += 1
    units[0].character.stress += 1
    units[0].character.injuries.append("Later injury")
    _, _, replayed_units = resume_return(restored, mission, sid)
    assert replayed_units[0].debrief_stress_delta == original_delta
    assert replayed_units[0].debrief_injuries == original_injuries
    assert replayed_units[0].debrief_level == original_level
    if outcome == "victory":
        promoted = replayed_units[0].promotion_character
        assert (promoted.stats.max_hp, promoted.pending_points, promoted.talent_points) == (
            original_hp, original_points, original_talent,
        )
    else:
        assert not hasattr(replayed_units[0], "promotion_character")
    assert replayed_units[0].character.stress - replayed_units[0].character._pre_battle_stress == original_delta + 1
    restored.characters.remove(units[0].character)
    _, _, replayed_units = resume_return(restored, mission, sid)
    assert replayed_units[0].debrief_kia is False
    assert units[0].external_metrics and not hasattr(units[0], '_kills')
    assert restored.available_funds == state.available_funds
    complete_return(restored, sid)
    again, _ = load_combat_checkpoint(path)
    assert resume_return(again, mission, sid) is None
    assert again.available_funds == state.available_funds


def test_reopened_debrief_keeps_starver_alert_without_restarting_countdown(tmp_path):
    from game.ui.screens.battle_debrief_view import AgentDebriefStat, build_consequence_summary_lines

    state, mission, session, result = scenario(tmp_path, enemy_theme="starver")
    result["outcome"] = "retreat"
    result["agents"][0].update(starver_infected=True, damage_taken=6)
    resolve_godot_result(state, mission, result, session["session_id"])
    path = state.combat_sessions[session["session_id"]]["checkpoints"]["after"]

    restored, sid = load_combat_checkpoint(path)
    context, _, units = resume_return(restored, mission, sid)
    agent = units[0].character
    assert agent.starver_infection_days == state.characters[0].starver_infection_days == 2
    stats = [AgentDebriefStat(name=agent.name, role=agent.role, portrait_path="")]
    lines = build_consequence_summary_lines(restored, context._victory, mission, stats)
    assert lines[:2] == ["MEDICAL ALERTS", "Vera: INCURABLE INFECTION — 2d"]
    assert resolve_godot_result(restored, mission, result, sid) is None
    assert sum(entry.startswith("Starver bite:") for entry in agent.history) == 1


def test_pending_deployment_keeps_legacy_agent_alias_after_resave(tmp_path):
    state, mission, session, result = scenario(tmp_path, armed=True)
    sid = session["session_id"]
    record = state.combat_sessions[sid]
    state.characters[0].name = " Vera "
    record["expected_agents"][0]["name"] = " Vera "
    record["equipment_snapshot"][0]["agent_name"] = " Vera "
    result["agents"][0]["name"] = " Vera "
    path = tmp_path / "legacy.json"
    state.save(str(path))

    migrated = type(state).load(str(path))
    assert migrated.characters[0].name != " Vera "
    migrated.save(str(path))
    restored = type(state).load(str(path))
    result["outcome"] = "retreat"
    resolve_godot_result(restored, mission, result, sid)
    assert restored.latest_mission_debrief["equipment_recovery"]["casualties"] == 0


def test_disk_failure_before_commit_preserves_live_campaign(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    before = copy.deepcopy(state.__dict__)
    with patch('game.combat.godot_resolution.write_campaign_checkpoint', side_effect=OSError('disk full')):
        with pytest.raises(OSError):
            resolve_godot_result(state, mission, result, session['session_id'])
    assert state.__dict__ == before
    assert not Path(state.combat_sessions[session['session_id']]['checkpoints']['after']).exists()


def test_preparation_disk_failure_restores_previous_session(tmp_path):
    state, mission, session, _ = scenario(tmp_path)
    before = copy.deepcopy(state.combat_sessions)
    with patch('game.combat.checkpoints.write_campaign_checkpoint', side_effect=OSError('disk full')):
        with pytest.raises(OSError):
            create_session(state, mission, tmp_path/'handoff.json')
    assert state.combat_sessions == before
    assert state.combat_sessions[session['session_id']]['status'] == 'pending'


def test_moved_checkpoint_rebases_communication_paths(tmp_path):
    state, mission, session, _ = scenario(tmp_path)
    original = Path(state.combat_sessions[session['session_id']]['checkpoints']['before'])
    moved = tmp_path/'moved'/'campaign_before.json'
    moved.parent.mkdir(); shutil.copyfile(original, moved)
    restored, sid = load_combat_checkpoint(moved)
    assert Path(restored.combat_sessions[sid]['session']['result_path']).parent == moved.parent
    assert Path(restored.combat_sessions[sid]['checkpoints']['after']).parent == moved.parent


def test_corrupt_latest_file_does_not_hide_previous_valid_checkpoint(tmp_path):
    state, _, session, _ = scenario(tmp_path)
    before = Path(state.combat_sessions[session['session_id']]['checkpoints']['before'])
    after = before.with_name('campaign_after.json'); after.write_text('{broken')
    assert latest_combat_checkpoint(before.parent.parent) == before
    with pytest.raises(ValueError): checkpoint_info(after)


def test_stored_result_tampering_is_not_presented_as_valid_debrief(tmp_path):
    from game.ui.screens.combat_recovery import show_loaded_campaign_return

    state, mission, session, result = scenario(tmp_path)
    resolve_godot_result(state, mission, result, session['session_id'])
    state.combat_sessions[session['session_id']]['confirmed_result']['agents'][0]['hp'] = 6
    with pytest.raises(ValueError, match='digest'):
        resume_return(state, mission, session['session_id'])
    funds = state.available_funds
    window = Mock()
    assert show_loaded_campaign_return(window, state) is False
    window.show_view.assert_not_called()
    assert state.available_funds == funds
    record = state.combat_sessions[session["session_id"]]
    assert record["status"] == "applied"
    assert record["ui_status"] == "complete"
    assert "Combat debrief unavailable" in state.event_log[-1]


def test_readiness_rejects_other_session_and_corrupt_status(tmp_path):
    from game.combat.session_protocol import atomic_json, read_session_status
    path = tmp_path/'status.json'
    valid = dict(protocol_version=2,session_id='current',mission_id='mission',ready=True,event='combat_started')
    atomic_json(path, valid)
    assert read_session_status(path, 'current', 'mission') == valid
    assert read_session_status(path, 'old', 'mission') is None
    assert read_session_status(path, 'current', 'other') is None
    valid['ready'] = 1; atomic_json(path, valid)
    assert read_session_status(path, 'current', 'mission') is None
    path.write_text('{broken')
    assert read_session_status(path, 'current', 'mission') is None


def test_native_command_can_start_borderless_at_existing_viewport(tmp_path):
    from game.combat.godot_bridge import build_godot_combat_command
    cmd = build_godot_combat_command(tmp_path/'handoff.json', executable='godot', window_rect=(-1600,80,1920,1080))
    assert cmd[cmd.index('--position')+1] == '-1600,80'
    assert cmd[cmd.index('--resolution')+1] == '1920x1080'
    assert '--borderless' in cmd
    assert cmd.index('--resolution') < cmd.index('--')
    with pytest.raises(ValueError):
        build_godot_combat_command(tmp_path/'handoff.json', executable='godot', window_rect=(0,0,0,720))


def test_corrupt_result_is_reported_without_campaign_mutation(tmp_path):
    from game.combat.godot_bridge import GodotCombatLaunchResult
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView
    state, mission, session, _ = scenario(tmp_path)
    path = Path(session['result_path']); path.write_text('{broken')
    launch = GodotCombatLaunchResult(path.parent/'handoff.json', [], True, '', session_id=session['session_id'],result_path=path)
    view = GodotCombatHandoffView(state, mission, launch, window=Mock())
    before = state.available_funds
    view.on_update(.1)
    assert view._launch_failed and 'Combat report unreadable' in view._status
    assert state.available_funds == before
    assert state.combat_sessions[session['session_id']]['status'] == 'pending'


def test_result_read_retries_transient_windows_lock(tmp_path):
    from game.combat.godot_bridge import GodotCombatLaunchResult
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView

    state, mission, session, result = scenario(tmp_path)
    path = Path(session["result_path"])
    path.write_text(json.dumps(result), encoding="utf-8")
    launch = GodotCombatLaunchResult(path.parent / "handoff.json", [], True, "",
                                    session_id=session["session_id"], result_path=path)
    view = GodotCombatHandoffView(state, mission, launch, window=Mock())
    with patch.object(Path, "read_text", side_effect=PermissionError("sharing violation")), \
            patch.object(view, "_apply_combat_result") as apply:
        view.on_update(.1)
        assert not view._launch_failed
        apply.assert_not_called()
    with patch.object(view, "_apply_combat_result") as apply:
        view.on_update(.1)
        apply.assert_called_once_with(result)


@pytest.mark.parametrize("phase", ["prepared", "confirmed"])
def test_interrupted_combat_opens_debrief_automatically(tmp_path, phase):
    from unittest.mock import Mock, patch
    from game.combat.godot_bridge import GodotCombatLaunchResult
    from game.combat.session_protocol import atomic_json
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView

    state, mission, session, result = scenario(tmp_path)
    result.update(outcome="retreat", phase=phase)
    path = Path(session["prepared_path" if phase == "prepared" else "result_path"])
    atomic_json(path, result)
    launch = GodotCombatLaunchResult(path.parent/"handoff.json", [], False, "",
        session_id=session["session_id"], result_path=Path(session["result_path"]))
    view = GodotCombatHandoffView(state, mission, launch, window=Mock())
    with patch("game.ui.screens.mission_return.show_mission_debrief") as show:
        view.on_update(.1)
        assert state.combat_sessions[session["session_id"]]["status"] == "applied"
        view.on_update(.1)
        view.on_update(.1)
        show.assert_called_once()
    assert state.latest_mission_debrief["mission_outcome"] == "retreat"

def test_reopened_debrief_preserves_complication_and_medical_support(tmp_path):
    from game.consequences import Consequence
    from game.mission_templates import MissionComplication
    from game.ui.screens.battle_debrief_view import build_battle_debrief_summary, build_consequence_summary_lines
    from game.ui.screens.mission_return import show_mission_debrief

    state, mission, session, result = scenario(tmp_path)
    state.district.stability = 99
    state.get_faction("Chrome Jackals").hostility_to_player = 99
    mission.failure_consequences = [
        Consequence(affected_district=state.district.name, mechanical_effects={"stability": 5}),
    ]
    complication = MissionComplication(
        key="relay_trace", name="Relay Trace", trigger_text="The relay exposes the withdrawal.",
        risk_threshold=1,
        consequence=Consequence(
            affected_faction="Chrome Jackals", mechanical_effects={"faction_hostility": 3},
        ),
    )
    mission.possible_complications = [complication]
    state.characters[0].recovery_turns = 3
    result["outcome"] = "retreat"
    result["agents"][0]["ally_hp_restored"] = 2
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None
    hostility = state.get_faction("Chrome Jackals").hostility_to_player
    path = state.combat_sessions[session["session_id"]]["checkpoints"]["after"]

    restored, sid = load_combat_checkpoint(path)
    recorded_recovery = restored.characters[0].recovery_turns
    assert recorded_recovery > 0
    restored.characters[0].recovery_turns = 0
    context, survivors, units = resume_return(restored, mission, sid)
    assert context.triggered_complication.key == complication.key
    assert units[0]._ally_hp_restored == 2
    context.window = Mock()
    with patch("game.ui.screens.battle_debrief_view.BattleDebriefView") as view:
        show_mission_debrief(context, False, survivors, units)
    agent_stats = view.call_args.args[3]
    summary = build_battle_debrief_summary(restored, False, mission, agent_stats)
    assert summary["agent_rows"][0]["ally_hp_restored"] == 2
    assert summary["agent_rows"][0]["status"] == "RECOVERY"
    assert summary["agent_rows"][0]["recovery_days"] == recorded_recovery
    assert restored.latest_mission_debrief["district_return"]["changes"]["stability"] == state.district.stability - 99
    assert "Stability +5" not in " ".join(summary["district_changes"])
    lines = build_consequence_summary_lines(restored, False, mission, [], context.triggered_complication)
    assert "Chrome Jackals: Hostility +1" in lines
    assert complication.trigger_text in lines
    assert resolve_godot_result(restored, mission, result, sid) is None
    assert restored.get_faction("Chrome Jackals").hostility_to_player == hostility


def test_reopened_victory_credits_objective_before_promotion_and_squad_return(tmp_path):
    from game.ui.screens.agent_promotion_view import AgentPromotionView
    from game.ui.screens.mission_return import show_mission_debrief

    state, mission, session, result = scenario(tmp_path, objective_type="civilian_rescue")
    result.update(objective_progress=3, objective_completed=True)
    result["agents"][0]["objective_contribution"] = 3
    sid = session["session_id"]
    resolve_godot_result(state, mission, result, sid)
    restored, _ = load_combat_checkpoint(state.combat_sessions[sid]["checkpoints"]["after"])
    restored.latest_mission_debrief = {"mission_outcome": "retreat"}
    context, survivors, units = resume_return(restored, mission, sid)
    context.window = Mock()
    context.on_return_complete = lambda: complete_return(restored, sid)

    with (
        patch("game.ui.screens.battle_debrief_view.BattleDebriefView") as debrief,
        patch("game.ui.screens.agent_promotion_view.AgentPromotionView") as promotion,
        patch("game.ui.screens.management_screen.ManagementView") as management,
    ):
        show_mission_debrief(context, True, survivors, units)
        assert debrief.call_args.args[3][0].objective_contribution == 3
        report = debrief.call_args.kwargs["mission_report"]
        assert report["mission_outcome"] == "victory"
        assert report["civilian_rescue"] == {"rescued": 3, "total": 3}
        assert restored.latest_mission_debrief["mission_outcome"] == "retreat"
        assert debrief.return_value.after_debrief() is True
        assert restored.combat_sessions[sid]["ui_status"] == "pending"
        _, promotions, next_view = promotion.call_args.args
        assert [(record.old_level, record.new_level) for record in promotions] == [(1, 2)]
        assert next_view is management.return_value
        assert next_view.active_tab == "squad"

    advance = Mock(_index=0, promotions=promotions, next_view=next_view, window=context.window)
    advance.on_complete = promotion.call_args.kwargs["on_complete"]
    with patch("game.audio.SoundManager"):
        AgentPromotionView._advance(advance)
    context.window.show_view.assert_called_with(next_view)
    assert resume_return(restored, mission, sid) is None


@pytest.mark.parametrize("from_base", [False, True])
def test_continue_keeps_final_debrief_before_completed_epilogue(tmp_path, from_base):
    from game.ui.screens.management_screen import ManagementView
    from game.ui.screens.title_screen import TitleView

    state, mission, session, result = scenario(tmp_path, mission_id="sm_act5_seven_minutes")
    state.campaign.current_act = 5
    state.campaign.act_progress = state.campaign.missions_required - 1
    sid = session["session_id"]
    resolve_godot_result(state, mission, result, sid)
    path = state.combat_sessions[sid]["checkpoints"]["after"]
    restored, _ = load_combat_checkpoint(path)
    assert restored.campaign.ending is not None
    title = Mock()

    def load(campaign):
        if from_base:
            with patch("game.ui.screens.management_screen.SaveSystem") as saves:
                saves.load_game.return_value = campaign, Mock(ok=True)
                ManagementView._do_load(title)
        else:
            TitleView._go_management(title, campaign)

    with (
        patch("game.ui.screens.mission_return.show_mission_debrief") as debrief,
        patch("game.ui.screens.campaign_ending_view.CampaignEndingView") as ending,
    ):
        load(restored)
        debrief.assert_called_once()
        ending.assert_not_called()
        context = debrief.call_args.args[0]
        context.on_return_complete()

        completed, _ = load_combat_checkpoint(path)
        load(completed)
        debrief.assert_called_once()
        ending.assert_called_once_with(completed)
        title.window.show_view.assert_called_once_with(ending.return_value)


def test_reopened_story_debrief_announces_the_act_it_unlocked(tmp_path):
    from game.campaign.intel_fragments import get_fragment
    from game.ui.screens.battle_debrief_view import build_consequence_summary_lines

    state, mission, session, result = scenario(tmp_path, mission_id="sm_act4_two_voices")
    state.campaign.current_act = 4
    state.campaign.act_progress = state.campaign.missions_required - 1
    state.campaign.discovered_intel.append("act4_novatek_hybrids")
    sid = session["session_id"]
    resolve_godot_result(state, mission, result, sid)
    restored, _ = load_combat_checkpoint(state.combat_sessions[sid]["checkpoints"]["after"])
    context, _, _ = resume_return(restored, mission, sid)
    at_return = context.mission_report["campaign_at_return"]
    assert at_return["act"] == restored.campaign.current_act == 5
    restored.campaign.world.hungry_tide_progress = at_return["hungry_tide"] + 1
    lines = build_consequence_summary_lines(
        restored, True, mission, [], mission_report=context.mission_report
    )
    assert "Act 5 begins: The Seven" in lines
    assert "CAMPAIGN AT RETURN" in lines
    assert f"Hungry Tide {at_return['hungry_tide']}%" in lines
    assert context.mission_report["intel_discovered"] == ["act4_hungry_thinks", "act4_ai_factions"]
    assert get_fragment("act4_ai_factions").title in lines
    assert get_fragment("act4_novatek_hybrids").title not in lines
    assert restored.campaign.current_act == 5
