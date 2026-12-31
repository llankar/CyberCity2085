from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import List, TYPE_CHECKING

from .consequences import Consequence, create_opening_consequence
from .enemy_themes import update_starving_label
from .factions import Faction, create_vertical_slice_factions
from .management.calendar import StrategicCalendar
from .management.corporation import CorporationFinance
from .management.events import (
    ActiveEvent,
    apply_event_choice,
    expire_events,
    roll_random_event,
)
from .management.research import (
    ActiveResearch,
    ResearchTree,
    advance_research_days,
    create_starter_research_tree,
    start_research,
)
from .management.funds import (
    MISSION_FUND_CATEGORIES,
    CorporateFunds,
    calculate_mission_fund_reward,
    default_mission_fund_distribution,
)
from .management.stress import daily_stress_recovery
from .management.hangar_progression import HangarProgression
from .campaign import CampaignState
from .narrative.temporary_scars import tick_temporary_scars
from .narrative.recovery_dialogues import (
    apply_recovery_dialogue_effects,
    generate_recovery_dialogues,
)
from .management.spec_ops_assets import (
    SpecOpsAsset,
    pay_asset_maintenance,
)
from .mission_templates import MissionTemplate, create_mission_templates
from .operations import Operation, create_operation_templates
from .world import District, create_vertical_slice_district
from .ui.onboarding.tutorial_steps import apply_tutorial_event

if TYPE_CHECKING:
    from .character import Character


