extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "mutant", "risk_level": 5, "starting_enemy_count": 8}
	var handoff := {"mission": mission, "map": {"environment": "ruins"}}
	var expected := {
		"grunt": [
			"enemy_mutant_02_spine_stalker", "enemy_mutant_05_irradiated_medic",
			"enemy_mutant_07_sewer_veil", "enemy_mutant_09_toxin_carrier",
			"enemy_mutant_14_crawler", "enemy_mutant_17_glowing_vein",
		],
		"heavy": [
			"enemy_mutant_04_four_arm_brawler", "enemy_mutant_08_crystal_growth",
			"enemy_mutant_11_cyber_graft", "enemy_mutant_13_scrap_shield", "enemy_mutant_20_rust_mangler",
		],
		"elite": ["enemy_mutant_10_bone_blade", "enemy_mutant_12_plague_monk", "enemy_mutant_18_blind_sonar"],
		"commander": ["enemy_mutant_15_horned_warlord"],
		"sniper": ["enemy_mutant_16_gasmask_scavenger"],
		"psi": ["enemy_mutant_03_acid_psychic", "enemy_mutant_19_hive_scarred"],
	}
	var seen := {}
	var passed := true
	for seed_value in range(1, 25):
		mission["risk_level"] = 5 if seed_value <= 12 else 9
		mission.erase("id")
		seed(seed_value)
		var baseline: Dictionary = generator.generate(handoff, 40, 28)
		mission["id"] = "mutant_contract_d%d_s1" % seed_value
		seed(seed_value)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in encounter.enemy_units:
			if expected.has(unit.enemy_subtype) and not unit.is_giant:
				var art := str(unit.get("visual_asset", ""))
				passed = passed and art in expected[unit.enemy_subtype]
				seen[art] = true
			else:
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and encounter == baseline
	for variants: Array in expected.values():
		passed = passed and seen.has_all(variants)
	if not passed:
		push_error("Humanoid mutant art must rotate all subtype models without changing the encounter")
		quit(1)
		return
	quit(0)
