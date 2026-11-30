"""Pure mission debrief narrative mapping for post-mission reporting."""

from __future__ import annotations

from dataclasses import dataclass, field

from ..character import Character
from ..mission_templates import MissionComplication, MissionTemplate
from .agent_reputation import AgentReputationAward, build_agent_reputation_awards
from .personality_traits import modulate_mission_log_tone, personality_stress_reaction


@dataclass(frozen=True)
class DebriefLine:
    """Single emotional line in a mission debrief report."""

    agent_name: str
    emotional_tone: str
    consequence_type: str
    text: str

    def to_dict(self) -> dict[str, str]:
        return {
            "agent_name": self.agent_name,
            "emotional_tone": self.emotional_tone,
            "consequence_type": self.consequence_type,
            "text": self.text,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DebriefLine":
        return cls(
            agent_name=str(data.get("agent_name", "Unknown")),
            emotional_tone=str(data.get("emotional_tone", "steady")),
            consequence_type=str(data.get("consequence_type", "mission_outcome")),
            text=str(data.get("text", "")),
        )


@dataclass(frozen=True)
class DebriefReport:
    """Collection of agent-centric debrief lines."""

    mission_title: str
    mission_outcome: str
    lines: list[DebriefLine] = field(default_factory=list)
    decision_key: str = ""
    risk_taken: str = ""
    heroic_action: str = ""
    rpg_links: list[str] = field(default_factory=list)
    skill_check_outcomes: list[str] = field(default_factory=list)
    reputation_awards: list[AgentReputationAward] = field(default_factory=list)
    tactical_moments: list[dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "mission_title": self.mission_title,
            "mission_outcome": self.mission_outcome,
            "lines": [line.to_dict() for line in self.lines],
            "decision_key": self.decision_key,
            "risk_taken": self.risk_taken,
            "heroic_action": self.heroic_action,
            "rpg_links": list(self.rpg_links),
            "skill_check_outcomes": list(self.skill_check_outcomes),
            "reputation_awards": [
                award.to_dict() for award in self.reputation_awards
            ],
            "tactical_moments": [dict(moment) for moment in self.tactical_moments],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "DebriefReport":
        return cls(
            mission_title=str(data.get("mission_title", "Unknown Operation")),
            mission_outcome=str(data.get("mission_outcome", "unknown")),
            lines=[DebriefLine.from_dict(line) for line in data.get("lines", [])],
            decision_key=str(data.get("decision_key", "")),
            risk_taken=str(data.get("risk_taken", "")),
            heroic_action=str(data.get("heroic_action", "")),
            rpg_links=[str(line) for line in data.get("rpg_links", [])],
            skill_check_outcomes=[
                str(line) for line in data.get("skill_check_outcomes", [])
            ],
            reputation_awards=[
                AgentReputationAward.from_dict(award)
                for award in data.get("reputation_awards", [])
            ],
            tactical_moments=[dict(moment) for moment in data.get("tactical_moments", []) if isinstance(moment, dict)],
        )


def _extract_decision_key(
    lines: list[DebriefLine], mission: MissionTemplate | None, victory: bool
) -> str:
    mission_title = mission.title if mission else "Unknown Operation"
    if not victory:
        return f"Review the squad's options after {mission_title} ended without a victory."
    if any(line.consequence_type == "downed" for line in lines):
        return f"Maintain the objective of {mission_title} despite a downed agent."
    if any(line.consequence_type == "injured" for line in lines):
        return f"Continue operation {mission_title} under medical pressure."
    return f"Hold formation until full extraction on {mission_title}."


def _extract_risk_taken(
    lines: list[DebriefLine],
    complication: MissionComplication | None,
    victory: bool,
) -> str:
    if complication is not None:
        return f"Major narrative risk accepted: {complication.name.lower()}."
    downed = {line.agent_name for line in lines if line.consequence_type == "downed"}
    if downed:
        return f"Human risk: agents downed during the operation ({', '.join(sorted(downed))})."
    if any(line.consequence_type in {"injured", "recovering"} for line in lines):
        return "Human risk: the squad returned with agents requiring recovery."
    if any(line.emotional_tone in {"fractured", "frayed"} for line in lines):
        return "Human risk: squad engagement under high stress."
    if not victory:
        return "Operational risk: the mission ended without a confirmed success."
    return "Measured risk: progress with no critical complication detected."


def _extract_heroic_action(lines: list[DebriefLine]) -> str:
    heroic_line = next(
        (line for line in lines if line.consequence_type in {"injured", "recovering", "downed"}),
        lines[0] if lines else None,
    )
    if heroic_line is None:
        return "The squad held without major loss."
    return f"{heroic_line.agent_name} held the line in the worst conditions."


def _build_rpg_links(characters: list[Character]) -> list[str]:
    if not characters:
        return ["No surviving agents: strategic review required."]

    highest_stress = max(characters, key=lambda c: c.stress)
    strongest_bond = max(
        characters,
        key=lambda c: max(c.relationships.values(), default=0),
    )
    top_level = max(characters, key=lambda c: c.stats.level)
    known_reputation = [
        f"{character.name}: {character.nickname or character.reputation[0]}"
        for character in characters
        if character.nickname or character.reputation
    ]
    return [
        f"Stress: {highest_stress.name} at {highest_stress.stress}/100, recovery priority.",
        (
            "Relations: "
            f"{strongest_bond.name} reinforces the squad bond "
            f"(max {max(strongest_bond.relationships.values(), default=0)})."
        ),
        f"Progression: {top_level.name} level {top_level.stats.level}, capitalize on the role.",
        "Reputation: " + (", ".join(known_reputation[:3]) if known_reputation else "no standout tags yet."),
    ]


def _stress_tone(stress: int) -> str:
    if stress >= 85:
        return "fractured"
    if stress >= 65:
        return "frayed"
    if stress >= 35:
        return "tense"
    return "steady"


def _injury_type(character: Character) -> str:
    if character.stats.hp <= 0:
        return "downed"
    if character.injuries:
        return "injured"
    if character.recovery_turns > 0:
        return "recovering"
    return "operational"


def _mission_outcome_label(victory: bool) -> str:
    return "victory" if victory else "failure"


def _line_text(
    character: Character,
    mission: MissionTemplate | None,
    victory: bool,
    complication: MissionComplication | None,
    *,
    retreated: bool = False,
) -> tuple[str, str, str]:
    tone = _stress_tone(character.stress)
    consequence_type = _injury_type(character)
    mission_title = mission.title if mission else "Unknown Operation"

    templates: dict[str, dict[str, str]] = {
        "victory": {
            "operational": "{name} keeps course after {mission}.",
            "recovering": "{name} holds the line despite recovery after {mission}.",
            "injured": "{name} returns injured from {mission}, but remains committed.",
            "downed": "{name} paid a heavy price during {mission}.",
        },
        "failure": {
            "operational": "{name} absorbs the failure of {mission} with discipline.",
            "recovering": "{name} is recovering after the fall of {mission}.",
            "injured": "{name} comes out bruised from {mission} and keeps the mission in mind.",
            "downed": "{name} collapses under the shock of {mission}.",
        },
        "retreat": {
            "operational": "{name} withdraws from {mission} with the squad.",
            "recovering": "{name} needs recovery after withdrawing from {mission}.",
            "injured": "{name} returns injured after the withdrawal from {mission}.",
            "downed": "{name} was downed before the squad withdrew from {mission}.",
        },
    }
    outcome = "retreat" if retreated else _mission_outcome_label(victory)
    base = templates[outcome][consequence_type].format(name=character.name, mission=mission_title)
    if complication:
        base += f" Complication: {complication.name.lower()}."
    stress_reaction = personality_stress_reaction(
        character.name,
        character.stress,
        character.personality_primary_trait,
    )
    if stress_reaction:
        base += f" {stress_reaction}"
    base = modulate_mission_log_tone(
        base,
        character.personality_primary_trait,
        character.personality_secondary_trait,
    )
    return tone, consequence_type, base


def build_mission_debrief_report(
    characters: list[Character],
    mission: MissionTemplate | None,
    victory: bool,
    complication: MissionComplication | None = None,
    skill_check_outcomes: list[str] | None = None,
    performance_by_agent: dict[str, dict] | None = None,
    tactical_moments: list[dict[str, str]] | None = None,
    *,
    retreated: bool = False,
) -> DebriefReport:
    """Build a deterministic debrief report from post-mission agent states."""
    mission_title = mission.title if mission else "Unknown Operation"
    lines = []
    for character in characters:
        tone, consequence_type, text = _line_text(
            character, mission, victory, complication, retreated=retreated
        )
        lines.append(
            DebriefLine(
                agent_name=character.name,
                emotional_tone=tone,
                consequence_type=consequence_type,
                text=text,
            )
        )
    reputation_awards = build_agent_reputation_awards(
        characters,
        performance_by_agent,
        victory,
        mission,
        complication,
    )
    moments = [dict(moment) for moment in tactical_moments or []]
    moment_lines = [DebriefLine(moment["agent_name"], {"last_stand": "heroic", "rescue": "relief", "downed": "loss", "panic": "tense", "objective_specialist": "focused", "under_fire": "resolute"}.get(moment["kind"], "neutral"),
                               moment["kind"], moment["text"]) for moment in moments]
    return DebriefReport(
        mission_title=mission_title,
        mission_outcome="retreat" if retreated else _mission_outcome_label(victory),
        lines=moment_lines+lines,
        decision_key=(
            f"Command ordered a withdrawal from {mission_title}."
            if retreated else _extract_decision_key(lines, mission, victory)
        ),
        risk_taken=_extract_risk_taken(moment_lines + lines, complication, victory),
        heroic_action=next((moment["text"] for moment in moments if moment["kind"] in {"last_stand", "rescue"}),
                           "No clutch action recorded in this engagement." if moments else _extract_heroic_action(lines)),
        rpg_links=_build_rpg_links(characters),
        skill_check_outcomes=list(skill_check_outcomes or []),
        reputation_awards=reputation_awards,
        tactical_moments=moments,
    )
