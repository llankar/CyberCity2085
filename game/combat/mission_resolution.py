"""Campaign resolution shared by Arcade battles and validated Godot sessions.

The context carries real units, mission and GameState; no window or engine API.
"""
from game.agent_aftermath import apply_mission_aftermath
from game.deployment import sanitize_selected_agent_names
from game.narrative.debrief import build_mission_debrief_report
from game.narrative.relationship_consequences import apply_tactical_relationship_consequences
from game.world import DISTRICT_PRESSURE_FIELDS


def resolve_campaign_battle(self, victory: bool, *, defeated_override=None, objective_progress=None, retreated=False):
    ending_before = self.game_state.campaign.ending
    act_before = self.game_state.campaign.current_act
    intel_before = set(self.game_state.campaign.discovered_intel)
    funds_before=self.game_state.available_funds
    transaction_start = len(self.game_state.funds.transaction_history)
    remaining_enemies = len(getattr(self, "enemy_units", []))
    defeated = max(0, self.initial_enemy_count - remaining_enemies)
    if defeated_override is not None:
        defeated = defeated_override
    if victory:
        # Existing campaign victory policy: full encounter reward, not a kill statistic.
        defeated = self.initial_enemy_count
    if victory:
        self.game_state.x += 50 * defeated
    processed_character_ids = set()
    surviving_participants = []
    evacuated_patients = []
    extracted_after_downed = []
    all_player_units = list(self.player_units) + list(self.defeated_player_units)
    from .equipment_recovery import resolve_equipment_custody, snapshot_unit_equipment
    equipment_snapshot = getattr(self, "equipment_snapshot", None)
    if equipment_snapshot is None:
        equipment_snapshot = snapshot_unit_equipment(all_player_units)
    deployment_upgrades = getattr(
        self, "deployment_upgrades", getattr(self.game_state, "vehicle_upgrade_ids", [])
    )
    self._field_medevac_available = "field_medevac" in deployment_upgrades
    self._field_medevac_used = False
    field_medevac_patient = None
    for unit in all_player_units:
        if unit.stats is not None:
            unit.extraction_max_hp = unit.stats.max_hp
        if not unit.character or id(unit.character) in processed_character_ids:
            continue
        processed_character_ids.add(id(unit.character))
        unit.character._pre_battle_stress = getattr(unit.character, "stress", 0)
        unit.character._pre_battle_level = getattr(unit.character.stats, "level", 1)
        unit.character._mission_xp_gained = 0
        if hasattr(unit, "reported_stress"):
            unit.character.stress = unit.reported_stress
        if unit.health <= 0:
            outcome = self.resolve_defeated_player_unit(unit)
            if outcome == "field medevac":
                field_medevac_patient = unit.character.name
            if outcome in {"critically injured", "field medevac"}:
                evacuated_patients.append(unit.character)
            elif outcome == "traumatized but extracted":
                extracted_after_downed.append(unit.character)
            continue
        if unit.spec_ops_asset is None:
            unit.character.stats.hp = unit.health
        surviving_participants.append(unit.character)
        if victory:
            xp_award = 50 * defeated
            unit.character._mission_xp_gained = xp_award
            unit.character.gain_xp(xp_award)
    self.game_state.selected_agent_names = sanitize_selected_agent_names(
        self.game_state.characters, self.game_state.selected_agent_names,
        self.game_state.squad_capacity,
    )
    objective = getattr(self, "battle_objective", None)
    if objective_progress is None and objective is not None:
        objective_progress = objective.progress
    civilian_report = recon_report = None
    objective_type = getattr(self.mission, "objective_type", "")
    if objective_type in {"civilian_rescue", "recon_scan"} and type(objective_progress) is int:
        from game.mission_objectives import create_battle_objective

        total = create_battle_objective(self.mission).required_interactions
        completed = max(0, min(objective_progress, total))
        if objective_type == "civilian_rescue":
            civilian_report = {"rescued": completed, "total": total}
        else:
            recon_report = {"scanned": completed, "total": total}
    recovered_recon = bool(retreated and surviving_participants and recon_report and recon_report["scanned"])
    resource_awards = self.game_state.award_mission_resources(
        self.mission, victory, defeated, recovered_recon=recovered_recon,
    )
    district = self.game_state.district
    district_before = {key: getattr(district, key) for key in DISTRICT_PRESSURE_FIELDS}
    faction_fields = ("hostility_to_player", "influence", "public_legitimacy")
    factions_before = {
        faction.name: {key: getattr(faction, key) for key in faction_fields}
        for faction in self.game_state.factions
    }
    self.resolve_mission_outcome(victory)
    district_at_return = self.game_state.district
    faction_changes = {}
    for faction in self.game_state.factions:
        baseline = factions_before.get(faction.name)
        if baseline is None:
            # A newly introduced faction has no prior campaign values.
            faction_changes[faction.name] = None
            continue
        changes = {key: getattr(faction, key) - before for key, before in baseline.items()}
        if any(changes.values()):
            faction_changes[faction.name] = changes
    aftermath_lines = apply_mission_aftermath(
        surviving_participants,
        self.mission,
        victory,
        self.triggered_complication,
    )
    # Mission return can be imported by a game process that was launched before
    # a development hot-update added GameState helpers. Read persisted state
    # directly here so an in-flight Godot result can still return safely.
    trauma_center_patients = []
    if "trauma_center" in getattr(self.game_state, "base_upgrade_ids", []):
        for character in (*surviving_participants, *evacuated_patients):
            if character.recovery_turns > 0:
                character.recovery_turns -= 1
                trauma_center_patients.append(character.name)
                self.game_state.add_event(
                    f"Trauma Center reduced {character.name}'s recovery by one day."
                )
    self.game_state.latest_agent_aftermath = aftermath_lines[-4:]
    performance_by_agent = {}
    combat_state = getattr(self, "combat_state", None)
    objective_contributions = (
        combat_state.tactical_flags.get("objective_contributions", {})
        if combat_state is not None
        else {}
    )
    returned_participants = surviving_participants + evacuated_patients + extracted_after_downed
    roster_ids = {id(character) for character in self.game_state.characters}
    for unit in all_player_units:
        if not unit.character:
            continue
        unit._objective_contribution = int(objective_contributions.get(unit.character.name, 0))
        performance_by_agent[unit.character.name] = {
            "kills": getattr(unit, "_kills", 0),
            "damage_dealt": getattr(unit, "_damage_dealt", 0),
            "damage_taken": getattr(unit, "_damage_taken", 0),
            "ally_hp_restored": getattr(unit, "_ally_hp_restored", 0),
            "kia": id(unit.character) not in roster_ids,
            "xp_gained": getattr(unit.character, "_mission_xp_gained", 0),
            "objective_type": getattr(self.mission, "objective_type", ""),
            "civilian_rescue_reported": civilian_report is not None,
            "saved_civilian": bool(getattr(unit, "_saved_civilian", False)) or bool(
                civilian_report and civilian_report["rescued"] and objective_contributions.get(unit.character.name, 0)
            ),
            "objective_contribution": unit._objective_contribution,
        }
    for unit in all_player_units:
        if unit.character and getattr(unit,"external_metrics",False):
            for metric in ["kills","damage_dealt","damage_taken"]:
                if not hasattr(unit,"_"+metric):
                    performance_by_agent[unit.character.name].pop(metric,None)
    tactical_moments = (
        combat_state.tactical_flags.get("agent_moments", [])
        if combat_state is not None
        else []
    )
    for agent_name, performance in performance_by_agent.items():
        if restored := performance["ally_hp_restored"]:
            tactical_moments.append({
                "kind": "medical_support", "agent_name": agent_name,
                "text": f"{agent_name} restored {restored} HP to allies during combat.",
            })
    from .agent_moments import remember_objective_contribution, remember_under_fire
    existing_objective_agents = {
        moment.get("agent_name") for moment in tactical_moments
        if moment.get("kind") == "objective_specialist"
    }
    by_name = {unit.character.name: unit.character for unit in all_player_units if unit.character}
    for agent_name, count in objective_contributions.items():
        character = by_name.get(agent_name)
        if character is None or agent_name in existing_objective_agents:
            continue
        moment = remember_objective_contribution(character, self.mission, int(count))
        if moment is not None:
            tactical_moments.append(moment)
    existing_under_fire_agents = {
        moment.get("agent_name") for moment in tactical_moments
        if moment.get("kind") == "under_fire"
    }
    for unit in all_player_units:
        if (not unit.character or unit.health <= 0
                or unit.character.name in existing_under_fire_agents
                or not hasattr(unit, "_damage_taken")):
            continue
        moment = remember_under_fire(
            unit.character,
            self.mission,
            getattr(unit, "_damage_taken", 0),
            getattr(unit.stats, "max_hp", 1) if unit.stats else 1,
        )
        if moment is not None:
            tactical_moments.append(moment)
    relationship_characters = []
    relationship_character_ids = set()
    for unit in all_player_units:
        if unit.character and id(unit.character) not in relationship_character_ids:
            relationship_character_ids.add(id(unit.character))
            relationship_characters.append(unit.character)
    relationship_changes = apply_tactical_relationship_consequences(
        relationship_characters,
        tactical_moments,
    )
    debrief_report = build_mission_debrief_report(
        returned_participants,
        self.mission,
        victory,
        self.triggered_complication,
        performance_by_agent=performance_by_agent,
        tactical_moments=tactical_moments,
        retreated=retreated,
    )
    from game.narrative.agent_reputation import apply_agent_reputation_awards

    reputation_lines = apply_agent_reputation_awards(
        returned_participants,
        debrief_report.reputation_awards,
    )
    self.game_state.latest_mission_debrief = debrief_report.to_dict()
    self.game_state.latest_mission_debrief["intel_discovered"] = [
        fragment_id for fragment_id in self.game_state.campaign.discovered_intel
        if fragment_id not in intel_before
    ]
    campaign = self.game_state.campaign
    act_at_return = campaign.current_act
    self.game_state.latest_mission_debrief["campaign_at_return"] = {
        "act": act_at_return,
        "progress": campaign.act_progress,
        "required": campaign.missions_required,
        "hungry_tide": campaign.world.hungry_tide_progress,
        "new_york": campaign.world.new_york_status,
    }
    if act_at_return > act_before:
        self.game_state.latest_mission_debrief["act_unlocked"] = act_at_return
    self.game_state.latest_mission_debrief["faction_return"] = faction_changes
    self.game_state.latest_mission_debrief["district_return"] = {
        "name": district_at_return.name,
        "changes": {
            key: getattr(district_at_return, key) - before
            for key, before in district_before.items()
        },
    }
    if civilian_report is not None:
        self.game_state.latest_mission_debrief["civilian_rescue"] = civilian_report
        self.game_state.add_event(
            f"{self.mission.title}: {civilian_report['rescued']}/{civilian_report['total']} civilian groups rescued."
        )
    if recon_report is not None:
        self.game_state.latest_mission_debrief["recon_scan"] = recon_report
        self.game_state.add_event(
            f"{self.mission.title}: {recon_report['scanned']}/{recon_report['total']} survey points scanned."
        )
    self.game_state.latest_mission_debrief["relationship_changes"] = relationship_changes
    mission_payout = sum(
        transaction.amount
        for transaction in self.game_state.funds.transaction_history[transaction_start:]
        if transaction.kind == "income" and transaction.source == "mission_reward"
    )
    self.game_state.latest_mission_debrief["campaign_rewards"] = {
        "resources": resource_awards,
        "mission_payout": mission_payout,
        "net_funds_change": self.game_state.available_funds - funds_before,
    }
    equipment_report = resolve_equipment_custody(
        self.game_state, equipment_snapshot, victory
    )
    self.game_state.latest_mission_debrief["equipment_recovery"] = equipment_report
    self.game_state.latest_mission_debrief["trauma_center_patients"] = trauma_center_patients
    self.game_state.latest_mission_debrief["deployment_vehicle"] = {
        "field_medevac_available": self._field_medevac_available,
        "field_medevac_used": self._field_medevac_used,
        "field_medevac_patient": field_medevac_patient,
        "heavy_strike_available": "heavy_strike" in deployment_upgrades,
        "heavy_strike_used": bool(getattr(self, "_heavy_strike_used", False)),
    }
    if equipment_report["status"] == "lost":
        lost_count = sum(equipment_report["lost"].values())
        self.game_state.add_event(
            f"Asset Bay: total squad loss; {lost_count} deployed equipment items were lost."
        )
    elif equipment_report["status"] == "recovered":
        recovered_count = sum(equipment_report["recovered"].values())
        self.game_state.add_event(
            f"Asset Bay: surviving agents recovered {recovered_count} items from casualties."
        )
    outcomes = []
    for unit in all_player_units:
        if not unit.spec_ops_asset or not unit.stats:
            continue
        asset = unit.spec_ops_asset
        max_hp = max(1, unit.stats.max_hp)
        damage_pct = int(max(0, min(100, (max_hp - max(0, unit.health)) * 100 / max_hp)))
        asset.maintenance.integrity = max(0, asset.maintenance.integrity - damage_pct)
        asset.maintenance.cooldown_days = 1 if damage_pct >= 30 else 0
        outcomes.append(
            {
                "id": asset.id,
                "name": asset.name,
                "damage": damage_pct,
                "repair_cost": asset.maintenance.repair_cost,
                "cooldown_days": asset.maintenance.cooldown_days,
            }
        )
    self.game_state.latest_spec_ops_outcomes = outcomes
    for line in aftermath_lines:
        self.game_state.add_event(line)
    for line in reputation_lines:
        self.game_state.add_event(line)
    for change in relationship_changes:
        self.game_state.add_event(str(change["text"]))

    ending = self.game_state.campaign.ending
    if ending_before is None and ending is not None:
        from game.campaign.ending import build_agent_epilogues

        ending.agent_epilogues = build_agent_epilogues(self.game_state)

    return surviving_participants, all_player_units
