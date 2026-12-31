"""Versioned, session-isolated local mailboxes. Python owns campaign state."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from uuid import uuid4

PROTOCOL_VERSION = 2


def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix+'.tmp')
    temporary.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    temporary.replace(path)


def create_session(game_state, mission, handoff_path):
    from copy import deepcopy
    previous_sessions=deepcopy(game_state.combat_sessions)
    payload=json.loads(Path(handoff_path).read_text(encoding='utf-8'))
    session_id=uuid4().hex
    directory=Path(handoff_path).parent/'sessions'/session_id
    session=dict(protocol_version=PROTOCOL_VERSION,session_id=session_id,mission_id=mission.id,
                 result_path=str((directory/'result.json').resolve()),
                 prepared_path=str((directory/'prepared_result.json').resolve()),
                 ack_path=str((directory/'ack.json').resolve()),status_path=str((directory/'status.json').resolve()))
    session['audio_path']=str((directory/'audio_release.json').resolve())
    session['snapshot_path']=str((directory/'tactical_snapshot.json').resolve())
    session['control_path']=str((directory/'control.json').resolve())
    # A resumed fight may relocate the rendered asset while keeping its original map and survey.
    fingerprint_payload={k:v for k,v in payload.items() if k not in {
        'session', 'audio', 'resume_snapshot', 'resume_model_3d', 'resume_asset_base_dir',
    }}
    session['handoff_fingerprint']=hashlib.sha256(json.dumps(fingerprint_payload,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
    resume=payload.get('resume_snapshot')
    if resume is not None:
        resume['source_session_id']=resume['session_id']
        resume['session_id']=session_id
        if resume.get('handoff_fingerprint')!=session['handoff_fingerprint']:
            raise ValueError('Tactical snapshot belongs to a changed deployment or map')
    payload['session']=session
    path=directory/'handoff.json'
    atomic_json(path,payload)
    if resume is not None:
        atomic_json(session['snapshot_path'], resume)
    superseded=[key for key,value in game_state.combat_sessions.items() if value.get('status')=='pending']
    for previous in game_state.combat_sessions.values():
        if previous.get('status')=='pending':previous['status']='superseded'
    from .equipment_recovery import snapshot_deployed_equipment
    source_id = resume['source_session_id'] if resume is not None else None
    source_record = previous_sessions.get(source_id, {})
    agent_renames = dict(source_record.get('agent_renames', {}))
    equipment_snapshot = source_record.get('equipment_snapshot')
    if equipment_snapshot is None:
        names = [entry['name'] for entry in payload['squad']]
        names.extend(entry['pilot_agent_name'] for entry in payload['support_assets'] if entry.get('pilot_agent_name'))
        equipment_snapshot = snapshot_deployed_equipment(
            game_state.characters, [agent_renames.get(name, name) for name in dict.fromkeys(names)]
        )
    game_state.combat_sessions[session_id]=dict(mission_id=mission.id,status='pending',
        session=session,superseded_sessions=superseded,expected_agents=payload['squad'],expected_support=payload['support_assets'],
        deployment_upgrades=list(payload.get('combat_ui', {}).get('deployment_upgrades', [])),
        mission=mission.to_dict(),equipment_snapshot=equipment_snapshot,
        checkpoints={phase:str((directory/('campaign_'+phase+'.json')).resolve()) for phase in ['before','after']})
    record = game_state.combat_sessions[session_id]
    record['agent_renames'] = agent_renames
    if source_id is not None:
        record['resumed_from_session'] = source_id
    try:
        from .checkpoints import write_campaign_checkpoint
        write_campaign_checkpoint(game_state,session_id,'before')
    except (OSError,ValueError,TypeError):
        game_state.combat_sessions=previous_sessions
        raise
    return path,session


def result_digest(result):
    return hashlib.sha256(json.dumps({k:v for k,v in result.items() if k!='music_playback'},sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def integer(value,field,minimum=0,maximum=1000000):
    if type(value) is not int or not minimum<=value<=maximum:
        raise ValueError(f'{field}: invalid integer')
    return value


def agent_result_identities(expected):
    """Accept older Godot display labels only when they identify one deployed agent."""
    identities = {entry['name']: entry['name'] for entry in expected}
    aliases = {}
    for index, entry in enumerate(expected, 1):
        name = entry['name']
        label = name.strip()
        if not label or label.lower() == 'null':
            label = str(entry['role']).upper()[:6] + f'-{index}'
        aliases.setdefault(label, set()).add(name)
    for label, names in aliases.items():
        if label not in identities and len(names) == 1:
            identities[label] = next(iter(names))
    return identities


def validate_result(result, record, session_id):
    try:json.dumps(result,allow_nan=False)
    except (ValueError,TypeError) as exc:raise ValueError('Combat result is not finite JSON') from exc
    if not isinstance(result,dict) or result.get('protocol_version')!=PROTOCOL_VERSION:
        raise ValueError('Unsupported combat result protocol')
    if result.get('session_id')!=session_id or result.get('mission_id')!=record['mission_id']:
        raise ValueError('Combat result belongs to another session or mission')
    if result.get('phase')!='confirmed' or not isinstance(result.get('outcome'),str) or result.get('outcome') not in {'victory','defeat','retreat'}:
        raise ValueError('Combat result has not been confirmed or has an invalid outcome')
    if 'failure_reason' in result and (
        result['outcome'] != 'defeat'
        or result['failure_reason'] not in ('squad_eliminated', 'containment_breach', 'defense_breach')
    ):
        raise ValueError('Invalid tactical failure reason')
    integer(result.get('turn_reached'),'turn_reached',1)
    initial=integer(result.get('initial_enemy_count'),'initial_enemy_count',0,10000)
    spawned=integer(result.get('enemies_spawned_total',initial),'enemies_spawned_total',initial,10000)
    integer(result.get('enemies_killed'),'enemies_killed',0,spawned)
    if 'objective_progress' in result:
        integer(result['objective_progress'], 'objective_progress', 0, 100000)
    if 'objective_total' in result:
        integer(result['objective_total'], 'objective_total', 1, 100000)
        if result.get('objective_progress', 0) > result['objective_total']:
            raise ValueError('Objective progress cannot exceed its total')
    if 'objective_completed' in result and type(result['objective_completed']) is not bool:
        raise ValueError('objective_completed must be a boolean')
    if 'heavy_strike_used' in result and type(result['heavy_strike_used']) is not bool:
        raise ValueError('heavy_strike_used must be a boolean')
    if result.get('heavy_strike_used') and 'deployment_upgrades' in record:
        if 'heavy_strike' not in record['deployment_upgrades']:
            raise ValueError('Heavy strike was unavailable at deployment')
    for group,expected,identity in [('agents',record['expected_agents'],'name'),('support',record['expected_support'],'id')]:
        rows=result.get(group)
        if not isinstance(rows,list):raise ValueError(f'Missing {group} state')
        reference={entry[identity]:entry for entry in expected}
        if len(reference)!=len(expected):raise ValueError('Ambiguous deployment identities')
        if len(rows)!=len(reference):raise ValueError(f'Incomplete {group} state')
        aliases = agent_result_identities(expected) if group == 'agents' else reference
        seen=set()
        for row in rows:
            if not isinstance(row,dict):raise ValueError(f'Invalid {group} row')
            key=row.get(identity)
            if group == 'agents' and isinstance(key, str):
                key = aliases.get(key)
            if not isinstance(key,str) or key not in reference or key in seen:raise ValueError(f'Unknown/duplicate {group} identity')
            seen.add(key)
            expected_hp=reference[key]['max_hp']
            if type(row.get('max_hp')) is not int or row.get('max_hp')!=expected_hp:raise ValueError('Unit maximum HP changed')
            integer(row.get('hp'),'hp',0,expected_hp)
            if 'stress' in row:integer(row['stress'],'stress',0,100)
            if 'missiles_remaining' in row:
                if group != 'support' or 'missile_capacity' not in reference[key]:
                    raise ValueError('Missile ammunition requires a deployed launcher')
                integer(row['missiles_remaining'], 'missiles_remaining', 0, reference[key]['missile_capacity'])
            if 'starver_infected' in row and (
                group != 'agents' or row['starver_infected'] is not True
                or type(row.get('damage_taken')) is not int or row['damage_taken'] <= 0
            ):
                raise ValueError('Starving infection requires a damaged deployed agent')
            if 'rescued_allies' in row:
                rescues = row['rescued_allies']
                if group != 'agents' or not isinstance(rescues, dict) or any(
                    patient not in reference or patient == key or type(bleeding) is not bool
                    for patient, bleeding in rescues.items()
                ):
                    raise ValueError('Invalid rescued ally identity or treatment')
            if 'last_stand_hp' in row:
                if group != 'agents' or result['enemies_killed'] == 0:
                    raise ValueError('Last stand requires a deployed agent and a casualty')
                integer(row['last_stand_hp'], 'last_stand_hp', 1, max(1, expected_hp // 4))
            for name in ['kills','damage_dealt','damage_taken','actions_used','objective_contribution','ally_hp_restored']:
                if name in row:integer(row[name],name)
    if 'objective_progress' in result:
        credited = sum(row.get('objective_contribution', 0)
                       for group in ('agents', 'support') for row in result[group])
        if credited > result['objective_progress']:
            raise ValueError('Reported objective contributions exceed mission progress')
    # Do not accept economy commands from the combat engine.
    if any(k in result for k in ['funds_earned','xp_per_agent','rewards']):
        raise ValueError('Rewards must be calculated by the campaign resolver')
    return result_digest(result)


def read_session_status(path, session_id, mission_id):
    """A stale or partially written mailbox cannot declare another mission ready."""
    try:
        status = json.loads(Path(path).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    if not isinstance(status, dict):
        return None
    if (status.get('protocol_version') != PROTOCOL_VERSION
            or status.get('session_id') != session_id
            or status.get('mission_id') != mission_id
            or type(status.get('ready')) is not bool
            or status.get('event') not in {'combat_started', 'result_prepared', 'result_confirmed', 'error'}):
        return None
    return status


def acknowledge_applied_session(record, session_id):
    """A restarted Python host can release an already-confirmed results window."""
    if record.get('status') != 'applied':
        raise ValueError('Cannot acknowledge an unresolved session')
    digest = validate_result(record['confirmed_result'], record, session_id)
    if digest != record.get('result_digest'):
        raise ValueError('Stored result digest mismatch')
    atomic_json(record['session']['ack_path'], dict(protocol_version=PROTOCOL_VERSION,
        session_id=session_id,status='accepted',result_digest=digest))
