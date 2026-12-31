"""Faction content coverage."""

from game.factions import create_core_campaign_factions, create_vertical_slice_factions


def test_vertical_slice_factions_remain_compatible() -> None:
    factions = create_vertical_slice_factions()
    names = [faction.name for faction in factions]

    assert names[:3] == ["Aegis Dynamics", "Warrens Free Clinic", "Chrome Jackals"]
    assert all(faction.revealed for faction in factions)


def test_core_campaign_factions_cover_wave6_identity_set() -> None:
    factions = create_core_campaign_factions()
    by_name = {faction.name: faction for faction in factions}

    required = {
        "Starving",
        "Three Sevens",
        "Pharmacorp",
        "Novatek",
        "Raiders",
        "Mutants",
        "Corporate Security",
        "Preservationist AIs",
        "Exterminator AIs",
        "New York Civic Grid",
    }
    assert required.issubset(by_name)
    assert by_name["Starving"].category == "starver"
    assert by_name["Three Sevens"].category == "corporate_antagonist"
    assert by_name["Pharmacorp"].category == "corporate"
    assert by_name["Novatek"].category == "corporate"
    assert by_name["Corporate Security"].category == "security"
    assert by_name["Preservationist AIs"].category == "hidden_ai"
    assert not by_name["Preservationist AIs"].revealed
    assert not by_name["Exterminator AIs"].revealed


def test_core_campaign_factions_can_omit_hidden_ai_for_early_campaign_lists() -> None:
    factions = create_core_campaign_factions(include_hidden=False)
    names = {faction.name for faction in factions}

    assert "Preservationist AIs" not in names
    assert "Exterminator AIs" not in names
    assert "Three Sevens" in names


def test_legacy_starver_labels_load_as_starving() -> None:
    from game.enemy_themes import normalize_enemy_theme
    from game.factions import Faction
    from game.mission_templates import MissionTemplate

    faction = Faction.from_dict({"name": "Starvers", "category": "starver"})
    assert faction.name == "Starving"
    assert faction.category == "starver"
    mission = MissionTemplate.from_dict({
        "target_faction": "Starver Swarm",
        "objective_text": "Stop the Starvers.",
        "enemy_theme": "starver",
    })
    assert mission.target_faction == "Starving Swarm"
    assert mission.objective_text == "Stop the Starving."
    assert mission.enemy_theme == normalize_enemy_theme("Starving") == "starver"
