"""Actual campaign consequences, shadow rollback, session validation and replay."""
import copy,json
from pathlib import Path
from unittest.mock import patch
import pytest
from game.character import Character
from game.gamestate import GameState
from game.mission_templates import MissionTemplate
from game.combat.godot_bridge import write_godot_combat_handoff
from game.combat.session_protocol import create_session,validate_result
from game.combat.godot_resolution import resolve_godot_result
from game.management.funds import calculate_mission_fund_reward


def test_containment_defeat_reason_reaches_campaign_debrief(tmp_path):
    from game.ui.screens.battle_debrief_view import build_battle_debrief_summary

    state, mission, session, result = scenario(tmp_path)
    result["failure_reason"] = "containment_breach"
    with pytest.raises(ValueError, match="Invalid tactical failure reason"):
        resolve_godot_result(state, mission, result, session["session_id"])

    result["outcome"] = "defeat"
    resolve_godot_result(state, mission, result, session["session_id"])
    external = state.latest_mission_debrief["external_combat"]
    assert external["failure_reason"] == "containment_breach"
    summary = build_battle_debrief_summary(state, False, mission, [])
    assert summary["failure_detail"] == "A hostile crossed the containment line."


def test_debrief_distinguishes_traumatized_extraction_from_capture(tmp_path):
    for outcome in ("traumatized but extracted", "captured"):
        state, mission, session, result = scenario(tmp_path / outcome)
        result["outcome"] = "defeat"
        result["agents"][0]["hp"] = 0
        with patch("game.battle_outcomes.random.choice", return_value=outcome):
            resolve_godot_result(state, mission, result, session["session_id"])
        links = state.latest_mission_debrief["rpg_links"]
        assert any(line.startswith("Stress: Vera") for line in links) == (
            outcome == "traumatized but extracted"
        )


def test_result_published_during_exit_poll_is_read_next_tick(tmp_path):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView

    result_path = tmp_path / "result.json"
    payload = {"outcome": "victory"}

    def publish_then_exit():
        result_path.write_text(json.dumps(payload), encoding="utf-8")
        return 0

    view = GodotCombatHandoffView.__new__(GodotCombatHandoffView)
    view._result_applied = False
    view._launch_failed = False
    view.game_state = SimpleNamespace(combat_sessions={})
    view.launch_result = SimpleNamespace(
        result_path=result_path, process=SimpleNamespace(poll=publish_then_exit)
    )
    view._apply_combat_result = Mock()
    view._cleanup_godot = Mock()

    with patch("game.combat.godot_bridge.read_godot_combat_result", return_value=payload) as read:
        view.on_update(0.1)
        read.assert_not_called()
        assert not view._launch_failed
        view._cleanup_godot.assert_not_called()
        view.on_update(0.1)
        read.assert_called_once_with(result_path, raise_io_errors=True)
        view._apply_combat_result.assert_called_once_with(payload)


def test_real_mission_driver_cannot_force_terminal_state():
    source = Path("godot/combat_missions_ui/tests/unified_real_mission_flow.gd").read_text(encoding="utf-8")
    forbidden = (
        "scene._end_combat(",
        "scene._complete_mission(",
        "scene.objective_completed =",
        "scene.objective_completed=",
        "scene._results.show_results(",
    )
    assert not any(token in source for token in forbidden)
    assert "scene._move_active_unit_to(destination)" in source
    assert "scene._on_cell_clicked(objective_cell)" in source
    assert "scene._resolve_enemy_turn()" in source


def test_godot_retreat_is_visible_confirmed_and_uses_normal_result_path():
    scene = Path("godot/combat_missions_ui/scripts/combat_mission_ui.gd").read_text(encoding="utf-8")
    hud = Path("godot/combat_missions_ui/scripts/hud_controller.gd").read_text(encoding="utf-8")
    visual = Path("godot/combat_missions_ui/scripts/visual_hud.gd").read_text(encoding="utf-8")
    assert '["RETREAT", "NEXT", "END TURN"]' in hud
    assert "RETREAT [R]" in visual
    assert 'if action_name == "RETREAT":' in scene
    assert "if pending_retreat_confirmation:" in scene
    assert '_end_combat("retreat")' in scene


