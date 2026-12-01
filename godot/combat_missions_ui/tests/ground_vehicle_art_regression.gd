extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var cases := {
		"city_industrial_factory_floor": ["vehicle_terrestrial_military_04_riot_crawler", "vehicle_terrestrial_military_05_railgun_destroyer"],
		"wasteland_outdoor_11_convoy_crossing": ["vehicle_terrestrial_military_09_anti_air_truck", "vehicle_terrestrial_military_02_missile_truck"],
		"wasteland_outdoor_07_ashfield_ruins": ["vehicle_terrestrial_military_07_drone_command_halftrack", "vehicle_terrestrial_military_10_shield_generator_carrier"],
	}
	for map_key: String in cases:
		var environment := "city" if map_key.begins_with("city") else "wasteland"
		var analysis: Dictionary = generator.analyze_briefing(
			{"enemy_theme": "corp_samurai", "risk_level": 10},
			{"key": map_key, "environment": environment})
		var baseline := analysis.duplicate()
		baseline["location"] = "city"
		var seen := {}
		for index in range(32):
			seed(index)
			var vehicles: Dictionary = generator.build_vehicles(analysis, false, 40, 28)
			seed(index)
			var original: Dictionary = generator.build_vehicles(baseline, false, 40, 28)
			var enemy: Dictionary = vehicles["enemy_vehicle"]
			var visual: String = enemy.get("visual_asset", "")
			assert(visual == cases[map_key][int(enemy["is_giant"])])
			seen[visual] = true
			enemy.erase("visual_asset")
			assert(vehicles == original)
		assert(seen.size() == 2)
	print("GROUND_VEHICLE_ART_PASS")
	quit()
