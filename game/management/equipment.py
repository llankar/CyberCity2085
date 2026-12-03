"""Small equipment models for agent loadouts.

Equipment is intentionally data-only: characters own a loadout, while combat
systems decide how those items become tactical stats or actions.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

EQUIPMENT_SLOTS = (
    "primary_weapon",
    "sidearm",
    "armor",
    "utility_item",
    "psi_focus",
    "special_gear",
)

COMBAT_STAT_KEYS = ("defense", "psi", "str", "agi", "con", "hp", "max_hp")

STAT_PRICE_WEIGHTS = {
    "defense": 210, "psi": 170, "str": 140, "agi": 170,
    "con": 130, "hp": 70, "max_hp": 90,
}

AVAILABILITY_STARTER = "STARTER"
AVAILABILITY_COMMERCIAL = "COMMERCIAL"
AVAILABILITY_RESEARCH = "RESEARCH"
AVAILABILITY_GROUPS = (
    AVAILABILITY_STARTER,
    AVAILABILITY_COMMERCIAL,
    AVAILABILITY_RESEARCH,
)

EQUIPMENT_RESEARCH_TIERS = {
    "primary_weapon": ("weapon_corporate_rail_lattice", "weapon_oracle_killchain"),
    "sidearm": ("weapon_corporate_rail_lattice", "weapon_oracle_killchain"),
    "armor": ("armor_aegis_weave", "armor_memorial_plating"),
    "utility_item": ("equipment_tactical_fabricator", "equipment_lastlight_pack"),
    "psi_focus": ("psy_choir_firebreak", "psy_memory_anchor_ritual"),
    "special_gear": ("equipment_tactical_fabricator", "equipment_lastlight_pack"),
}

WEAPON_RESEARCH_BY_ITEM = {
    "arc_caster": "weapon_arc_conduction",
    "combat_shotgun": "weapon_corporate_rail_lattice",
    "micro_uzi": "weapon_corporate_rail_lattice",
    "sniper_rifle": "weapon_oracle_killchain",
    "heavy_pistol": "weapon_oracle_killchain",
    "plasma_pistol": "weapon_plasma_miniaturization",
    "gravity_lance": "weapon_gravity_distortion",
}


def equipment_power_score(item: "EquipmentItem") -> int:
    """Return a stable integer score derived only from real tactical effects."""
    score = sum(
        STAT_PRICE_WEIGHTS[key] * max(0, amount)
        for key, amount in item.stat_bonuses.items()
    )
    if isinstance(item, Weapon):
        score += item.damage_bonus * 230 + item.range_cells * 22
    if isinstance(item, Armor):
        score += item.mitigation * 320
    score += max(0, len([v for v in item.stat_bonuses.values() if v]) - 1) * 90
    return max(1, score)


def equipment_purchase_price(item: "EquipmentItem") -> int:
    """Deterministically value real tactical effects, not a cosmetic rarity tag."""
    value = 50 + equipment_power_score(item)
    effects = sum(1 for amount in item.stat_bonuses.values() if amount)
    if isinstance(item, Weapon):
        value += item.damage_bonus * 230 + item.range_cells * 22
    if isinstance(item, Armor):
        value += item.mitigation * 320
    if effects >= 2:
        value = int(value * (1.0 + min(0.3, (effects - 1) * 0.1)))
    if any(tag in item.tags for tag in ("heavy", "plasma", "exo", "stealth")):
        value = int(value * 1.12)
    value = int(value * {
        AVAILABILITY_STARTER: 0.85,
        AVAILABILITY_COMMERCIAL: 1.05,
        AVAILABILITY_RESEARCH: 1.35,
    }.get(item.availability_group, 1.0))
    return max(50, int(round(value / 10.0) * 10))


def equipment_power_band(item: "EquipmentItem") -> str:
    price = equipment_purchase_price(item)
    if price <= 200:
        return "COMMON"
    if price <= 600:
        return "IMPROVED"
    if price <= 1_500:
        return "RARE"
    return "EXCEPTIONAL"


@dataclass(frozen=True)
class EquipmentItem:
    """Base item that can be assigned to one or more agent equipment slots."""

    id: str
    name: str
    slot: str
    stat_bonuses: dict[str, int] = field(default_factory=dict)
    tags: list[str] = field(default_factory=list)
    description: str = ""
    allowed_slots: tuple[str, ...] = ()
    family: str = ""
    availability_group: str = AVAILABILITY_COMMERCIAL
    research_project_id: str = ""

    def __post_init__(self) -> None:
        slots = self.allowed_slots or (self.slot,)
        invalid_slots = [slot for slot in slots if slot not in EQUIPMENT_SLOTS]
        if self.slot not in EQUIPMENT_SLOTS:
            invalid_slots.append(self.slot)
        if invalid_slots:
            raise ValueError(f"Unknown equipment slot: {invalid_slots[0]}")
        invalid_stats = [key for key in self.stat_bonuses if key not in COMBAT_STAT_KEYS]
        if invalid_stats:
            raise ValueError(f"Unknown equipment stat bonus: {invalid_stats[0]}")
        if self.availability_group not in AVAILABILITY_GROUPS:
            raise ValueError(f"Unknown equipment availability: {self.availability_group}")
        object.__setattr__(self, "allowed_slots", tuple(slots))
        object.__setattr__(self, "tags", list(self.tags))
        object.__setattr__(self, "stat_bonuses", dict(self.stat_bonuses))
        object.__setattr__(self, "family", self.family or self.slot)

    def can_equip_to(self, slot: str) -> bool:
        """Return whether this item fits the requested loadout slot."""
        return slot in self.allowed_slots

    def to_dict(self) -> dict:
        return {
            "type": self.__class__.__name__,
            "id": self.id,
            "name": self.name,
            "slot": self.slot,
            "stat_bonuses": dict(self.stat_bonuses),
            "tags": list(self.tags),
            "description": self.description,
            "allowed_slots": list(self.allowed_slots),
            "family": self.family,
            "availability_group": self.availability_group,
            "research_project_id": self.research_project_id,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "EquipmentItem":
        item_type = data.get("type", "EquipmentItem")
        item_cls = {"Weapon": Weapon, "Armor": Armor}.get(item_type, EquipmentItem)
        if item_cls is Weapon:
            return Weapon(
                id=data.get("id", "unknown_weapon"),
                name=data.get("name", "Unknown weapon"),
                slot=data.get("slot", "primary_weapon"),
                stat_bonuses=dict(data.get("stat_bonuses", {})),
                tags=list(data.get("tags", [])),
                description=data.get("description", ""),
                allowed_slots=tuple(data.get("allowed_slots", []) or ()),
                family=data.get("family", ""),
                availability_group=data.get("availability_group", AVAILABILITY_COMMERCIAL),
                research_project_id=data.get("research_project_id", ""),
                attack_stat=data.get("attack_stat", "agi"),
                damage_bonus=data.get("damage_bonus", 0),
                range_cells=data.get("range_cells", 1),
                action_name=data.get("action_name", "Attack"),
            )
        if item_cls is Armor:
            return Armor(
                id=data.get("id", "unknown_armor"),
                name=data.get("name", "Unknown armor"),
                slot=data.get("slot", "armor"),
                stat_bonuses=dict(data.get("stat_bonuses", {})),
                tags=list(data.get("tags", [])),
                description=data.get("description", ""),
                allowed_slots=tuple(data.get("allowed_slots", []) or ()),
                family=data.get("family", ""),
                availability_group=data.get("availability_group", AVAILABILITY_COMMERCIAL),
                research_project_id=data.get("research_project_id", ""),
                mitigation=data.get("mitigation", 0),
            )
        return cls(
            id=data.get("id", "unknown_item"),
            name=data.get("name", "Unknown item"),
            slot=data.get("slot", "utility_item"),
            stat_bonuses=dict(data.get("stat_bonuses", {})),
            tags=list(data.get("tags", [])),
            description=data.get("description", ""),
            allowed_slots=tuple(data.get("allowed_slots", []) or ()),
            family=data.get("family", ""),
            availability_group=data.get("availability_group", AVAILABILITY_COMMERCIAL),
            research_project_id=data.get("research_project_id", ""),
        )


@dataclass(frozen=True)
class Weapon(EquipmentItem):
    """Weapon data used by combat setup to expose an attack option."""

    attack_stat: str = "agi"
    damage_bonus: int = 0
    range_cells: int = 1
    action_name: str = "Attack"

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.attack_stat not in {"str", "agi", "psi"}:
            raise ValueError(f"Unsupported weapon attack stat: {self.attack_stat}")
        if self.range_cells < 1:
            raise ValueError("Weapon range must be at least 1 cell")

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update(
            {
                "attack_stat": self.attack_stat,
                "damage_bonus": self.damage_bonus,
                "range_cells": self.range_cells,
                "action_name": self.action_name,
            }
        )
        return data


@dataclass(frozen=True)
class Armor(EquipmentItem):
    """Armor data used by combat setup to increase survivability."""

    mitigation: int = 0

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.slot != "armor" or not self.can_equip_to("armor"):
            raise ValueError("Armor must be equippable to the armor slot")
        if self.mitigation < 0:
            raise ValueError("Armor mitigation cannot be negative")

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["mitigation"] = self.mitigation
        return data


@dataclass
class AgentLoadout:
    """Equipment assigned to an agent, keyed by explicit loadout slot."""

    primary_weapon: Weapon | None = None
    sidearm: Weapon | None = None
    armor: Armor | None = None
    utility_item: EquipmentItem | None = None
    psi_focus: EquipmentItem | None = None
    special_gear: EquipmentItem | None = None

    def item_for_slot(self, slot: str) -> EquipmentItem | None:
        self._validate_slot_name(slot)
        return getattr(self, slot)

    def equip(self, slot: str, item: EquipmentItem | None) -> EquipmentItem | None:
        """Assign an item to a slot, returning the replaced item if any."""
        self._validate_slot_name(slot)
        if item is not None and not item.can_equip_to(slot):
            raise ValueError(f"{item.name} cannot be equipped to {slot}")
        if (
            slot in {"primary_weapon", "sidearm"}
            and item is not None
            and not isinstance(item, Weapon)
        ):
            raise ValueError(f"{slot} requires a Weapon")
        if slot == "armor" and item is not None and not isinstance(item, Armor):
            raise ValueError("armor requires Armor")
        previous = getattr(self, slot)
        setattr(self, slot, item)
        return previous

    def equipped_items(self) -> list[EquipmentItem]:
        """Return currently assigned items in stable slot order."""
        return [item for slot in EQUIPMENT_SLOTS if (item := getattr(self, slot))]

    def total_stat_bonuses(self) -> dict[str, int]:
        """Aggregate all stat bonuses from equipped items."""
        totals: dict[str, int] = {}
        for item in self.equipped_items():
            for stat_key, amount in item.stat_bonuses.items():
                totals[stat_key] = totals.get(stat_key, 0) + amount
            if isinstance(item, Weapon) and item.damage_bonus:
                totals[item.attack_stat] = (
                    totals.get(item.attack_stat, 0) + item.damage_bonus
                )
            if isinstance(item, Armor) and item.mitigation:
                totals["defense"] = totals.get("defense", 0) + item.mitigation
        return totals

    def combat_actions(self) -> list[str]:
        """Describe equipment-provided actions for UI and battle setup."""
        actions = ["Move", "Defend"]
        for weapon in (self.primary_weapon, self.sidearm):
            if weapon:
                actions.append(weapon.action_name)
        if self.psi_focus:
            actions.append("Mind Spike")
            actions.append("Psi Focus")
        if self.utility_item and self.utility_item.id in {"trauma_patch", "med_kit_pro", "nano_repair"}:
            actions.append(self.utility_item.name)
        return actions

    def summary_lines(self) -> list[str]:
        """Build compact human-readable slot lines for management UI."""
        lines = []
        for slot in EQUIPMENT_SLOTS:
            item = getattr(self, slot)
            label = slot.replace("_", " ").title()
            lines.append(f"{label}: {item.name if item else 'Empty'}")
        return lines

    def to_dict(self) -> dict:
        return {
            slot: (getattr(self, slot).to_dict() if getattr(self, slot) else None)
            for slot in EQUIPMENT_SLOTS
        }

    @classmethod
    def from_dict(cls, data: dict | None) -> "AgentLoadout":
        loadout = cls()
        if not data:
            return loadout
        for slot in EQUIPMENT_SLOTS:
            item_data = data.get(slot)
            if item_data:
                loadout.equip(slot, EquipmentItem.from_dict(item_data))
        return loadout

    @staticmethod
    def _validate_slot_name(slot: str) -> None:
        if slot not in EQUIPMENT_SLOTS:
            raise ValueError(f"Unknown equipment slot: {slot}")


def default_equipment_catalog() -> dict[str, list[EquipmentItem]]:
    """Full tactical equipment catalog — weapons, armor, gadgets, psi-gear."""
    catalog = {
        # ── Primary weapons ──────────────────────────────────────────────────
        "primary_weapon": [
            Weapon(
                "pulse_rifle", "Pulse Rifle", "primary_weapon",
                {"agi": 1}, ["rifle"],
                "Reliable mid-range corp rifle.",
                ("primary_weapon",), attack_stat="agi",
                damage_bonus=1, range_cells=8, action_name="Rifle Burst",
            ),
            Weapon(
                "monoblade", "Monoblade", "primary_weapon",
                {"str": 1}, ["blade"],
                "Memory-edge blade that never dulls.",
                ("primary_weapon",), attack_stat="str",
                damage_bonus=1, range_cells=1, action_name="Blade Strike",
            ),
            Weapon(
                "plasma_carbine", "Plasma Carbine", "primary_weapon",
                {"agi": 1}, ["plasma", "rifle"],
                "Superheated plasma bolts — high penetration.",
                ("primary_weapon",), attack_stat="agi",
                damage_bonus=2, range_cells=6, action_name="Plasma Burst",
            ),
            Weapon(
                "combat_shotgun", "Combat Shotgun", "primary_weapon",
                {"str": 1}, ["shotgun"],
                "Close-range devastation — clears rooms fast.",
                ("primary_weapon",), attack_stat="str",
                damage_bonus=3, range_cells=3, action_name="Shotgun Blast",
            ),
            Weapon(
                "sniper_rifle", "Sniper Rifle", "primary_weapon",
                {"agi": 2}, ["sniper", "rifle"],
                "Long-range precision anti-materiel rifle.",
                ("primary_weapon",), attack_stat="agi",
                damage_bonus=3, range_cells=14, action_name="Precision Shot",
            ),
            Weapon(
                "katana", "Katana", "primary_weapon",
                {"str": 2}, ["blade", "melee"],
                "Traditional blade reforged with nano-edge tech.",
                ("primary_weapon",), attack_stat="str",
                damage_bonus=2, range_cells=1, action_name="Katana Slash",
            ),
            Weapon(
                "flamethrower", "Flamethrower", "primary_weapon",
                {"str": 1}, ["fire", "heavy"],
                "Close-range area denial — enemies fear the flame.",
                ("primary_weapon",), attack_stat="str",
                damage_bonus=2, range_cells=4, action_name="Fire Spray",
            ),
            Weapon(
                "arc_caster", "Arc Caster", "primary_weapon",
                {"psi": 1}, ["electric"],
                "Psi-triggered electric discharge weapon.",
                ("primary_weapon",), attack_stat="psi",
                damage_bonus=2, range_cells=8, action_name="Arc Discharge",
            ),
            Weapon(
                "gravity_lance", "Gravity Lance", "primary_weapon",
                {"agi": 2}, ["heavy", "energy"],
                "Corp prototype mass-distortion rifle — extreme range.",
                ("primary_weapon",), attack_stat="agi",
                damage_bonus=4, range_cells=10, action_name="Gravity Shot",
            ),
        ],

        # ── Sidearms ─────────────────────────────────────────────────────────
        "sidearm": [
            Weapon(
                "shock_pistol", "Shock Pistol", "sidearm",
                {"agi": 1}, ["pistol"],
                "Compact backup weapon with stun charge.",
                ("sidearm",), attack_stat="agi",
                damage_bonus=0, range_cells=5, action_name="Pistol Shot",
            ),
            Weapon(
                "micro_uzi", "Micro-Uzi", "sidearm",
                {"agi": 1}, ["smg", "pistol"],
                "High-ROF compact SMG — spray and pray.",
                ("sidearm",), attack_stat="agi",
                damage_bonus=1, range_cells=4, action_name="SMG Spray",
            ),
            Weapon(
                "plasma_pistol", "Plasma Pistol", "sidearm",
                {"agi": 1}, ["plasma", "pistol"],
                "Miniaturized plasma projector, reliable backup.",
                ("sidearm",), attack_stat="agi",
                damage_bonus=2, range_cells=6, action_name="Plasma Shot",
            ),
            Weapon(
                "stun_baton", "Stun Baton", "sidearm",
                {"str": 1}, ["melee", "stun"],
                "Electroshock melee for crowd control.",
                ("sidearm",), attack_stat="str",
                damage_bonus=1, range_cells=1, action_name="Stun Strike",
            ),
            Weapon(
                "mono_knife", "Mono-Knife", "sidearm",
                {"agi": 1}, ["blade", "melee"],
                "Silent blade — zero noise signature.",
                ("sidearm",), attack_stat="str",
                damage_bonus=0, range_cells=1, action_name="Silent Kill",
            ),
            Weapon(
                "heavy_pistol", "Heavy Pistol", "sidearm",
                {"str": 1}, ["pistol", "heavy"],
                "High-caliber hand cannon — punches through plate.",
                ("sidearm",), attack_stat="agi",
                damage_bonus=2, range_cells=5, action_name="Magnum Shot",
            ),
        ],

        # ── Armor ────────────────────────────────────────────────────────────
        "armor": [
            Armor(
                "kevlar_longcoat", "Kevlar Longcoat", "armor",
                {"max_hp": 2}, ["coat"],
                "Armored street coat with hidden ballistic plates.",
                ("armor",), mitigation=1,
            ),
            Armor(
                "combat_vest", "Combat Vest", "armor",
                {"max_hp": 1, "defense": 1}, ["vest"],
                "Tactical vest with ceramic trauma plates.",
                ("armor",), mitigation=2,
            ),
            Armor(
                "nanoweave_suit", "Nanoweave Suit", "armor",
                {"agi": 1, "max_hp": 1}, ["light"],
                "Flexible nano-fiber weave — mobile and protective.",
                ("armor",), mitigation=1,
            ),
            Armor(
                "reactive_mesh", "Reactive Mesh", "armor",
                {"defense": 2}, ["reactive"],
                "Kinetic energy dispersion mesh activates on impact.",
                ("armor",), mitigation=2,
            ),
            Armor(
                "stealth_coat", "Stealth Coat", "armor",
                {"agi": 2, "defense": 1}, ["stealth", "coat"],
                "Optical camouflage weave — reduced detection profile.",
                ("armor",), mitigation=1,
            ),
            Armor(
                "exo_skeleton", "Exo-Skeleton Frame", "armor",
                {"str": 2, "max_hp": 3}, ["heavy", "exo"],
                "Powered exo-frame — massive protection and strength.",
                ("armor",), mitigation=3,
            ),
            Armor(
                "medic_vest", "Medic Vest", "armor",
                {"max_hp": 4, "con": 1}, ["medic", "vest"],
                "Reinforced trauma vest with integrated med packs.",
                ("armor",), mitigation=2,
            ),
        ],

        # ── Utility items ─────────────────────────────────────────────────────
        "utility_item": [
            EquipmentItem(
                "trauma_patch", "Trauma Patch", "utility_item",
                {"hp": 1}, ["medical"],
                "Emergency stabilizer. Spend 1 AP to restore up to 12 HP to the equipped agent. Once per turn.",
            ),
            EquipmentItem(
                "med_kit_pro", "Med Kit Pro", "utility_item",
                {"hp": 2, "max_hp": 1}, ["medical"],
                "Field surgical kit. Spend 1 AP to restore up to 16 HP to the equipped agent. Once per turn.",
            ),
            EquipmentItem(
                "adrenaline_shot", "Adrenaline Shot", "utility_item",
                {"str": 1, "agi": 1}, ["stimulant"],
                "Combat stim. Grants +1 strength and +1 agility while equipped.",
            ),
            EquipmentItem(
                "smoke_grenade", "Smoke Grenade", "utility_item",
                {"defense": 2}, ["grenade", "explosive"],
                "Tactical smoke kit. Grants +2 defense while equipped.",
            ),
            EquipmentItem(
                "tactical_scanner", "Tactical Scanner", "utility_item",
                {"agi": 1, "defense": 1}, ["tech"],
                "Wrist-mounted scanner. Grants +1 agility and +1 defense while equipped.",
            ),
            EquipmentItem(
                "nano_repair", "Nano-Repair Kit", "utility_item",
                {"hp": 3}, ["medical", "tech"],
                "Reconstructive nanobots. Spend 1 AP to restore up to 18 HP to the equipped agent. Once per turn.",
            ),
            EquipmentItem(
                "stim_pack", "Stim Pack", "utility_item",
                {"str": 2}, ["stimulant", "medical"],
                "Military-grade stim. Grants +2 strength while equipped.",
            ),
            EquipmentItem(
                "hacking_module", "Hacking Module", "utility_item",
                {"psi": 1, "agi": 1}, ["tech", "cyber"],
                "Wrist console. Grants +1 PSI and +1 agility while equipped.",
            ),
        ],

        # ── Psi focus ─────────────────────────────────────────────────────────
        "psi_focus": [
            EquipmentItem(
                "echo_implant", "Echo Implant", "psi_focus",
                {"psi": 2}, ["implant", "psi"],
                "Cortical implant that amplifies psi-wave output.",
            ),
            EquipmentItem(
                "psi_amplifier", "Psi Amplifier Crown", "psi_focus",
                {"psi": 3, "str": 1}, ["crown", "psi"],
                "Titanium crown array — dramatically boosts psi power.",
            ),
            EquipmentItem(
                "neural_spike", "Neural Spike", "psi_focus",
                {"psi": 2, "defense": 1}, ["implant", "psi"],
                "Hardened wetware jack with psi-shielding.",
            ),
            EquipmentItem(
                "resonance_crystal", "Resonance Crystal", "psi_focus",
                {"psi": 4}, ["crystal", "psi"],
                "Synthetic crystalline resonator — rare psi catalyst.",
            ),
            EquipmentItem(
                "void_lens", "Void Lens", "psi_focus",
                {"psi": 2, "agi": 1}, ["lens", "psi"],
                "Psi-reactive optic lens — enhances situational awareness.",
            ),
        ],

        # ── Special gear ──────────────────────────────────────────────────────
        "special_gear": [
            EquipmentItem(
                "ghost_cloak", "Ghost Cloak", "special_gear",
                {"defense": 1}, ["stealth"],
                "Corporate prototype optical smear field.",
            ),
            EquipmentItem(
                "jet_pack", "Jet Pack", "special_gear",
                {"agi": 2}, ["mobility"],
                "Compact thruster pack — cross obstacles freely.",
            ),
            EquipmentItem(
                "camo_net", "Camo Net", "special_gear",
                {"defense": 2}, ["stealth", "camo"],
                "Reactive camouflage netting — near-invisible in cover.",
            ),
            EquipmentItem(
                "combat_stims", "Combat Stims", "special_gear",
                {"str": 2, "agi": 1}, ["stimulant"],
                "Pre-loaded stim dispenser — automatic combat boost.",
            ),
            EquipmentItem(
                "tactical_ai", "Tactical AI Module", "special_gear",
                {"defense": 1, "agi": 1}, ["tech", "ai"],
                "Wearable tactical AI — real-time threat assessment.",
            ),
            EquipmentItem(
                "cyber_legs", "Cybernetic Legs", "special_gear",
                {"agi": 3}, ["cyber", "mobility"],
                "Full leg replacement — sprint speed and silent movement.",
            ),
            EquipmentItem(
                "reactive_plates", "Reactive Armor Plates", "special_gear",
                {"defense": 3, "max_hp": 2}, ["armor", "reactive"],
                "Bolt-on kinetic-reactive plates — extreme protection.",
            ),
        ],
    }
    # Every real family is partitioned deterministically by actual power:
    # 20% starter, 30% commercial and the remaining 50% research-gated.
    for family, items in catalog.items():
        ranked = sorted(items, key=lambda item: (equipment_power_score(item), item.id))
        starter_count = max(1, round(len(ranked) * 0.20))
        commercial_count = max(1, round(len(ranked) * 0.30))
        if starter_count + commercial_count >= len(ranked):
            commercial_count = max(0, len(ranked) - starter_count - 1)
        classified: dict[str, EquipmentItem] = {}
        research_items = max(1, len(ranked) - starter_count - commercial_count)
        for index, item in enumerate(ranked):
            if index < starter_count:
                group = AVAILABILITY_STARTER
            elif index < starter_count + commercial_count:
                group = AVAILABILITY_COMMERCIAL
            else:
                group = AVAILABILITY_RESEARCH
            research_index = index - starter_count - commercial_count
            tier_index = 1 if research_index >= max(1, research_items // 2) else 0
            project = (
                WEAPON_RESEARCH_BY_ITEM.get(item.id)
                if family in {"primary_weapon", "sidearm"}
                else EQUIPMENT_RESEARCH_TIERS[family][tier_index]
            )
            if group == AVAILABILITY_RESEARCH and not project:
                raise ValueError(f"No research project mapped for {item.id}")
            classified[item.id] = replace(
                item,
                family=family,
                availability_group=group,
                research_project_id=project if group == AVAILABILITY_RESEARCH else "",
            )
        catalog[family] = [classified[item.id] for item in items]
    return catalog


def initial_armory_stock(loadout_count: int = 6) -> dict[str, int]:
    """Build one deterministic new-campaign stock grant for functional squads."""
    catalog = default_equipment_catalog()
    stock: dict[str, int] = {}
    functional_slots = ("primary_weapon", "sidearm", "armor", "utility_item")
    for slot in functional_slots:
        choices = [
            item for item in catalog[slot]
            if item.availability_group == AVAILABILITY_STARTER
        ]
        if not choices:
            raise ValueError(f"No starter equipment exists for {slot}")
        for index in range(max(0, int(loadout_count))):
            item_id = choices[index % len(choices)].id
            stock[item_id] = stock.get(item_id, 0) + 1
    return stock


STARTER_LOADOUT_IDS: dict[str, dict[str, str]] = {
    "samurai": {
        "primary_weapon": "katana",
        "sidearm": "heavy_pistol",
        "armor": "combat_vest",
        "utility_item": "trauma_patch",
    },
    "sniper": {
        "primary_weapon": "sniper_rifle",
        "sidearm": "shock_pistol",
        "armor": "nanoweave_suit",
        "utility_item": "tactical_scanner",
    },
    "psi": {
        "primary_weapon": "arc_caster",
        "sidearm": "shock_pistol",
        "armor": "kevlar_longcoat",
        "psi_focus": "echo_implant",
    },
    "robot": {
        "primary_weapon": "plasma_carbine",
        "sidearm": "heavy_pistol",
        "armor": "exo_skeleton",
        "utility_item": "nano_repair",
    },
}


def equip_starter_loadout(loadout: AgentLoadout, role: str) -> list[str]:
    """Equip a compact role kit so a new recruit is immediately battle-capable."""
    catalog = default_equipment_catalog()
    equipped: list[str] = []
    for slot, item_id in STARTER_LOADOUT_IDS.get(role, STARTER_LOADOUT_IDS["samurai"]).items():
        item = next((candidate for candidate in catalog[slot] if candidate.id == item_id), None)
        if item is not None:
            loadout.equip(slot, item)
            equipped.append(item.name)
    return equipped