def scenario(tmp_path, fund_reward=0, objective_type="extract", mission_id="unified_test", *, armed=False, enemy_theme="generic"):
    agent=Character('Vera',role='sniper')
    if armed:
        from game.management.equipment import equip_starter_loadout

        equip_starter_loadout(agent.loadout, agent.role)
    state=GameState(characters=[agent],selected_agent_names=['Vera'])
    mission=MissionTemplate(id=mission_id,title='Unified test',objective_text='Extract',target_faction='Corp 37',district='Chrome',district_pressure={},starting_enemy_count=3,risk_level=2,objective_type=objective_type,fund_reward=fund_reward,enemy_theme=enemy_theme)
    state.active_mission=mission
    path=write_godot_combat_handoff(state,mission,handoff_path=tmp_path/'handoff.json')
    path,session=create_session(state,mission,path)
    result=dict(protocol_version=2,session_id=session['session_id'],mission_id=mission.id,phase='confirmed',outcome='victory',turn_reached=4,initial_enemy_count=3,enemies_killed=1,agents=[dict(name='Vera',hp=7,max_hp=agent.stats.max_hp,stress=8)],support=[])
    return state,mission,session,result


def test_piloted_armor_replaces_foot_agent_and_awards_pilot_xp(tmp_path):
    from game.management.spec_ops_assets import default_spec_ops_assets

    state, mission, _, result = scenario(tmp_path / "initial")
    pilot = state.characters[0]
    pilot.stats.level = 2
    original_hp = pilot.stats.hp
    suit = default_spec_ops_assets()[2]
    suit.pilot_agent_name = pilot.name
    state.spec_ops_assets = [suit]
    state.selected_asset_ids = [suit.id]
    path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "handoff.json")
    path, session = create_session(state, mission, path)
    sid = session["session_id"]
    record = state.combat_sessions[sid]
    assert record["expected_agents"] == []
    assert record["expected_support"][0]["pilot_agent_name"] == pilot.name
    assert [row["agent_name"] for row in record["equipment_snapshot"]] == [pilot.name]
    hull_hp = suit.combat_stats().max_hp
    result.update(session_id=sid, agents=[], support=[dict(id=suit.id, hp=hull_hp - 2, max_hp=hull_hp)])

    _, survivors, units = resolve_godot_result(state, mission, result, sid)
    assert len(units) == 1 and units[0].spec_ops_asset.id == suit.id
    assert [agent.name for agent in survivors] == [pilot.name]
    assert survivors[0]._mission_xp_gained > 0
    assert survivors[0].stats.hp == original_hp


@pytest.mark.parametrize("rescued", [0, 1])
def test_rescue_progress_survives_retreat_and_credits_real_contributors(tmp_path, rescued):
    from game.combat.return_snapshot import resume_return
    from game.ui.screens.battle_debrief_view import build_battle_debrief_summary

    state, mission, session, result = scenario(tmp_path, objective_type="civilian_rescue")
    result.update(outcome="retreat", objective_progress=rescued, objective_completed=False)
    result["agents"][0]["objective_contribution"] = rescued
    resolve_godot_result(state, mission, result, session["session_id"])
    line = f"{rescued}/3 civilian groups rescued"
    assert state.latest_mission_debrief["civilian_rescue"] == {"rescued": rescued, "total": 3}
    assert build_battle_debrief_summary(state, False, mission, [])["objective_result"] == line
    assert sum(line in event for event in state.event_log) == 1
    assert ("civilian_shield" in state.characters[0].reputation) == bool(rescued)
    _, _, restored_units = resume_return(state, mission, session["session_id"])
    assert restored_units[0]._objective_contribution == rescued
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    assert sum(line in event for event in state.event_log) == 1


def test_final_mission_epilogue_includes_its_own_reputation_award(tmp_path):
    state, mission, session, result = scenario(tmp_path, mission_id="sm_act5_seven_minutes")
    state.campaign.current_act = 5
    state.campaign.act_progress = state.campaign.missions_required - 1
    result["agents"][0]["objective_contribution"] = 2

    resolve_godot_result(state, mission, result, session["session_id"])

    ending = state.campaign.ending
    assert ending is not None
    assert any('Vera "Keymaker"' in line and "Objective Specialist" in line for line in ending.agent_epilogues)
    assert sum(event.startswith("[FINALE]") for event in state.event_log) == 1
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    assert state.campaign.ending is ending


