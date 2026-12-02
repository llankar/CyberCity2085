extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var cases := {
		"city_industrial_factory_floor": ["vehicle_terrestrial_military_04_riot_crawler", "vehicle_terrestrial_military_05_railgun_destroyer"],
		"wasteland_outdoor_11_convoy_crossing": ["vehicle_terrestrial_military_09_anti_air_truck", "vehicle_terrestrial_military_02_missile_truck"],
		"wasteland_outdoor_08_wrecked_highway": ["vehicle_terrestrial_military_08_mine_clearer", "vehicle_terrestrial_military_02_missile_truck"],
		"wasteland_outdoor_07_ashfield_ruins": ["vehicle_terrestrial_military_07_drone_command_halftrack", "vehicle_terrestrial_military_10_shield_generator_carrier"],
	}
	for map_key: String in cases:
		var environment := "city" if map_key.begins_with("city") else "wasteland"
		var analysis: Dictionary = generator.analyze_briefing(
			{"enemy_theme": "corp_samurai", "risk_level": 10},
			{"key": map_key, "path": "assets/maps/%s.png" % map_key, "environment": environment})
		var baseline := analysis.duplicate()
		baseline.erase("map_id")
		baseline["location"] = "city"
		var seen := {}
		for index in range(32):
			seed(index)
			var vehicles: Dictionary = generator.build_vehicles(analysis, false, 40, 28)
			seed(index)
			var original: Dictionary = generator.build_vehicles(baseline, false, 40, 28)
			assert(vehicles["agent_vehicle"]["visual_asset"] == "vehicle_aerial_military_01_vtol_gunship")
			var enemy: Dictionary = vehicles["enemy_vehicle"]
			var visual: String = enemy.get("visual_asset", "")
			assert(visual == cases[map_key][int(enemy["is_giant"])])
			seen[visual] = true
			enemy.erase("visual_asset")
			assert(vehicles == original)
		assert(seen.size() == 2)
	var handoff := {
		"mission": {"enemy_theme": "corp_samurai", "risk_level": 5},
		"map": {"path": "assets/maps/wasteland_outdoor_08_wrecked_highway.png", "environment": "wasteland"},
	}
	seed(42)
	var encounter: Dictionary = generator.generate(handoff, 40, 28)
	assert(encounter["vehicles"]["enemy_vehicle"]["visual_asset"] == "vehicle_terrestrial_military_08_mine_clearer")
	var board = load("res://scripts/battlefield.gd").new()
	board._wall_cells.append(Vector2i(2, 14))
	var players: Array[Dictionary] = [{"position": Vector2i(3, 14)}]
	var enemies: Array[Dictionary] = [{"position": Vector2i(1, 14)}]
	var vehicles: Array[Dictionary] = [{"position": Vector2i(2, 14)}, {"position": Vector2i(2, 14)}]
	var objective := {"cell": Vector2i(2, 13)}
	var layout = load("res://scripts/map_wall_layout.gd")
	layout.place_decorative_vehicles(vehicles, players, enemies, objective, board)
	assert(vehicles[0].position == Vector2i(2, 16))
	assert(not board.is_wall(vehicles[1].position))
	assert(vehicles[1].position not in [vehicles[0].position, players[0].position, enemies[0].position, objective.cell])
	board.free()
	print("GROUND_VEHICLE_ART_PASS")
	quit()
