"""Shared Debrief → Promotions → Headquarters navigation."""

def show_mission_debrief(self, victory, surviving_participants, all_player_units):
    # Collect promotion records (agents who levelled up)
    from game.ui.screens.agent_promotion_view import AgentPromotionView, PromotionRecord
    from game.ui.portraits import portrait_path_for_character as _ppfc
    promotions: list[PromotionRecord] = []
    promotion_characters = {
        id(unit.character): unit.promotion_character
        for unit in all_player_units
        if hasattr(unit, "promotion_character")
    }
    recorded_levels = {
        id(unit.character): unit.debrief_level
        for unit in all_player_units if hasattr(unit, "debrief_level")
    }
    for char in surviving_participants:
        old_lvl = getattr(char, "_pre_battle_level", char.stats.level)
        new_lvl = recorded_levels.get(id(char), char.stats.level)
        if new_lvl > old_lvl:
            promoted_character = promotion_characters.get(id(char), char)
            try:
                _ppath = _ppfc(promoted_character)
            except Exception:
                _ppath = None
            promotions.append(PromotionRecord(
                character=promoted_character,
                old_level=old_lvl,
                new_level=new_lvl,
                portrait_path=_ppath,
            ))

    # Build per-agent debrief stats from tracked data
    from game.ui.screens.battle_debrief_view import AgentDebriefStat, BattleDebriefView
    from game.ui.portraits import portrait_path_for_character
    agent_stats: list[AgentDebriefStat] = []
    for unit in all_player_units:
        if not unit.character:
            continue
        try:
            portrait = portrait_path_for_character(unit.character)
        except Exception:
            portrait = None
        old_stress = getattr(unit.character, "_pre_battle_stress", unit.character.stress)
        agent_stats.append(AgentDebriefStat(
            name=unit.character.name,
            role=unit.character.role,
            portrait_path=portrait,
            damage_dealt=getattr(unit, "_damage_dealt", None if getattr(unit,"external_metrics",False) else 0),
            damage_taken=getattr(unit, "_damage_taken", None if getattr(unit,"external_metrics",False) else 0),
            actions_used=getattr(unit, "_actions_used", None if getattr(unit,"external_metrics",False) else 0),
            kills=getattr(unit, "_kills", None if getattr(unit,"external_metrics",False) else 0),
            kia=getattr(unit, "debrief_kia", unit.character not in self.game_state.characters),
            stress_delta=getattr(unit, "debrief_stress_delta", unit.character.stress - old_stress),
            xp_gained=getattr(unit.character, "_mission_xp_gained", 0),
            injuries=list(getattr(unit, "debrief_injuries", unit.character.injuries)),
            hp_remaining=unit.health,max_hp_at_extraction=getattr(unit,"extraction_max_hp",None),
            objective_contribution=getattr(unit, "_objective_contribution", 0),
            ally_hp_restored=getattr(unit, "_ally_hp_restored", None),
            recovery_days=getattr(unit, "debrief_recovery_days", unit.character.recovery_turns),
        ))

    debrief_view = BattleDebriefView(
        self.game_state,
        victory,
        self.mission,
        agent_stats,
        self.triggered_complication,
        mission_report=getattr(self, "mission_report", None),
    )
    def completed():
        callback=getattr(self,"on_return_complete",None)
        if callback is not None:callback()

    if promotions:
        def after_debrief():
            if self.game_state.campaign.ending is not None:
                from game.ui.screens.campaign_ending_view import CampaignEndingView
                next_view=CampaignEndingView(self.game_state)
            else:
                from game.ui.screens.management_screen import ManagementView
                next_view=ManagementView(self.game_state)
                next_view.setup()
                next_view.active_tab = "squad"
            self.window.show_view(AgentPromotionView(self.game_state, promotions, next_view, on_complete=completed))
            return True
        debrief_view.after_debrief = after_debrief
    else:
        debrief_view.after_debrief=completed
    self.window.show_view(debrief_view)

