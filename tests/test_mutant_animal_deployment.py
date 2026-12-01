from game.combat.godot_bridge import _mission_payload
from game.deployment import build_tactical_briefing
from game.enemy_themes import enemy_sprite_filename, enemy_theme_stat_scale
from game.mission_generation import _regional_missions


def test_collapsed_overpass_deploys_a_mutant_animal_pack():
    contracts = {mission.id: mission for mission in _regional_missions("Test District")}
    overpass = contracts["mutant_overpass"]
    assert _mission_payload(overpass)["enemy_theme"] == "mutant_animal"
    assert _mission_payload(contracts["mutant_signal"])["enemy_theme"] == "mutant"
    assert build_tactical_briefing(overpass, []).enemy_label == "MUTANT ANIMAL PACK"
    assert enemy_theme_stat_scale(overpass.enemy_theme)["range"] == 1
    assert enemy_sprite_filename(overpass.enemy_theme, "grunt") == "enemy_mutant_animal_01_sewer_boar.png"
