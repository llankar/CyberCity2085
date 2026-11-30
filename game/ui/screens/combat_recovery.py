"""Explicit recovery after Continue; never silently rerun a campaign reward."""
from game.combat.return_snapshot import complete_return,resume_return
from game.mission_templates import MissionTemplate


def show_loaded_campaign_return(window, state):
    """Open unresolved combat presentation before a completed campaign's epilogue."""
    if show_combat_recovery(window, state):
        return True
    if state.campaign.ending is None:
        return False
    from .campaign_ending_view import CampaignEndingView

    window.show_view(CampaignEndingView(state))
    return True


def show_combat_recovery(window,state):
    for session_id,record in reversed(list(state.combat_sessions.items())):
        if record.get('status') not in {'pending','applied'}:continue
        if 'mission' not in record:continue
        if record.get('status')=='applied':
            if record.get("ui_status") != "pending":
                return False
            try:
                mission = MissionTemplate.from_dict(record["mission"])
                resolved = resume_return(state, mission, session_id)
            except (ValueError, KeyError, TypeError, AttributeError, OverflowError):
                record["ui_status"] = "complete"
                state.add_event("Combat debrief unavailable. Previously applied campaign results were preserved.")
                return False
            from game.combat.session_protocol import acknowledge_applied_session
            try:
                acknowledge_applied_session(record,session_id)
            except OSError:
                state.add_event('Combat already resolved; acknowledgement could not be refreshed. The old Godot window may need closing manually.')
            if resolved is None:return False
            context,survivors,units=resolved;context.window=window
            context.on_return_complete=lambda:complete_return(state,session_id)
            from .mission_return import show_mission_debrief
            show_mission_debrief(context,context._victory,survivors,units)
            return True
        mission=MissionTemplate.from_dict(record['mission'])
        from pathlib import Path
        from game.combat.godot_bridge import GodotCombatLaunchResult
        from .godot_combat_handoff_view import GodotCombatHandoffView
        launch=GodotCombatLaunchResult(Path(record['session']['result_path']).parent/'handoff.json',[],False,
            'Combat interrupted. Checking the recorded result…',
            session_id=session_id,result_path=Path(record['session']['result_path']))
        window.show_view(GodotCombatHandoffView(state,mission,launch,window=window))
        return True
    return False
