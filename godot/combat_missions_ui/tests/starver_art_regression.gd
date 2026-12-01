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
		var leaders := 0
		for unit: Dictionary in encounter.enemy_units:
			if unit.enemy_subtype == "grunt":
				passed = passed and unit.has("visual_asset")
				seen[unit.get("visual_asset", "")] = true
			elif unit.get("visual_asset", "") == "enemy_starver_06_pack_leader":
				passed = passed and unit.enemy_subtype == "heavy" and not unit.is_giant
				leaders += 1
			else:
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and leaders == 1 and encounter == baseline
	passed = passed and seen.size() == 3 and seen.has_all([
		"enemy_starver_01_crawler",
		"enemy_starver_03_hospital_gown",
		"enemy_starver_04_ash_burned",
	])
	var saw_giant_heavy := false
	mission["risk_level"] = 9
	mission["starting_enemy_count"] = 3
	for seed_value in range(1, 49):
		mission.erase("id")
		seed(seed_value)
		var high_risk_baseline: Dictionary = generator.generate(handoff, 40, 28)
		mission["id"] = "starver_high_risk"
		seed(seed_value)
		var high_risk_encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in high_risk_encounter.enemy_units:
			if unit.enemy_subtype == "heavy" and unit.is_giant:
				saw_giant_heavy = true
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and high_risk_encounter == high_risk_baseline
	passed = passed and saw_giant_heavy
	if not passed:
		push_error("Starver art must rotate grunt models and assign one heavy leader without changing the encounter")
	quit(0 if passed else 1)
