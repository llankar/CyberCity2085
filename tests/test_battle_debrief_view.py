"""Regression checks for enhanced post-battle debrief content."""

from __future__ import annotations

import unittest

from game.character import Character
from game.consequences import Consequence
from game.gamestate import GameState
from game.mission_templates import MissionComplication, MissionTemplate
from game.savage_fate import tag_from_library
from game.ui.screens.battle_debrief_view import (
    AgentDebriefStat,
    build_battle_debrief_summary,
    build_consequence_summary_lines,
)


def test_retreat_debrief_shows_recorded_partial_objective_progress():
    state = GameState()
    state.latest_mission_debrief = {
        "external_combat": {
            "outcome": "retreat",
            "objective_completed": False,
            "objective_progress": 2,
        },
    }

    summary = build_battle_debrief_summary(state, False, _mission(), [])

    state.latest_mission_debrief["external_combat"]["objective_total"] = 4
    assert build_battle_debrief_summary(state, False, _mission(), [])["objective_result"] == "Objective incomplete (2/4)"
    assert summary["outcome"] == "retreat"
    assert summary["objective_result"] == "Objective incomplete · progress 2"
    assert "Mission funds: ₦+0" in summary["rewards"]


def test_recon_retreat_report_without_external_payload_preserves_survey_count():
    from game.narrative.debrief import build_mission_debrief_report

    state = GameState()
    mission = _mission()
    report = build_mission_debrief_report([Character("Vera")], mission, False, retreated=True)
    assert "withdraws" in report.lines[0].text
    raw = report.to_dict()
    raw["recon_scan"] = {"scanned": 1, "total": 3}
    summary = build_battle_debrief_summary(state, False, mission, [], mission_report=raw)
    assert summary["outcome"] == "retreat"
    assert summary["objective_result"] == "1/3 survey points scanned"


def test_debrief_distinguishes_downed_agents_from_recovery_and_death():
    state = GameState(characters=[Character("Vera"), Character("Rook", recovery_turns=2)])
    stats = [
        AgentDebriefStat("Vera", "samurai", None, hp_remaining=0),
        AgentDebriefStat("Rook", "samurai", None, hp_remaining=0),
        AgentDebriefStat("Oracle", "psi", None, kia=True, hp_remaining=0),
    ]
    summary = build_battle_debrief_summary(state, False, None, stats)
    assert [row["status"] for row in summary["agent_rows"]] == ["DOWNED", "RECOVERY", "KIA"]


def _mission() -> MissionTemplate:
    return MissionTemplate(
        id="debrief_test",
        title="Extraction: Neon Witness",
        objective_text="Extract the witness.",
        target_faction="Chrome Jackals",
        district="Chrome Warrens",
        district_pressure={},
        starting_enemy_count=3,
        risk_level=4,
        fund_reward=120,
        success_consequences=[
            Consequence(
                affected_district="Chrome Warrens",
                affected_faction="Warrens Free Clinic",
                narrative_text="The witness reaches the clinic and safehouse routes open.",
                mechanical_effects={"stability": 5, "unrest": -4},
                tags=[tag_from_library("civilian_panic")],
            )
        ],
    )


def _complication() -> MissionComplication:
    return MissionComplication(
        key="media_leak",
        name="Media Leak",
        trigger_text="A pirate news relay leaks the squad route.",
        risk_threshold=2,
        consequence=Consequence(
            affected_district="Chrome Warrens",
            affected_faction="Chrome Jackals",
            narrative_text="The leaked route turns the firefight into a public scandal.",
            mechanical_effects={"media_heat": 8},
        ),
    )


