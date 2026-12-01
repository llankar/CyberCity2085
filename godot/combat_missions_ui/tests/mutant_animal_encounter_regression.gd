extends SceneTree

const BOAR := "enemy_mutant_animal_01_sewer_boar"
const HYENA := "enemy_mutant_animal_11_cyber_hyena"

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var combat = load("res://scripts/combat_mission_ui.gd").new()
	var handoff := {
		"mission": {"enemy_theme": "mutant_animal", "starting_enemy_count": 6, "risk_level": 5},
		"map": {"environment": "wasteland"},
	}
	seed(42)
	var pack: Dictionary = generator.generate(handoff, 40, 28)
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
	passed = passed and art.size() == 2 and art.has(BOAR) and art.has(HYENA)
	combat.free()
	if not passed:
		push_error("Mutant animal encounter has incorrect art, melee reach or baseline stats")
	quit(0 if passed else 1)