@dataclass
class GameState:
    """Holds the state of the current game."""

    # Corporation values accumulated over all turns
    corp_budget: dict = field(
        default_factory=lambda: {
            "research": 0,
            "security": 0,
            "politics": 0,
            "black_ops": 0,
        }
    )

    # Strategic resources extracted from tactical missions and spent on upgrades
    strategic_resources: dict = field(
        default_factory=lambda: {
            "credits": 0,
            "intel": 0,
            "salvage": 0,
            "influence": 0,
        }
    )

    # Cumulative post-mission planning envelopes used by command reporting.
    mission_fund_allocations: dict = field(
        default_factory=lambda: {key: 0 for key in MISSION_FUND_CATEGORIES}
    )

    # Management data for the city phase
    city_budget: dict = field(
        default_factory=lambda: {
            "armaments": 0,
            "garrisons": 0,
            "defense_zones": 0,
        }
    )

    # List of recruited characters
    characters: List[Character] = field(default_factory=list)
    hangar: HangarProgression = field(default_factory=HangarProgression)
    owned_equipment: dict[str, int] = field(default_factory=dict)
    initial_armory_granted: bool = False
    initial_recruitment_granted: bool = False
    free_recruits_remaining: int = 0
    base_upgrade_ids: list[str] = field(default_factory=list)
    vehicle_upgrade_ids: list[str] = field(default_factory=list)

    # Corporation identity — set during New Game setup
    corp_name: str = "AEGIS Corporation"
    city_name: str = "Neo-Chrome City"

    # First vertical-slice world model: one district, one base, and three factions
    base_name: str = "Aegis Forward Base Kilo"
    district: District = field(default_factory=create_vertical_slice_district)
    factions: list[Faction] = field(default_factory=create_vertical_slice_factions)
    active_operations: list[Operation] = field(
        default_factory=create_operation_templates
    )
    mission_templates: list[MissionTemplate] = field(
        default_factory=create_mission_templates
    )
    active_mission: MissionTemplate | None = None
    selected_mission_index: int = 0
    mission_board_generated_day: int = 0
    mission_board_version: int = 2
    recent_consequences: list[Consequence] = field(
        default_factory=lambda: [create_opening_consequence()]
    )
    latest_agent_aftermath: list[str] = field(default_factory=list)
    latest_mission_debrief: dict = field(default_factory=dict)
    fallen_agent_names: list[str] = field(default_factory=list)
    fallen_agent_missions: dict[str, str] = field(default_factory=dict)
    combat_sessions: dict = field(default_factory=dict)
    latest_recovery_dialogues: list[dict] = field(default_factory=list)
    recovery_narrative_memory: dict = field(default_factory=dict)
    faction_reward_journal: list[dict[str, str]] = field(default_factory=list)
    selected_agent_names: list[str] = field(default_factory=list)
    spec_ops_assets: list[SpecOpsAsset] = field(default_factory=list)
    selected_asset_ids: list[str] = field(default_factory=list)
    latest_spec_ops_outcomes: list[dict] = field(default_factory=list)
    event_log: list[str] = field(
        default_factory=lambda: [
            "Turn 1: Forward Base Kilo establishes overwatch in the Chrome Warrens."
        ]
    )
    active_events: list[ActiveEvent] = field(default_factory=list)
    next_event_id: int = 1
    unavailable_mission_ids: list[str] = field(default_factory=list)
    weekly_directive_week: int = 0
    weekly_directive_id: str = ""
    ui_high_contrast: bool = False
    ui_audio_feedback_enabled: bool = False
    combat_mission_ui_engine: str = "godot"
    combat_visual_version: int = 2
    ui_language: str = "en"
    tutorial_progress: dict = field(
        default_factory=lambda: {
            "tutorial_step_index": 0,
            "tutorial_completed": False,
            "tutorial_skipped": False,
            "tutorial_replay_requested": False,
        }
    )

    # Experience points gained through battles
    x: int = 0

    # Turn management
    turn: int = 1
    calendar: StrategicCalendar = field(default_factory=StrategicCalendar)
    funds: CorporateFunds = field(default_factory=CorporateFunds)
    corporation_finance: CorporationFinance = field(default_factory=CorporationFinance)
    budget_pool: int = 0
    research_tree: ResearchTree = field(default_factory=create_starter_research_tree)
    active_research: list[ActiveResearch] = field(default_factory=list)
    completed_research: list[str] = field(default_factory=list)
    research_unlock_flags: list[str] = field(default_factory=list)
    research_stat_modifiers: dict[str, int] = field(default_factory=dict)
    # Global campaign scenario (5-act narrative)
    campaign: CampaignState = field(default_factory=CampaignState)
    # Transient: set by campaign engine when an act advances, consumed by ManagementView
    _pending_act_advance: tuple[int, str] | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        from .i18n import normalize_language

        self.ui_language = normalize_language(self.ui_language)
        if not self.budget_pool:
            self.budget_pool = self.compute_budget()
        if self.funds.available_funds <= 0 and not self.funds.transaction_history:
            self.funds.add_funds(
                self.budget_pool,
                "opening_budget",
                "Initial corporate operating funds.",
            )
        self.budget_pool = self.funds.available_funds
        # If mission templates were supplied at construction but the generated-day
        # counter is still at its zero default, mark them as valid for today so
        # ensure_mission_templates() won't immediately throw them away.
        if self.mission_templates and self.mission_board_generated_day == 0:
            self.mission_board_generated_day = self.calendar.current_day
        if {m.id for m in self.mission_templates} == {"extraction", "sabotage", "data_theft"}:
            self.mission_board_version = 0

    def service_spec_ops_assets(self) -> int:
        """Pay upkeep/repair for robots and power armor from corporate funds."""
        paid = pay_asset_maintenance(self.funds, self.spec_ops_assets)
        if paid:
            self.budget_pool = self.funds.available_funds
            self.add_event(f"Hangar service cycle completed for {paid} funds.")
        return paid

    # ------------------------------------------------------------------
    # Turn and budget management
    # ------------------------------------------------------------------
    def compute_budget(self) -> int:
        """Compute the budget for the next turn based on current corp values."""
        return 100 + sum(self.corp_budget.values()) // 10

    @property
    def available_funds(self) -> int:
        """Return corporate funds available for immediate spending."""
        return self.funds.available_funds

    def can_afford(self, amount: int) -> bool:
        """Return whether the corporate ledger can cover an expense."""
        return self.funds.can_afford(amount)

    def add_funds(self, amount: int, source: str, note: str = "") -> bool:
        """Add income to the corporate funds ledger and sync legacy budget UI."""
        added = self.funds.add_funds(amount, source, note)
        if added:
            self.budget_pool = self.funds.available_funds
        return added

    def spend_funds(self, amount: int, sink: str, note: str = "") -> bool:
        """Spend from the corporate funds ledger and sync legacy budget UI."""
        spent = self.funds.spend_funds(amount, sink, note)
        if spent:
            self.budget_pool = self.funds.available_funds
        return spent

    @property
    def squad_capacity(self) -> int:
        return self.hangar.squad_capacity

    def upgrade_hangar(self) -> tuple[bool, str]:
        """Atomically buy exactly the next fixed Hangar level."""
        upgrade = self.hangar.next_upgrade
        if upgrade is None:
            return False, "Hangar is already at maximum level."
        level, name, capacity, cost = upgrade
        if not self.spend_funds(cost, "hangar_upgrade", f"Hangar level {level}: {name}."):
            missing = max(0, cost - self.available_funds)
            return False, f"Insufficient funds: need ₦{missing:,} more."
        self.hangar.level = level
        self.add_event(f"Hangar upgraded to {name}; squad capacity is now {capacity}.")
        return True, f"{name} acquired. Squad capacity: {capacity}."

    def can_recruit(self) -> bool:
        """Recruitment is intentionally independent from deployment capacity."""
        return True

    def purchase_base_upgrade(self, upgrade_id: str, vehicle: bool = False) -> tuple[bool, str]:
        from .management.base_upgrades import BASE_UPGRADES, VEHICLE_UPGRADES
        catalogue = VEHICLE_UPGRADES if vehicle else BASE_UPGRADES
        owned = self.vehicle_upgrade_ids if vehicle else self.base_upgrade_ids
        item = next((entry for entry in catalogue if entry.id == upgrade_id), None)
        if item is None or item.id == "hangar":
            return False, "Use the Hangar progression control."
        if item.id in owned:
            return False, f"{item.name} is already installed."
        if not self.spend_funds(item.cost, "vehicle_upgrade" if vehicle else "base_upgrade", item.name):
            return False, f"Insufficient funds: {item.name} costs ₦{item.cost:,}."
        owned.append(item.id)
        self.add_event(f"Upgrade installed: {item.name}.")
        return True, f"{item.name} installed."

    def has_base_upgrade(self, upgrade_id: str) -> bool:
        return str(upgrade_id) in self.base_upgrade_ids

    def has_vehicle_upgrade(self, upgrade_id: str) -> bool:
        return str(upgrade_id) in self.vehicle_upgrade_ids

    def equipment_price(self, item) -> int:
        """Return the real campaign price after installed infrastructure effects."""
        from .management.equipment import equipment_purchase_price

        price = equipment_purchase_price(item)
        if self.has_base_upgrade("rapid_fabricator"):
            price = max(1, int(round(price * 0.90 / 10.0) * 10))
        return price

    def deployment_combat_bonuses(self) -> dict[str, int]:
        """Expose purchased Nighthawk insertion bonuses to either combat client."""
        return {
            "initiative": 1 if self.has_vehicle_upgrade("vector_engines") else 0,
            "defense": 2 if self.has_vehicle_upgrade("armored_cradle") else 0,
        }

    def owns_equipment(self, item_id: str) -> bool:
        key = str(item_id)
        if self.owned_equipment.get(key, 0) > 0:
            return True
        # Characters created by older helpers or fixtures already own the gear
        # they carry, even before the next save migration materializes counts.
        return any(
            item.id == key
            for character in self.characters
            for item in character.loadout.equipped_items()
        )

    def equipment_available_count(self, item_id: str) -> int:
        key = str(item_id)
        owned = self.owned_equipment.get(key, 0)
        equipped = sum(
            1 for character in self.characters
            for item in character.loadout.equipped_items()
            if item.id == key
        )
        return max(0, owned - equipped)

    def can_assign_equipment(self, item_id: str, character, slot: str) -> bool:
        current = character.loadout.item_for_slot(slot)
        return (current is not None and current.id == item_id) or self.equipment_available_count(item_id) > 0

    def purchase_equipment(self, item) -> tuple[bool, str]:
        """Atomically purchase one catalogue item into the campaign inventory."""
        from .management.equipment import AVAILABILITY_RESEARCH

        if (
            item.availability_group == AVAILABILITY_RESEARCH
            and item.research_project_id not in self.completed_research
        ):
            project = self.research_tree.project(item.research_project_id)
            name = project.name if project is not None else item.research_project_id
            return False, f"Research required: {name}."
        price = self.equipment_price(item)
        if not self.spend_funds(price, "equipment_purchase", f"Purchased {item.name}."):
            return False, f"Insufficient funds: {item.name} costs ₦{price:,}."
        self.owned_equipment[item.id] = self.owned_equipment.get(item.id, 0) + 1
        self.add_event(f"Equipment acquired: {item.name} for ₦{price:,}.")
        return True, f"{item.name} purchased for ₦{price:,}."

    def grant_initial_armory(self) -> bool:
        """Grant six functional kits once, exclusively for a new campaign."""
        if self.initial_armory_granted:
            return False
        from .management.equipment import initial_armory_stock

        for item_id, quantity in initial_armory_stock(6).items():
            self.owned_equipment[item_id] = self.owned_equipment.get(item_id, 0) + quantity
        self.initial_armory_granted = True
        self.add_event("Asset Bay commissioned with equipment for six field loadouts.")
        return True

    def grant_initial_recruitment(self) -> bool:
        """Grant the new-campaign cash floor and four free roster hires once."""
        if self.initial_recruitment_granted:
            return False
        from .management.economy import NEW_CAMPAIGN_FREE_RECRUITS, NEW_CAMPAIGN_FUNDS

        missing = max(0, NEW_CAMPAIGN_FUNDS - self.available_funds)
        if missing:
            self.add_funds(missing, "opening_capital", "New campaign operating capital.")
        self.free_recruits_remaining = NEW_CAMPAIGN_FREE_RECRUITS
        self.initial_recruitment_granted = True
        self.add_event(
            f"Recruitment charter issued: {NEW_CAMPAIGN_FREE_RECRUITS} free hires available."
        )
        return True

    def pay_recruitment(self, price: int, recruit_name: str = "Recruit") -> tuple[bool, bool]:
        """Consume an opening free hire, or pay the normal recruitment price.

        Returns ``(success, was_free)`` so UI callers only present the result;
        the campaign entitlement remains owned and persisted by the game state.
        """
        if self.free_recruits_remaining > 0:
            self.free_recruits_remaining -= 1
            self.add_event(f"Opening charter used for {recruit_name}.")
            return True, True
        paid = self.spend_funds(price, "recruitment", f"Recruited {recruit_name}.")
        return paid, False

    def allocate_corp_funds(self, key: str, amount: int) -> bool:
        """Attempt to allocate funds from the current corporate ledger."""
        if key in self.corp_budget and self.spend_funds(
            amount, f"corp_{key}", f"Allocated to {key}."
        ):
            self.corp_budget[key] += amount
            return True
        return False

    @property
    def projected_weekly_income(self) -> int:
        """Return the next corporate funding payment before it is collected."""
        return self.corporation_finance.projected_weekly_income()

    @property
    def next_weekly_income_date(self) -> str:
        """Return the campaign date label for the next weekly funding payment."""
        return self.corporation_finance.next_income_date_label(self.calendar)

    def collect_weekly_corporate_funding(self) -> int:
        """Apply the corporation finance model to the funds ledger."""
        amount = self.corporation_finance.apply_weekly_income(self.funds, self.calendar)
        if amount > 0:
            self.budget_pool = self.funds.available_funds
            self.add_event(
                f"Week {self.calendar.current_week}: corporate funding +{amount} "
                f"(next {self.next_weekly_income_date})."
            )
        return amount

    def award_mission_resources(
        self, mission: MissionTemplate | None, victory: bool, defeated: int, *, recovered_recon: bool = False
    ) -> dict:
        """Award compact strategic resources from mission risk and performance."""
        if not mission:
            return {}

        risk = max(1, int(getattr(mission, "risk_level", 1)))
        defeated = max(0, int(defeated))
        rewards = {key: 0 for key in self.strategic_resources}

        if victory:
            objective_type = getattr(mission, "objective_type", "eliminate")
            rewards["credits"] = 10 + risk * 5 + defeated * 2
            rewards["intel"] = max(1, risk // 2)
            rewards["salvage"] = max(1, defeated // 2)
            rewards["influence"] = 1 if risk >= 3 else 0

            if objective_type in {"data_theft", "extract"}:
                rewards["intel"] += 1
            if objective_type in {"sabotage", "eliminate"}:
                rewards["salvage"] += 1
            if objective_type == "extract":
                rewards["influence"] += 1
        else:
            if defeated >= 2:
                rewards["salvage"] = 1
            if recovered_recon and mission.objective_type == "recon_scan":
                rewards["intel"] = 1

        rewards = {key: value for key, value in rewards.items() if value > 0}
        for key, value in rewards.items():
            self.strategic_resources[key] = self.strategic_resources.get(key, 0) + value

        if rewards:
            reward_text = ", ".join(f"+{value} {key}" for key, value in rewards.items())
            self.add_event(f"Extraction secured: {reward_text}.")
        else:
            self.add_event("Extraction failed: no strategic resources recovered.")
        return rewards

    def award_mission_funds(
        self, mission: MissionTemplate | None, victory: bool
    ) -> dict[str, int]:
        """Add mission cash to the ledger, then apply a small default split."""
        reward = calculate_mission_fund_reward(mission, victory)
        if reward <= 0:
            return {}

        mission_title = getattr(mission, "title", "mission")
        if not self.add_funds(
            reward,
            "mission_reward",
            f"{mission_title} success payout.",
        ):
            return {}

        distribution = default_mission_fund_distribution(reward)
        for category, amount in distribution.items():
            if amount <= 0:
                continue
            self.mission_fund_allocations[category] = (
                self.mission_fund_allocations.get(category, 0) + amount
            )
            # Allocations are planning envelopes used by the management report,
            # not a second charge on money that has just been earned. Actual
            # purchases and upkeep create their own ledger expenses.

        summary = ", ".join(
            f"{category.replace('_', ' ')} +{amount}"
            for category, amount in distribution.items()
            if amount > 0
        )
        self.add_event(f"Mission funds secured: +{reward}; allocation {summary}.")
        return {key: value for key, value in distribution.items() if value > 0}

    def spend_resource(self, resource_key: str, amount: int) -> bool:
        """Spend one strategic resource safely when enough stock is available."""
        if amount < 0:
            return False
        if self.strategic_resources.get(resource_key, 0) < amount:
            return False
        self.strategic_resources[resource_key] -= amount
        return True

    def can_spend_resources(self, costs: dict[str, int]) -> bool:
        """Return whether all strategic-resource costs are currently affordable."""
        return all(
            self.strategic_resources.get(resource_key, 0) >= amount
            for resource_key, amount in costs.items()
        )

    def spend_resources(self, costs: dict[str, int]) -> bool:
        """Atomically spend several strategic resources when all costs are affordable."""
        if not self.can_spend_resources(costs):
            return False
        for resource_key, amount in costs.items():
            self.strategic_resources[resource_key] -= amount
        return True

    def advance_one_day(self, reason: str = "manual") -> None:
        """Move the shared strategic clock one day and process daily systems."""
        recovered_agents = []
        stress_recovery_log = []
        from .starver_infection import advance_infection
        for character in self.characters:
            infection_beat = advance_infection(character)
            if infection_beat:
                self.add_event(infection_beat)
            if character.starver_transformed:
                self.selected_agent_names = [name for name in self.selected_agent_names if name != character.name]
                continue
            stress_result = daily_stress_recovery(character)
            if stress_result.changed:
                stress_recovery_log.append((character.name, stress_result.amount, character.stress))
            expired_scars = tick_temporary_scars(character, 1)
            for scar in expired_scars:
                self.add_event(
                    f"{self.calendar.campaign_date_label}: {character.name} leaves behind scar "
                    f"'{scar.get('title', 'Unknown')}'."
                )
            if character.recovery_turns > 0:
                character.recovery_turns -= 1
                if character.recovery_turns == 0:
                    recovered_agents.append(character.name)

        self.calendar.advance_one_day()
        self.turn = self.calendar.current_day
        income = self.compute_budget()
        self.add_funds(
            income,
            "daily_income",
            f"{self.calendar.campaign_date_label} passive income for {self.base_name}.",
        )
        self.add_event(
            f"{self.calendar.campaign_date_label}: Day advanced ({reason}); "
            f"passive income +{income}."
        )
        if self.recent_consequences:
            self.add_event(
                f"{self.calendar.campaign_date_label}: Pending fallout reviewed "
                f"({len(self.recent_consequences)} active beats)."
            )
        if self.calendar.is_new_week:
            weekly_income = self.collect_weekly_corporate_funding()
            self.add_event(
                f"Week {self.calendar.current_week}: Strategic planning cycle opens "
                f"with corporate funding +{weekly_income}."
            )
        advance_research_days(self, 1, self.research_tree)
        expire_events(self)
        roll_random_event(self)
        from .campaign.service import tick_campaign

        tick_campaign(self)
        recovery_state = {
            "day": self.calendar.current_day,
            "squad_by_agent": {
                name: "selected_squad" for name in self.selected_agent_names
            },
            "memory": dict(self.recovery_narrative_memory),
        }
        self.latest_recovery_dialogues = generate_recovery_dialogues(
            [character for character in self.characters if not character.starver_transformed],
            recovery_state,
        )
        self.recovery_narrative_memory = dict(recovery_state.get("memory", {}))
        for dialogue in self.latest_recovery_dialogues:
            line = str(dialogue.get("line", "")).strip()
            if line:
                self.add_event(f"{self.calendar.campaign_date_label}: Recovery room: {line}")
        for line in apply_recovery_dialogue_effects(
            self.characters,
            self.latest_recovery_dialogues,
        ):
            self.add_event(f"{self.calendar.campaign_date_label}: {line}")
        for name, amount, remaining in stress_recovery_log:
            self.add_event(
                f"{self.calendar.campaign_date_label}: {name} decompresses ({amount} stress relief, {remaining}/100)."
            )
        for name in recovered_agents:
            self.add_event(
                f"{self.calendar.campaign_date_label}: {name} is deployable after recovery."
            )

    def start_research(self, project_id: str) -> bool:
        """Start a research project from the current research tree."""
        return start_research(self, project_id, self.research_tree)

    def advance_research(self, days: int = 1):
        """Advance active research outside normal calendar flow for tests/tools."""
        return advance_research_days(self, days, self.research_tree)

    def advance_days(self, days: int, reason: str = "manual") -> None:
        """Advance multiple days while preserving daily income and recovery ticks."""
        if days < 0:
            raise ValueError("days must be non-negative")
        for _ in range(days):
            self.advance_one_day(reason)

    def advance_turn(self) -> None:
        """Backward-compatible wrapper for one strategic day."""
        self.advance_one_day("turn refresh")

    def roll_strategic_event(self, rng=None) -> ActiveEvent | None:
        """Roll the management event deck for the current calendar day."""
        return roll_random_event(self, rng)

    def respond_to_event(self, event_id: str, choice_key: str) -> bool:
        """Resolve an active event with a command choice."""
        return apply_event_choice(self, event_id, choice_key)

    def mark_tutorial_event(self, event: str) -> bool:
        """Advance onboarding when the expected first-session event is reached."""
        return apply_tutorial_event(self.tutorial_progress, event)

    def replay_tutorial(self) -> None:
        self.tutorial_progress.update(
            {
                "tutorial_step_index": 0,
                "tutorial_completed": False,
                "tutorial_skipped": False,
                "tutorial_replay_requested": True,
            }
        )

    def skip_tutorial(self) -> None:
        self.tutorial_progress["tutorial_skipped"] = True
        self.tutorial_progress["tutorial_completed"] = True

    def play_ui_audio_feedback(self, cue: str) -> None:
        """Play a named SFX cue through the SoundManager (e.g. 'ui_click' → 'sfx_ui_click')."""
        try:
            from game.audio import SoundManager
            SoundManager.get().play(f"sfx_{cue}")
        except Exception:
            pass

    def record_agent_death(self, character: Character) -> None:
        if character not in self.characters:
            return
        nickname = character.nickname.strip()
        display_name = f'{character.name} "{nickname}"' if nickname else character.name
        self.characters.remove(character)
        self.fallen_agent_names.append(display_name)
        if self.active_mission and self.active_mission.title:
            self.fallen_agent_missions[display_name] = self.active_mission.title

    def add_event(self, text: str) -> None:
        """Append a compact event-log entry and retain only the latest beats."""
        self.event_log.append(text)
        self.event_log = self.event_log[-12:]

    def record_consequence(self, consequence: Consequence) -> None:
        """Store recent fallout and add it to the event log."""
        self.recent_consequences.append(consequence)
        self.recent_consequences = self.recent_consequences[-6:]
        if consequence.narrative_text:
            self.add_event(consequence.narrative_text)

    def apply_consequence(self, consequence: Consequence) -> None:
        """Apply district and faction effects from a mission consequence."""
        effects = consequence.mechanical_effects
        self.district.apply_pressure(effects)

        if consequence.affected_faction:
            faction = self.get_faction(consequence.affected_faction)
            if faction is None and consequence.affected_faction == "Samurai Consortium" and (
                "faction_influence" in effects or "faction_hostility" in effects
            ):
                # Older campaigns may meet the Consortium before it has a strategic record.
                faction = Faction("Samurai Consortium", 55, 50, 35, category="corporate")
                self.factions.append(faction)
            if faction:
                if "faction_hostility" in effects:
                    faction.hostility_to_player += effects["faction_hostility"]
                if "faction_influence" in effects:
                    faction.influence += effects["faction_influence"]
                if "faction_legitimacy" in effects:
                    faction.public_legitimacy += effects["faction_legitimacy"]
                for tag in consequence.tags:
                    if all(
                        existing.name != tag.name for existing in faction.active_tags
                    ):
                        faction.active_tags.append(tag)
                faction.clamp_pressure()

        for tag in consequence.tags:
            if all(existing.name != tag.name for existing in self.district.tags):
                self.district.tags.append(tag)
        self.record_consequence(consequence)

    def mission_launch_pressure_summary(self, mission: MissionTemplate) -> str:
        """Describe the effective launch changes without mutating the district."""
        shifts = []
        for key in ("stability", "unrest", "media_heat"):
            before = getattr(self.district, key)
            after = max(0, min(100, before + mission.district_pressure.get(key, 0)))
            if after != before:
                shifts.append(f"{key.replace('_', ' ').title()} {after - before:+d}")
        return f"{self.district.name}: {', '.join(shifts)}" if shifts else ""

    def apply_active_mission_pressure(self) -> None:
        """Apply up-front district pressure from the selected active mission."""
        if not self.active_mission:
            return
        pressure_summary = self.mission_launch_pressure_summary(self.active_mission)
        for key, amount in self.active_mission.district_pressure.items():
            if hasattr(self.district, key):
                setattr(self.district, key, getattr(self.district, key) + amount)
        self.district.clamp_pressure()
        message = (
            f"Mission launched: {self.active_mission.title} against "
            f"{self.active_mission.target_faction}."
        )
        if pressure_summary:
            message += f" {pressure_summary}."
        self.add_event(message)

    def get_faction(self, name: str) -> Faction | None:
        """Find a faction by name in the current world slice."""
        for faction in self.factions:
            if faction.name == update_starving_label(name):
                return faction
        return None

    def adjust_corp_budget(self, key: str, amount: int) -> None:
        """Backward compatible wrapper around :py:meth:`allocate_corp_funds`."""
        self.allocate_corp_funds(key, amount)

    def adjust_city_budget(self, key: str, amount: int) -> None:
        if key in self.city_budget:
            self.city_budget[key] += amount

    def save(self, path: str):
        data = {
            "turn": self.turn,
            "calendar": self.calendar.to_dict(),
            "budget_pool": self.budget_pool,
            "funds": self.funds.to_dict(),
            "corporation_finance": self.corporation_finance.to_dict(),
            "corp_budget": self.corp_budget,
            "city_budget": self.city_budget,
            "strategic_resources": self.strategic_resources,
            "mission_fund_allocations": self.mission_fund_allocations,
            "characters": [c.to_dict() for c in self.characters],
            "hangar": self.hangar.to_dict(),
            "owned_equipment": dict(self.owned_equipment),
            "initial_armory_granted": self.initial_armory_granted,
            "initial_recruitment_granted": self.initial_recruitment_granted,
            "free_recruits_remaining": self.free_recruits_remaining,
            "base_upgrade_ids": list(self.base_upgrade_ids),
            "vehicle_upgrade_ids": list(self.vehicle_upgrade_ids),
            "x": self.x,
            "corp_name": self.corp_name,
            "city_name": self.city_name,
            "base_name": self.base_name,
            "district": self.district.to_dict(),
            "factions": [faction.to_dict() for faction in self.factions],
            "active_operations": [
                operation.to_dict() for operation in self.active_operations
            ],
            "mission_templates": [
                mission.to_dict() for mission in self.mission_templates
            ],
            "active_mission": (
                self.active_mission.to_dict() if self.active_mission else None
            ),
            "selected_mission_index": self.selected_mission_index,
            "mission_board_generated_day": self.mission_board_generated_day,
            "mission_board_version": self.mission_board_version,
            "selected_agent_names": list(self.selected_agent_names),
            "spec_ops_assets": [asset.to_dict() for asset in self.spec_ops_assets],
            "selected_asset_ids": list(self.selected_asset_ids),
            "latest_spec_ops_outcomes": [dict(item) for item in self.latest_spec_ops_outcomes],
            "recent_consequences": [
                consequence.to_dict() for consequence in self.recent_consequences
            ],
            "latest_agent_aftermath": list(self.latest_agent_aftermath),
            "latest_mission_debrief": dict(self.latest_mission_debrief),
            "fallen_agent_names": list(self.fallen_agent_names),
            "fallen_agent_missions": dict(self.fallen_agent_missions),
            "combat_sessions": self.combat_sessions,
            "latest_recovery_dialogues": [
                dict(item) for item in self.latest_recovery_dialogues
            ],
            "recovery_narrative_memory": dict(self.recovery_narrative_memory),
            "faction_reward_journal": list(self.faction_reward_journal),
            "event_log": list(self.event_log),
            "active_events": [event.to_dict() for event in self.active_events],
            "next_event_id": self.next_event_id,
            "unavailable_mission_ids": list(self.unavailable_mission_ids),
            "weekly_directive_week": self.weekly_directive_week,
            "weekly_directive_id": self.weekly_directive_id,
            "ui_high_contrast": self.ui_high_contrast,
            "ui_audio_feedback_enabled": self.ui_audio_feedback_enabled,
            "combat_mission_ui_engine": self.combat_mission_ui_engine,
            "combat_visual_version": self.combat_visual_version,
            "tutorial_progress": dict(self.tutorial_progress),
            "active_research": [
                research.to_dict() for research in self.active_research
            ],
            "completed_research": list(self.completed_research),
            "research_unlock_flags": list(self.research_unlock_flags),
            "research_stat_modifiers": dict(self.research_stat_modifiers),
            "campaign": self.campaign.to_dict(),
        }
        destination = Path(path)
        temporary = None
        try:
            with NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=destination.parent,
                prefix=f".{destination.name}.", suffix=".tmp", delete=False,
            ) as stream:
                temporary = Path(stream.name)
                json.dump(data, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            temporary.replace(destination)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    @classmethod
    def load(cls, path: str) -> "GameState":
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            raise ValueError("Campaign save must contain a JSON object.")
        gs = cls()
        gs.corp_budget.update(data.get("corp_budget", {}))
        gs.city_budget.update(data.get("city_budget", {}))
        gs.strategic_resources.update(data.get("strategic_resources", {}))
        gs.mission_fund_allocations.update(data.get("mission_fund_allocations", {}))
        gs.calendar = StrategicCalendar.from_dict(data.get("calendar"))
        gs.turn = data.get("turn", gs.calendar.current_day)
        if "calendar" not in data:
            gs.calendar.current_day = max(1, int(gs.turn))
            gs.calendar._last_week = gs.calendar.current_week
        if "funds" in data:
            gs.funds = CorporateFunds.from_dict(data["funds"])
            gs.budget_pool = gs.funds.available_funds
        else:
            gs.budget_pool = data.get("budget_pool", gs.compute_budget())
            gs.funds = CorporateFunds(current_funds=gs.budget_pool)
        gs.corporation_finance = CorporationFinance.from_dict(
            data.get("corporation_finance")
        )
        gs.x = data.get("x", 0)
        gs.corp_name = data.get("corp_name", gs.corp_name)
        gs.city_name = data.get("city_name", gs.city_name)
        gs.base_name = data.get("base_name", gs.base_name)
        gs.district = District.from_dict(data.get("district", gs.district.to_dict()))
        gs.factions = [
            Faction.from_dict(faction) for faction in data.get("factions", [])
        ] or create_vertical_slice_factions()
        gs.active_operations = [
            Operation.from_dict(operation)
            for operation in data.get("active_operations", [])
        ] or create_operation_templates(gs.district.name)
        gs.mission_templates = [
            MissionTemplate.from_dict(mission)
            for mission in data.get("mission_templates", [])
        ] or create_mission_templates(gs.district.name)
        active_mission_data = data.get("active_mission")
        gs.active_mission = (
            MissionTemplate.from_dict(active_mission_data)
            if active_mission_data
            else None
        )
        # Migrate legacy boards whose displayed rewards still used the obsolete
        # double-digit economy. Story rewards already above the floor are kept.
        for mission in gs.mission_templates + ([gs.active_mission] if gs.active_mission else []):
            mission.fund_reward = calculate_mission_fund_reward(mission, True)
        gs.selected_mission_index = data.get("selected_mission_index", 0)
        gs.mission_board_generated_day = int(
            data.get("mission_board_generated_day", gs.calendar.current_day)
        )
        gs.mission_board_version = int(data.get("mission_board_version", 0))
        gs.selected_agent_names = list(data.get("selected_agent_names", []))
        gs.spec_ops_assets = [
            SpecOpsAsset.from_dict(asset) for asset in data.get("spec_ops_assets", [])
        ]
        gs.selected_asset_ids = list(data.get("selected_asset_ids", []))
        gs.latest_spec_ops_outcomes = [
            dict(item) for item in data.get("latest_spec_ops_outcomes", [])
        ]
        gs.recent_consequences = [
            Consequence.from_dict(consequence)
            for consequence in data.get("recent_consequences", [])
        ] or [create_opening_consequence(gs.district.name)]
        gs.latest_agent_aftermath = list(data.get("latest_agent_aftermath", []))
        gs.latest_mission_debrief = dict(data.get("latest_mission_debrief", {}))
        gs.fallen_agent_names = list(data.get("fallen_agent_names", []))
        gs.fallen_agent_missions = dict(data.get("fallen_agent_missions") or {})
        gs.combat_sessions = dict(data.get("combat_sessions", {}))
        gs.latest_recovery_dialogues = [
            dict(item) for item in data.get("latest_recovery_dialogues", [])
        ]
        gs.recovery_narrative_memory = dict(data.get("recovery_narrative_memory", {}))
        gs.faction_reward_journal = list(data.get("faction_reward_journal", []))
        gs.event_log = list(data.get("event_log", gs.event_log))
        gs.active_events = [
            ActiveEvent.from_dict(event) for event in data.get("active_events", [])
        ]
        gs.next_event_id = int(data.get("next_event_id", len(gs.active_events) + 1))
        gs.unavailable_mission_ids = list(data.get("unavailable_mission_ids", []))
        gs.weekly_directive_week = int(data.get("weekly_directive_week", 0))
        gs.weekly_directive_id = str(data.get("weekly_directive_id", ""))
        gs.ui_high_contrast = bool(data.get("ui_high_contrast", gs.ui_high_contrast))
        gs.ui_audio_feedback_enabled = bool(
            data.get("ui_audio_feedback_enabled", gs.ui_audio_feedback_enabled)
        )
        # Pre-Visual-2 saves persisted the old default, without a user-facing choice.
        # Migrate it once; a current-format explicit Arcade choice still roundtrips.
        visual_version = int(data.get("combat_visual_version", 1))
        engine = str(data.get("combat_mission_ui_engine", "godot")).lower()
        gs.combat_mission_ui_engine = (
            engine if visual_version >= 2 and engine in {"godot", "arcade"} else "godot"
        )
        gs.combat_visual_version = 2
        gs.tutorial_progress.update(data.get("tutorial_progress", {}))
        gs.research_tree = create_starter_research_tree()
        gs.active_research = [
            ActiveResearch.from_dict(research)
            for research in data.get("active_research", [])
        ]
        gs.completed_research = list(data.get("completed_research", []))
        gs.research_unlock_flags = list(data.get("research_unlock_flags", []))
        gs.research_stat_modifiers = dict(data.get("research_stat_modifiers", {}))
        gs.campaign = CampaignState.from_dict(data.get("campaign", {}))
        from .character import Character
        from .recruitment import normalize_agent_name

        gs.characters = [Character.from_dict(c) for c in data.get("characters", [])]
        normalized_chars: list[Character] = []
        renamed: dict[str, str] = {}
        for character in gs.characters:
            new_name = normalize_agent_name(character.name, normalized_chars, character.role)
            if new_name != character.name:
                renamed[character.name] = new_name
                character.name = new_name
            normalized_chars.append(character)
        gs.characters = normalized_chars
        gs.hangar = HangarProgression.from_dict(data.get("hangar"), len(gs.characters))
        gs.owned_equipment = {
            str(item_id): max(0, int(quantity))
            for item_id, quantity in data.get("owned_equipment", {}).items()
        }
        # A loaded save is never a new-campaign creation path. Legacy saves keep
        # identifiable gear only and must not receive the six-kit grant.
        gs.initial_armory_granted = bool(data.get("initial_armory_granted", True))
        gs.initial_recruitment_granted = bool(
            data.get("initial_recruitment_granted", True)
        )
        gs.free_recruits_remaining = max(
            0, int(data.get("free_recruits_remaining", 0))
        )
        gs.base_upgrade_ids = list(dict.fromkeys(data.get("base_upgrade_ids", [])))
        gs.vehicle_upgrade_ids = list(dict.fromkeys(data.get("vehicle_upgrade_ids", [])))
        # Existing loadouts prove that those copies are owned, even in saves
        # which already have a stock ledger with missing or incomplete counts.
        equipped_counts: dict[str, int] = {}
        for character in gs.characters:
            for item in character.loadout.equipped_items():
                equipped_counts[item.id] = equipped_counts.get(item.id, 0) + 1
        for item_id, equipped in equipped_counts.items():
            gs.owned_equipment[item_id] = max(gs.owned_equipment.get(item_id, 0), equipped)
        from .deployment import sanitize_selected_agent_names, sanitize_selected_asset_ids

        if renamed:
            gs._loaded_agent_renames = renamed
            for record in gs.combat_sessions.values():
                if record.get("status") != "pending":
                    continue
                aliases = record.setdefault("agent_renames", {})
                deployed_names = [agent["name"] for agent in record.get("expected_agents", [])]
                deployed_names.extend(asset.get("pilot_agent_name") for asset in record.get("expected_support", []))
                for name in filter(None, deployed_names):
                    current_name = aliases.get(name, name)
                    if current_name in renamed:
                        aliases[name] = renamed[current_name]
            gs.selected_agent_names = [
                renamed.get(name, name)
                for name in data.get("selected_agent_names", gs.selected_agent_names)
            ]

        gs.selected_agent_names = sanitize_selected_agent_names(
            gs.characters, gs.selected_agent_names, gs.squad_capacity
        )
        selected_agents = [
            character
            for character in gs.characters
            if character.name in set(gs.selected_agent_names)
        ]
        gs.selected_asset_ids = sanitize_selected_asset_ids(
            gs.spec_ops_assets, gs.selected_asset_ids, selected_agents
        )
        return gs