class BattleDebriefSummaryTest(unittest.TestCase):
    def test_summary_covers_wave6_required_debrief_fields(self) -> None:
        game_state = GameState(characters=[Character("Vera")])
        game_state.characters[0].nickname = "Breaker"
        game_state.characters[0].reputation = ["elite_breaker"]
        game_state.characters[0].temporary_scars = [{"title": "Nights of Sirens"}]
        game_state.unavailable_mission_ids = ["jackal_relay_lockdown"]
        game_state.campaign.discover_intel("act1_three_sevens_banner")
        game_state.campaign.world.hungry_tide_progress = 17
        game_state.campaign.world.new_york_status = "alert"
        game_state.latest_mission_debrief = {
            "lines": [
                {
                    "agent_name": "Vera",
                    "emotional_tone": "tense",
                    "consequence_type": "injured",
                    "text": "Vera returns injured but keeps the witness alive.",
                },
                {"text": "Vera fell during the extraction."},
            ],
            "decision_key": "Hold extraction under pressure.",
            "risk_taken": "Major narrative risk accepted.",
            "tactical_moments": [{"kind": "downed", "agent_name": "Vera", "text": "Vera fell during the extraction."}],
            "heroic_action": "Vera held the line.",
            "rpg_links": ["Stress: Vera at 62/100, recovery priority."],
            "reputation_awards": [
                {
                    "agent_name": "Vera",
                    "tag": "elite_breaker",
                    "nickname": "Breaker",
                    "reason": "eliminated 3 hostiles during Glass Breakpoint",
                }
            ],
            "relationship_changes": [
                {
                    "kind": "rescue_bond",
                    "source": "Vera",
                    "target": "Rook",
                    "delta": 1,
                    "text": "Relationship: Vera and Rook gained +1 bond after the rescue.",
                }
            ],
            "equipment_recovery": {
                "status": "recovered",
                "recovered": {"pulse_rifle": 1},
                "lost": {},
            },
        }
        agent_stats = [
            AgentDebriefStat(
                name="Vera",
                role="sniper",
                portrait_path=None,
                damage_dealt=18,
                objective_contribution=1,
                damage_taken=7,
                kills=2,
                stress_delta=12,
                xp_gained=150,
                injuries=["Shrapnel cuts"],
            )
        ]

        summary = build_battle_debrief_summary(
            game_state,
            True,
            _mission(),
            agent_stats,
            _complication(),
        )

        self.assertEqual(summary["objective_result"], "All objectives completed")
        self.assertEqual(summary["outcome"], "victory")
        self.assertEqual(summary["tactical_moments"], ["Vera fell during the extraction."])
        self.assertNotIn("Vera fell during the extraction.", summary["narrative_consequences"])
        self.assertIn("Mission funds: ₦+120", summary["rewards"])
        self.assertEqual(summary["equipment_recovery"], ["Recovered: Pulse Rifle x1"])
        self.assertEqual(summary["agent_rows"][0]["kills"], 2)
        self.assertEqual(summary["agent_rows"][0]["nickname"], "Breaker")
        self.assertIn("elite_breaker", summary["agent_rows"][0]["reputation"])
        self.assertEqual(summary["agent_rows"][0]["objective_contribution"], 1)
        self.assertEqual(
            summary["relationship_changes"],
            ["Relationship: Vera and Rook gained +1 bond after the rescue."],
        )
        self.assertEqual(summary["agent_rows"][0]["damage_dealt"], 18)
        self.assertEqual(summary["agent_rows"][0]["damage_taken"], 7)
        self.assertEqual(summary["agent_rows"][0]["stress_delta"], 12)
        self.assertEqual(summary["agent_rows"][0]["xp_gained"], 150)
        self.assertEqual(summary["agent_rows"][0]["injuries"], ["Shrapnel cuts"])
        self.assertEqual(
            summary["triggered_complications"],
            ["A pirate news relay leaks the squad route."],
        )
        self.assertTrue(any("Chrome Jackals" in line for line in summary["faction_changes"]))
        self.assertTrue(any("Chrome Warrens" in line for line in summary["district_changes"]))
        self.assertTrue(
            any("Vera returns injured" in line for line in summary["narrative_consequences"])
        )
        self.assertTrue(
            any("earned Elite Breaker" in line for line in summary["narrative_consequences"])
        )
        self.assertEqual(summary["continue_action"], "ManagementView")

        consequence_lines = build_consequence_summary_lines(
            game_state,
            True,
            _mission(),
            agent_stats,
            _complication(),
        )

        self.assertIn("DISTRICT STATUS", consequence_lines)
        self.assertIn("CHROME JACKALS", consequence_lines)
        self.assertIn("Civilian Panic", consequence_lines)
        self.assertIn("Vera — Nights of Sirens", consequence_lines)
        self.assertIn("Mission funds: ₦+120", consequence_lines)
        self.assertIn("Jackal Relay Lockdown", consequence_lines)
        self.assertIn("The Three Sevens Banner", consequence_lines)
        self.assertIn("Hungry Tide 17%", consequence_lines)
        self.assertIn("RELATIONSHIPS", consequence_lines)
        self.assertIn(
            "Relationship: Vera and Rook gained +1 bond after the rescue.",
            consequence_lines,
        )
        self.assertFalse(any("_" in line for line in consequence_lines))


if __name__ == "__main__":
    unittest.main()

def test_retreat_consequence_panel_reports_faction_fallout():
    state = GameState()
    mission = _mission()
    mission.failure_consequences = [Consequence(
        affected_district=mission.district,
        affected_faction=mission.target_faction,
        mechanical_effects={"faction_hostility": 3, "media_heat": 2},
    )]
    state.apply_consequence(mission.failure_consequences[0])
    lines = build_consequence_summary_lines(state, False, mission, [])
    index = lines.index("FACTION FALLOUT")
    assert lines[index + 1] == "Chrome Jackals: Hostility +3"

def test_strategic_fallout_identifies_faction_and_district_after_reload(tmp_path):
    from game.ui.screens.dashboard import build_recent_consequence_lines

    state = GameState()
    state.apply_consequence(Consequence(
        affected_district="Chrome Warrens", affected_faction="Chrome Jackals",
        narrative_text="The relay exposes the approach.",
        mechanical_effects={"media_heat": 3},
    ))
    path = tmp_path / "campaign.json"
    state.save(str(path))
    restored = GameState.load(str(path))

    lines = build_recent_consequence_lines(restored.recent_consequences)
    assert "Chrome Jackals / Chrome Warrens" in lines[0]
    assert "The relay exposes the approach." in lines[0]
