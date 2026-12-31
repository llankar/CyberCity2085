extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "starver", "risk_level": 5, "starting_enemy_count": 5}
	var handoff := {"mission": mission, "map": {"environment": "ruins"}}
	seed(42)
	var baseline: Dictionary = generator.generate(handoff, 40, 28)
	var grunt_art := {}
	var heavy_art := {}
	var passed: bool = generator.theme_category("starving") == "starver"
	for unit: Dictionary in baseline.enemy_units:
		passed = passed and str(unit.name).begins_with("STARVING ")
	for day in range(1, 49):
		mission["id"] = "starver_relay_d%d_s1" % day
		seed(42)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		var heavies := 0
		for unit: Dictionary in encounter.enemy_units:
			if unit.enemy_subtype == "grunt":
				passed = passed and unit.has("visual_asset")
				grunt_art[unit.get("visual_asset", "")] = true
			elif unit.enemy_subtype == "heavy" and not unit.is_giant:
				passed = passed and unit.has("visual_asset")
				heavy_art[unit.get("visual_asset", "")] = true
				heavies += 1
			else:
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and heavies == 1 and encounter == baseline
	passed = passed and grunt_art.size() == 16 and grunt_art.has_all([
		"enemy_starver_01_crawler",
		"enemy_starver_02_hooded_knife",
		"enemy_starver_03_hospital_gown",
		"enemy_starver_04_ash_burned",
		"enemy_starver_07_gasmask",
		"enemy_starver_09_bone_sprinter",
		"enemy_starver_10_chained",
		"enemy_starver_11_sewer_wretch",
		"enemy_starver_12_pale_blind",
		"enemy_starver_14_tech_worker",
		"enemy_starver_13_burned_welder",
		"enemy_starver_15_ruined_priest",
		"enemy_starver_18_cyber_junk",
		"enemy_starver_16_frostbitten",
		"enemy_starver_17_split_jaw",
		"enemy_starver_20_long_claw",
	])
	passed = passed and heavy_art.size() == 4 and heavy_art.has_all([
		"enemy_starver_05_riot_armor",
		"enemy_starver_06_pack_leader",
		"enemy_starver_08_famine_bloater",
		"enemy_starver_19_corpse_soldier",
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
		push_error("Starver art must rotate grunt and heavy models without changing the encounter")
		print("Observed grunt appearances: ", grunt_art.keys(), "; heavy appearances: ", heavy_art.keys())
	quit(0 if passed else 1)