def test_victory_uses_common_campaign_rules_and_does_not_trust_engine_rewards(tmp_path):
    state,mission,session,result=scenario(tmp_path, fund_reward=120)
    before=state.available_funds
    context,survivors,units=resolve_godot_result(state,mission,result,session['session_id'])
    assert state.characters[0].stats.max_hp-state.characters[0].stats.hp==4
    assert state.characters[0].stats.level==2 and state.characters[0].stats.xp==50
    assert state.characters[0]._mission_xp_gained==150  # Existing promotion/healing policy.
    assert state.strategic_resources['credits']>=26
    assert state.available_funds>=before
    assert state.active_mission is None
    assert state.latest_mission_debrief['campaign_rewards']['resources']['credits']==26
    rewards = state.latest_mission_debrief['campaign_rewards']
    assert rewards['mission_payout'] == calculate_mission_fund_reward(mission, True)
    assert rewards['mission_payout'] == sum(
        tx.amount for tx in state.funds.transaction_history if tx.source == 'mission_reward'
    )
    assert state.latest_mission_debrief and state.latest_agent_aftermath
    assert not hasattr(units[0],'_kills') and not hasattr(units[0],'_damage_taken')
    assert state.combat_sessions[session['session_id']]['status']=='applied'


def test_godot_objective_actions_create_one_named_memory_and_reputation(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    result['agents'][0]['objective_contribution'] = 2
    resolve_godot_result(state, mission, result, session['session_id'])
    character = state.characters[0]
    moments = state.latest_mission_debrief['tactical_moments']
    assert moments == [{
        'kind': 'objective_specialist',
        'agent_name': 'Vera',
        'text': 'Vera: Unified test: completed 2 decisive objective actions.',
    }]
    assert character.history.count('Unified test: completed 2 decisive objective actions.') == 1
    assert 'objective_specialist' in character.reputation
    assert character.nickname == 'Keymaker'
    save = tmp_path / 'objective-memory.json'
    state.save(str(save))
    restored = GameState.load(str(save))
    before = copy.deepcopy(restored.__dict__)
    assert resolve_godot_result(restored, mission, result, session['session_id']) is None
    assert restored.__dict__ == before


def test_godot_damage_total_creates_one_survivor_memory_after_replay(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    result['agents'][0]['damage_taken'] = 12
    resolve_godot_result(state, mission, result, session['session_id'])
    character = state.characters[0]
    moments = state.latest_mission_debrief['tactical_moments']
    assert moments == [{
        'kind': 'under_fire',
        'agent_name': 'Vera',
        'text': 'Vera: Unified test: stayed in the fight after taking 12 damage.',
    }]
    assert character.history.count(
        'Unified test: stayed in the fight after taking 12 damage.'
    ) == 1
    save = tmp_path / 'under-fire-memory.json'
    state.save(str(save))
    restored = GameState.load(str(save))
    before = copy.deepcopy(restored.__dict__)
    assert resolve_godot_result(restored, mission, result, session['session_id']) is None
    assert restored.__dict__ == before


def test_result_rejects_negative_objective_contribution(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    result['agents'][0]['objective_contribution'] = -1
    with pytest.raises(ValueError, match='objective_contribution'):
        validate_result(result, state.combat_sessions[session['session_id']], session['session_id'])


def test_result_validates_objective_progress_against_a_known_total(tmp_path):
    state, _, session, result = scenario(tmp_path)
    session_id = session["session_id"]
    record = state.combat_sessions[session_id]
    result.update(outcome="retreat", objective_completed=False, objective_progress=2)
    validate_result(result, record, session_id)
    result["objective_total"] = 4
    validate_result(result, record, session_id)
    result["objective_total"] = 1
    with pytest.raises(ValueError, match="Objective progress cannot exceed its total"):
        validate_result(result, record, session_id)


@pytest.mark.parametrize('outcome',['defeat','retreat'])
def test_non_victory_keeps_failure_policy_without_synthetic_xp(tmp_path,outcome):
    state,mission,session,result=scenario(tmp_path);result['outcome']=outcome
    before = state.available_funds
    resolve_godot_result(state,mission,result,session['session_id'])
    assert state.characters[0].stats.xp==0
    assert state.active_mission is None and state.latest_mission_debrief
    decision = state.latest_mission_debrief['decision_key']
    assert ('ordered a withdrawal' in decision) == (outcome == 'retreat')
    rewards = state.latest_mission_debrief['campaign_rewards']
    assert rewards['mission_payout'] == 0
    assert rewards['net_funds_change'] == state.available_funds - before


@pytest.mark.parametrize('mutation',[
    lambda r:r.update(session_id='wrong'),lambda r:r.update(mission_id='wrong'),
    lambda r:r.update(phase='prepared'),lambda r:r.update(outcome='unknown'),
    lambda r:r.update(funds_earned=999999),lambda r:r.update(agents=[]),
    lambda r:r['agents'][0].update(hp=-1),lambda r:r['agents'][0].update(name='nondeployed'),
    lambda r:r['agents'][0].update(max_hp=999),lambda r:r.update(enemies_killed=5),
    lambda r:r.update(turn_reached=True),lambda r:r.update(music_playback={'position':float('nan')}),
])
def test_invalid_result_never_mutates_campaign(tmp_path,mutation):
    state,mission,session,result=scenario(tmp_path);before=copy.deepcopy(state.__dict__);mutation(result)
    with pytest.raises(ValueError):resolve_godot_result(state,mission,result,session['session_id'])
    assert state.__dict__==before


def test_resolution_failure_rolls_back_all_campaign_changes(tmp_path):
    state,mission,session,result=scenario(tmp_path);before=copy.deepcopy(state.__dict__)
    with patch('game.combat.godot_resolution.resolve_mission_outcome',side_effect=RuntimeError('fail after rewards')):
        with pytest.raises(RuntimeError):resolve_godot_result(state,mission,result,session['session_id'])
    assert state.__dict__==before


def test_replay_after_save_reload_and_changed_music_bookmark_cannot_duplicate_rewards(tmp_path):
    state,mission,session,result=scenario(tmp_path)
    resolve_godot_result(state,mission,result,session['session_id'])
    save=tmp_path/'campaign.json';state.save(str(save));restored=GameState.load(str(save));before=copy.deepcopy(restored.__dict__)
    result['music_playback']={'position':50,'path':'music'}
    assert resolve_godot_result(restored,mission,result,session['session_id']) is None
    assert restored.__dict__==before
    result['agents'][0]['hp']=6
    with pytest.raises(ValueError):resolve_godot_result(restored,mission,result,session['session_id'])
    assert restored.__dict__==before


def test_new_session_supersedes_old_pending_session_and_has_isolated_paths(tmp_path):
    state,mission,session,result=scenario(tmp_path)
    _,other=create_session(state,mission,tmp_path/'handoff.json')
    assert session['result_path']!=other['result_path']
    assert state.combat_sessions[session['session_id']]['status']=='superseded'
    with pytest.raises(ValueError):resolve_godot_result(state,mission,result,session['session_id'])


def test_downed_outcomes_reuse_campaign_injury_system(tmp_path):
    state,mission,session,result=scenario(tmp_path);result['agents'][0]['hp']=0
    with patch('game.battle_outcomes.random.choice',return_value='critically injured'):
        context,survivors,units=resolve_godot_result(state,mission,result,session['session_id'])
    assert len(state.characters)==1 and state.characters[0].stats.hp>0
    assert 'Critical battle trauma' in state.characters[0].injuries
    assert not survivors


def test_last_stand_memory_is_validated_saved_and_applied_once(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    session_id = session["session_id"]
    result["agents"][0]["last_stand_hp"] = result["agents"][0]["max_hp"]
    with pytest.raises(ValueError, match="last_stand_hp"):
        resolve_godot_result(state, mission, result, session_id)
    result["agents"][0]["last_stand_hp"] = 1
    assert resolve_godot_result(state, mission, result, session_id) is not None
    path = tmp_path / "campaign.json"
    state.save(str(path))
    loaded = GameState.load(str(path))
    assert resolve_godot_result(loaded, mission, result, session_id) is None
    assert sum("held on at 1 HP" in line for line in loaded.characters[0].history) == 1
    assert loaded.latest_mission_debrief["tactical_moments"][0]["kind"] == "last_stand"


def test_native_godot_exports_last_stand_for_campaign_debrief(tmp_path):
    import subprocess
    from game.combat.godot_bridge import find_godot_executable

    godot = find_godot_executable()
    if not godot:
        pytest.skip("Godot unavailable")
    state, mission, session, _ = scenario(tmp_path)
    result_path = Path(session["result_path"])
    project = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    proc = subprocess.run([
        godot, "--headless", "--audio-driver", "Dummy", "--path", str(project),
        "--script", "res://tests/last_stand_regression.gd", "--",
        "--handoff", str(result_path.with_name("handoff.json")),
    ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=25)
    assert proc.returncode == 0 and "GODOT_LAST_STAND_CHECKS_PASSED" in proc.stdout, proc.stdout + proc.stderr
    result = json.loads(result_path.read_text(encoding="utf-8"))
    assert result["agents"][0]["last_stand_hp"] == 1
    agent = result["agents"][0]
    assert (agent["kills"], agent["damage_dealt"], agent["damage_taken"]) == (2, 2, 3)
    resolved = resolve_godot_result(state, mission, result, session["session_id"])
    assert resolved is not None
    unit = resolved[2][0]
    assert (unit._kills, unit._damage_dealt, unit._damage_taken) == (2, 2, 3)
    assert unit._actions_used == agent["actions_used"] > 0
    assert state.latest_mission_debrief["tactical_moments"][0]["agent_name"] == "Vera"


@pytest.mark.parametrize(("contract", "outcome"), [
    ("clinic_breach", "victory"), ("clinic_breach", "defeat"),
    ("shelter_perimeter", "victory"), ("samurai_intercept", "victory"), ("sabotage", "victory"),
    ("shelter_hostages", "victory"), ("shelter_hostages", "retreat"),
    ("mutant_signal", "victory"), ("mutant_signal", "retreat"),
])
def test_native_regional_outcome_is_applied_once_after_save_reload(tmp_path, contract, outcome):
    import subprocess
    from game.combat.godot_bridge import find_godot_executable
    from game.mission_generation import _regional_missions

    godot = find_godot_executable()
    if not godot:
        pytest.skip("Godot unavailable")
    agent = Character("Vera", role="sniper")
    if contract in {"shelter_hostages", "mutant_signal"}:
        # Isolate staged objective export from the survival of a lone test agent.
        agent.stats.hp = agent.stats.max_hp = 100
    state = GameState(characters=[agent], selected_agent_names=["Vera"])
    if contract == "sabotage":
        from game.mission_templates import create_mission_templates

        mission = next(m for m in create_mission_templates("Chrome Warrens") if m.id == contract)
    else:
        mission = next(m for m in _regional_missions("Chrome Warrens") if m.id == contract)
    state.active_mission = mission
    handoff = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "handoff.json")
    handoff, session = create_session(state, mission, handoff)
    project = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    proc = subprocess.run([
        godot, "--headless", "--quit-after", "600", "--audio-driver", "Dummy", "--path", str(project),
        "--script", "res://tests/containment_outcome_regression.gd", "--",
        "--handoff", str(handoff), "--qa-outcome", outcome, "--qa-objective", mission.objective_type,
    ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    output = proc.stdout + proc.stderr
    assert proc.returncode == 0 and "SCRIPT ERROR" not in output, output
    assert f"REGIONAL_NATIVE_OUTCOME_PASSED objective={mission.objective_type} outcome={outcome}" in output, output
    if mission.objective_type == "defend":
        assert "DEFENSE_REACTION_CHECK_PASSED" in output, output
    if contract == "sabotage":
        assert "SABOTAGE_COUNTERPUSH_CHECK_PASSED" in output, output
    result = json.loads(Path(session["result_path"]).read_text(encoding="utf-8"))
    assert result["outcome"] == outcome
    assert result["objective_completed"] is (outcome == "victory")
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None
    if mission.objective_type in {"civilian_rescue", "recon_scan"}:
        progress = 3 if outcome == "victory" else 1
        assert f"REGIONAL_PHASES_CHECK_PASSED progress={progress}" in output
        assert result["objective_progress"] == progress
        assert result["agents"][0]["objective_contribution"] == progress
        field = "rescued" if mission.objective_type == "civilian_rescue" else "scanned"
        assert state.latest_mission_debrief[mission.objective_type] == {field: progress, "total": 3}
    save = tmp_path / "campaign.json"
    state.save(str(save))
    restored = GameState.load(str(save))
    before = copy.deepcopy(restored.__dict__)
    assert resolve_godot_result(restored, mission, result, session["session_id"]) is None
    assert restored.__dict__ == before


def test_confirmed_death_uses_the_existing_roster_removal_rule(tmp_path):
    state,mission,session,result=scenario(tmp_path);result['agents'][0]['hp']=0
    with patch('game.battle_outcomes.random.choice',return_value='killed'):
        _,survivors,units=resolve_godot_result(state,mission,result,session['session_id'])
    assert state.characters==[] and state.selected_agent_names==[] and survivors==[]
    assert units[0].character.name=='Vera'
    assert state.latest_mission_debrief["tactical_moments"][0]["kind"] == "downed"


def test_godot_downed_agent_and_witness_remember_a_survived_injury(tmp_path):
    state, mission, _, result = scenario(tmp_path)
    witness = Character("Rook", relationships={"Vera": 5})
    state.characters.append(witness)
    state.selected_agent_names.append(witness.name)
    path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "two-agents.json")
    _, session = create_session(state, mission, path)
    result["session_id"] = session["session_id"]
    result["agents"][0]["hp"] = 0
    result["agents"].append(dict(name="Rook", hp=witness.stats.hp, max_hp=witness.stats.max_hp))
    with patch("game.battle_outcomes.random.choice", return_value="critically injured"):
        resolve_godot_result(state, mission, result, session["session_id"])
    recovered, observer = state.characters
    assert recovered.stats.hp > 0
    assert any("Vera was downed during" in line for line in recovered.history)
    assert any("saw Vera go down under fire" in line for line in observer.history)
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    assert sum("saw Vera go down under fire" in line for line in observer.history) == 1


def test_real_support_damage_updates_maintenance_once(tmp_path):
    from game.management.spec_ops_assets import CombatRobot,ArmorRating
    state,mission,_,_=scenario(tmp_path)
    robot=CombatRobot(id='drone',name='Drone',armor=ArmorRating(),hardpoints=[],missile_capacity=2)
    state.spec_ops_assets=[robot];state.selected_asset_ids=['drone']
    path=write_godot_combat_handoff(state,mission,handoff_path=tmp_path/'support-handoff.json')
    _,session=create_session(state,mission,path);record=state.combat_sessions[session['session_id']]
    maximum=record['expected_support'][0]['max_hp']
    result=dict(protocol_version=2,session_id=session['session_id'],mission_id=mission.id,phase='confirmed',outcome='retreat',turn_reached=2,initial_enemy_count=3,enemies_killed=0,agents=[dict(name='Vera',hp=7,max_hp=11)],support=[dict(id='drone',name='Drone',hp=0,max_hp=maximum,missiles_remaining=3)])
    with pytest.raises(ValueError, match="missiles_remaining"):
        resolve_godot_result(state,mission,result,session['session_id'])
    result['support'][0]['missiles_remaining'] = 1
    resolve_godot_result(state,mission,result,session['session_id'])
    integrity=state.spec_ops_assets[0].maintenance.integrity
    assert state.spec_ops_assets[0].missile_capacity == 1
    assert integrity==0 and state.latest_spec_ops_outcomes[0]['damage']==100
    assert resolve_godot_result(state,mission,result,session['session_id']) is None
    assert state.spec_ops_assets[0].maintenance.integrity==integrity
    assert state.spec_ops_assets[0].missile_capacity == 1


def test_reinforcement_count_is_bounded_by_actual_spawned_total(tmp_path):
    state,mission,session,result=scenario(tmp_path)
    result['enemies_spawned_total']=5;result['enemies_killed']=4
    validate_result(result,state.combat_sessions[session['session_id']],session['session_id'])
    result['enemies_killed']=6
    with pytest.raises(ValueError):validate_result(result,state.combat_sessions[session['session_id']],session['session_id'])


def test_ack_io_failure_does_not_claim_campaign_rollback_or_apply_twice(tmp_path):
    from types import SimpleNamespace
    from unittest.mock import Mock
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView
    state,mission,session,result=scenario(tmp_path)
    bridge=GodotCombatHandoffView.__new__(GodotCombatHandoffView)
    bridge.game_state=state;bridge.mission=mission;bridge.launch_result=SimpleNamespace(session_id=session['session_id'])
    bridge._cleanup_godot=Mock();bridge._return_to_management=Mock()
    with patch('game.combat.session_protocol.atomic_json',side_effect=OSError('disk unavailable')):
        bridge._apply_combat_result(result)
        before=copy.deepcopy(state.__dict__)
        assert 'Result applied' in bridge._status and bridge._result_applied
        bridge._cleanup_godot.assert_not_called()
        bridge._apply_combat_result(result)
    assert state.__dict__==before


def test_manual_fallback_invalidates_the_pending_session(tmp_path):
    from types import SimpleNamespace
    from game.ui.screens.godot_combat_handoff_view import GodotCombatHandoffView
    state,mission,session,result=scenario(tmp_path)
    bridge=GodotCombatHandoffView.__new__(GodotCombatHandoffView)
    bridge.game_state=state;bridge.launch_result=SimpleNamespace(session_id=session['session_id'])
    bridge._abandon_session()
    assert state.combat_sessions[session['session_id']]['status']=='abandoned'
    with pytest.raises(ValueError):resolve_godot_result(state,mission,result,session['session_id'])


@pytest.mark.parametrize('label', ['Vera', '  Vera  '])
def test_recover_retreat_with_original_or_legacy_display_name(tmp_path, label):
    from game.combat.checkpoints import load_combat_checkpoint
    agent = Character('  Vera  ', role='sniper')
    state = GameState(characters=[agent], selected_agent_names=[agent.name])
    _, mission, _, result = scenario(tmp_path)
    path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path/'legacy.json')
    _, session = create_session(state, mission, path)
    sid = session['session_id']
    saved, _ = load_combat_checkpoint(state.combat_sessions[sid]['checkpoints']['before'])
    result.update(session_id=sid, outcome='retreat')
    result['agents'][0]['name'] = label
    resolve_godot_result(saved, mission, result, sid)
    assert saved.characters[0].name == 'Vera'
    assert saved.characters[0].stats.hp == 7
    assert resolve_godot_result(saved, mission, result, sid) is None


def test_godot_starver_bite_uses_persistent_campaign_infection(tmp_path):
    from game.starver_infection import INCUBATION_DAYS, TRANSMISSION_CHANCE

    state, mission, session, result = scenario(tmp_path, enemy_theme="starver")
    payload = json.loads((tmp_path / "handoff.json").read_text(encoding="utf-8"))
    assert payload["mission"]["starver_bite_chance"] == TRANSMISSION_CHANCE
    row = result["agents"][0]
    row["starver_infected"] = True
    with pytest.raises(ValueError, match="damaged deployed agent"):
        resolve_godot_result(state, mission, result, session["session_id"])
    row["damage_taken"] = 3
    resolve_godot_result(state, mission, result, session["session_id"])
    agent = state.characters[0]
    assert agent.starver_infection_days == INCUBATION_DAYS - mission.duration_days
    from game.ui.screens.battle_debrief_view import AgentDebriefStat, build_consequence_summary_lines

    lines = build_consequence_summary_lines(state, True, mission, [AgentDebriefStat(name=agent.name, role=agent.role, portrait_path="")])
    assert lines[0] == "MEDICAL ALERTS"
    assert lines[1].startswith("Vera: INCURABLE INFECTION")
    assert lines[1].endswith(f"{agent.starver_infection_days}d")
    assert "MEDICAL ALERTS" not in build_consequence_summary_lines(state, True, mission, [])
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    assert sum(entry.startswith("Starver bite:") for entry in agent.history) == 1

def test_medical_support_result_reaches_the_debrief(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    result["agents"][0]["ally_hp_restored"] = 2
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None
    assert any(
        moment["kind"] == "medical_support" and moment["agent_name"] == "Vera"
        and "2 HP" in moment["text"]
        for moment in state.latest_mission_debrief["tactical_moments"]
    )

def test_godot_rescue_remembers_both_agents_once(tmp_path):
    state, mission, _, result = scenario(tmp_path)
    patient = Character("Rook")
    state.characters.append(patient)
    state.selected_agent_names.append(patient.name)
    path = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "medical.json")
    _, session = create_session(state, mission, path)
    result["session_id"] = session["session_id"]
    result["agents"].append(dict(name="Rook", hp=patient.stats.hp, max_hp=patient.stats.max_hp))
    result["agents"][0]["rescued_allies"] = {"Vera": True}
    with pytest.raises(ValueError, match="rescued ally"):
        validate_result(result, state.combat_sessions[session["session_id"]], session["session_id"])
    result["agents"][0]["rescued_allies"] = {"Rook": True}
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    medic, treated = state.characters
    assert sum("stopped the bleeding for Rook" in line for line in medic.history) == 1
    assert sum("Vera stopped the bleeding for me" in line for line in treated.history) == 1
    assert any(moment["kind"] == "rescue" and moment["patient_name"] == "Rook"
               for moment in state.latest_mission_debrief["tactical_moments"])

def test_objective_credit_cannot_exceed_recorded_progress(tmp_path):
    state, mission, session, result = scenario(tmp_path)
    result.update(objective_progress=1, objective_total=2)
    result["agents"][0]["objective_contribution"] = 2
    with pytest.raises(ValueError, match="contributions exceed"):
        resolve_godot_result(state, mission, result, session["session_id"])
    assert not state.latest_mission_debrief
    result["agents"][0]["objective_contribution"] = 1
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None

@pytest.mark.parametrize(("scanned", "outcome", "award"), [
    (0, "retreat", 0), (1, "retreat", 1), (1, "defeat", 0), (3, "victory", 1),
])
def test_recon_debrief_records_completed_survey_points_once(tmp_path, scanned, outcome, award):
    from game.ui.screens.battle_debrief_view import build_battle_debrief_summary

    state, mission, session, result = scenario(
        tmp_path, objective_type="recon_scan", mission_id="mutant_signal",
    )
    victory = outcome == "victory"
    intel_before = state.strategic_resources["intel"]
    result.update(outcome=outcome, objective_completed=victory, objective_progress=scanned, objective_total=3)
    result["agents"][0]["objective_contribution"] = scanned
    assert resolve_godot_result(state, mission, result, session["session_id"]) is not None
    line = f"{scanned}/3 survey points scanned"
    assert build_battle_debrief_summary(state, victory, mission, [])["objective_result"] == line
    rewards = state.latest_mission_debrief["campaign_rewards"]["resources"]
    assert rewards.get("intel", 0) == award
    assert resolve_godot_result(state, mission, result, session["session_id"]) is None
    assert state.strategic_resources["intel"] == intel_before + award
    assert sum(line in event for event in state.event_log) == 1

@pytest.mark.parametrize(("contract", "stages", "profile"), [
    ("shelter_hostages", 3, "mixed"), ("mutant_signal", 3, "mixed"),
    ("starver_clinic", 2, "mixed"), ("samurai_archive", 2, "mixed"),
    ("samurai_intercept", 1, "mixed"), ("mutant_signal", 3, "piloted_armor"),
])
def test_native_squad_completes_regional_objective_from_deployment(tmp_path, contract, stages, profile):
    import subprocess
    from game.combat.encounter_qa import create_qa_allies
    from game.combat.godot_bridge import find_godot_executable
    from game.mission_generation import _regional_missions

    godot = find_godot_executable()
    if not godot:
        pytest.skip("Godot unavailable")
    squad, units = create_qa_allies(profile, 4 if contract == "samurai_intercept" or profile == "piloted_armor" else 1)
    state = GameState(characters=squad, selected_agent_names=[agent.name for agent in squad])
    if profile == "piloted_armor":
        state.spec_ops_assets = [unit.spec_ops_asset for unit in units if unit.spec_ops_asset is not None]
        assert len(state.spec_ops_assets) == 1
        state.selected_asset_ids = [state.spec_ops_assets[0].id]
    mission = next(item for item in _regional_missions("Chrome Warrens") if item.id == contract)
    state.active_mission = mission
    handoff = write_godot_combat_handoff(state, mission, handoff_path=tmp_path / "handoff.json")
    handoff, session = create_session(state, mission, handoff)
    Path(session["audio_path"]).write_text(json.dumps({
        "protocol_version": 2, "event": "audio_released", "session_id": session["session_id"],
        "mission_id": session["mission_id"], "audio": {},
    }), encoding="utf8")
    confirm = tmp_path / "confirm"
    confirm.touch()
    project = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    proc = subprocess.run([
        godot, "--headless", "--quit-after", "1200", "--audio-driver", "Dummy", "--path", str(project),
        "--script", "res://tests/unified_real_mission_flow.gd", "--",
        "--handoff", str(handoff), "--qa-confirm", str(confirm), "--qa-fight",
    ], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    output = proc.stdout + proc.stderr
    assert proc.returncode == 0 and "SCRIPT ERROR" not in output, output
    assert "UNIFIED_NATIVE_RESULT_CONFIRMED" in output, output
    result = json.loads(Path(session["result_path"]).read_text(encoding="utf-8"))
    assert result["outcome"] == "victory" and result["objective_progress"] == stages
    if contract == "samurai_intercept":
        assert 0 < result["enemies_killed"] < result["enemies_spawned_total"]
