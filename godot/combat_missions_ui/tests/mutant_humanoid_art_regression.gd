extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "mutant", "risk_level": 5, "starting_enemy_count": 8}
	var handoff := {"mission": mission, "map": {"environment": "ruins"}}
	var expected := ["enemy_mutant_02_spine_stalker", "enemy_mutant_05_irradiated_medic"]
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
			if unit.enemy_subtype == "grunt" and not unit.is_giant:
				var art := str(unit.get("visual_asset", ""))
				passed = passed and art in expected
				seen[art] = true
			else:
				passed = passed and not unit.has("visual_asset")
			unit.erase("visual_asset")
		passed = passed and encounter == baseline
	if not passed or not seen.has_all(expected):
		push_error("Humanoid mutant art must rotate both grunt models without changing the encounter")
		quit(1)
		return
	quit(0)
