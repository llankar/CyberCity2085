extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "raider", "risk_level": 5, "starting_enemy_count": 8}
	var handoff := {"mission": mission, "map": {"environment": "wasteland"}}
	seed(42)
	var baseline: Dictionary = generator.generate(handoff, 40, 28)
	var art := {}
	var passed := true
	for day in range(1, 13):
		mission["id"] = "road_relay_d%d_s1" % day
		seed(42)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in encounter.enemy_units:
			if unit.has("visual_asset"):
				passed = passed and unit.enemy_subtype == "grunt"
				art[unit["visual_asset"]] = true
				unit.erase("visual_asset")
		passed = passed and encounter == baseline
	passed = passed and art.size() == 3 and art.has_all([
		"enemy_raider_07_wasteland_medic",
		"enemy_raider_14_armored_queen",
		"enemy_raider_19_oil_mechanic",
	])
	if not passed:
		push_error("Raider art must vary only the pistol-wielding grunt appearance")
	quit(0 if passed else 1)
