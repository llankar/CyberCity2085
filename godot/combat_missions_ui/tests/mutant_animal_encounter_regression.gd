extends SceneTree

const BOAR := "enemy_mutant_animal_01_sewer_boar"
const HYENA := "enemy_mutant_animal_11_cyber_hyena"
const HOUND := "enemy_mutant_animal_02_two_head_hound"
const PANTHER := "enemy_mutant_animal_12_bone_panther"
const STAG := "enemy_mutant_animal_04_rad_stag"
const ELK := "enemy_mutant_animal_13_mutant_elk"
const COUGAR := "enemy_mutant_animal_18_irradiated_cougar"
const HORSE := "enemy_mutant_animal_19_mandible_horse"
const EXPECTED_ART := [
	BOAR, HYENA, HOUND, PANTHER, STAG, ELK, COUGAR, HORSE,
	"enemy_mutant_animal_06_plated_crocodile", "enemy_mutant_animal_08_mole_brute",
	"enemy_mutant_animal_09_horned_bear", "enemy_mutant_animal_10_acid_lizard",
	"enemy_mutant_animal_14_scarab_dog", "enemy_mutant_animal_16_quillback_beast",
	"enemy_mutant_animal_17_scrap_turtle",
	"enemy_mutant_animal_03_rat_king", "enemy_mutant_animal_05_six_leg_wolf",
	"enemy_mutant_animal_07_vulture_raptor", "enemy_mutant_animal_15_cave_gorilla",
	"enemy_mutant_animal_20_bat_wing_dog",
]

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var combat = load("res://scripts/combat_mission_ui.gd").new()
	var handoff := {
		"mission": {"enemy_theme": "mutant_animal", "starting_enemy_count": 6, "risk_level": 5},
		"map": {"environment": "wasteland"},
	}
	seed(42)
	var pack: Dictionary = generator.generate(handoff, 40, 28)
	var ruins := handoff.duplicate(true)
	ruins.map.key = "wasteland_outdoor_07_ashfield_ruins"
	ruins.mission.starting_enemy_count = 2
	seed(42)
	var ruins_pack: Dictionary = generator.generate(ruins, 40, 28)
	handoff.mission.enemy_theme = "mutant"
	seed(42)
	var mutants: Dictionary = generator.generate(handoff, 40, 28)
	var art := {}
	var passed: bool = pack.enemy_units.size() == 6 and mutants.enemy_units.size() == 6
	for index in range(mini(pack.enemy_units.size(), mutants.enemy_units.size())):
		var animal: Dictionary = pack.enemy_units[index].duplicate(true)
		var standard: Dictionary = mutants.enemy_units[index]
		art[animal.get("visual_asset", "")] = true
		passed = passed and not standard.has("visual_asset")
		passed = passed and combat._subtype_attack_range(animal.enemy_subtype, "mutant_animal") == 1
		passed = passed and combat._subtype_attack_range(standard.enemy_subtype, "mutant") > 1
		animal.erase("visual_asset")
		animal["name"] = standard.name
		animal["enemy_theme"] = standard.enemy_theme
		passed = passed and animal == standard
	passed = passed and art.size() == 6 and art.has_all([BOAR, HYENA, HOUND, PANTHER, STAG, ELK])
	var ruins_art := {}
	for animal: Dictionary in ruins_pack.enemy_units:
		ruins_art[animal.get("visual_asset", "")] = true
	passed = passed and ruins_art.size() == 2 and ruins_art.has(HOUND) and ruins_art.has(PANTHER)
	var rotation := {}
	for day in range(1, 33):
		ruins.mission.id = "mutant_overpass_d%d_s1" % day
		seed(42)
		var contract: Dictionary = generator.generate(ruins, 40, 28)
		for unit: Dictionary in contract.enemy_units:
			rotation[unit.get("visual_asset", "")] = true
	passed = passed and rotation.size() == EXPECTED_ART.size() and rotation.has_all(EXPECTED_ART)
	combat.free()
	if not passed:
		push_error("Mutant animal encounter has incorrect art, melee reach or baseline stats")
	quit(0 if passed else 1)
