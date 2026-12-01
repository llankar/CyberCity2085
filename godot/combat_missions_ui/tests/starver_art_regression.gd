extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "starver", "risk_level": 5, "starting_enemy_count": 5}
	var handoff := {"mission": mission, "map": {"environment": "ruins"}}
	seed(42)
	var baseline: Dictionary = generator.generate(handoff, 40, 28)
	var seen := {}
	var passed := true
	for day in range(1, 13):
		mission["id"] = "starver_relay_d%d_s1" % day
		seed(42)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in encounter.enemy_units:
			if unit.enemy_subtype == "grunt":
				passed = passed and unit.has("visual_asset")
				seen[unit.get("visual_asset", "")] = true
			else:
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and encounter == baseline
	passed = passed and seen.size() == 3 and seen.has_all([
		"enemy_starver_01_crawler",
		"enemy_starver_03_hospital_gown",
		"enemy_starver_04_ash_burned",
	])
	if not passed:
		push_error("Starver art must rotate all three grunt models without changing the encounter")
	quit(0 if passed else 1)
