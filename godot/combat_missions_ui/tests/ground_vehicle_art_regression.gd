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
	board._wall_cells.clear()
	for x in range(13):
		for y in range(board.GRID_ROWS):
			if y != 14:
				board._wall_cells.append(Vector2i(x, y))
	vehicles.assign([{"position": Vector2i(2, 14)}])
	layout.place_decorative_vehicles(vehicles, players, enemies, objective, board)
	var fixture_occupied: Array[Vector2i] = [objective.cell]
	assert(layout._has_vehicle_spawn_clearance(vehicles[0].position, fixture_occupied, board))
	assert(vehicles[0].position == Vector2i(14, 14))
	board.free()
	audit_exterior_placements(generator, layout)
	print("GROUND_VEHICLE_ART_PASS")
	quit()


func audit_exterior_placements(generator, layout) -> void:
	var board = load("res://scripts/battlefield.gd").new()
	var base := ProjectSettings.globalize_path("res://../..")
	var maps_checked := 0
	var props_checked := 0
	var tight := 0
	for file: String in DirAccess.get_files_at(base.path_join("assets/maps")):
		if not file.ends_with(".walls.json"):
			continue
		var map := {"path": "assets/maps/" + file.trim_suffix(".walls.json") + ".png"}
		if generator.is_interior_map(map):
			continue
		map["environment"] = "wasteland" if file.begins_with("wasteland") else "city"
		var walls: Array[Dictionary] = layout.cover_nodes(layout.geometry_for_map(map, base))
		assert(not walls.is_empty(), file)
		board.configure(Vector2(1280, 720), null, walls, Vector2i(20, 14))
		maps_checked += 1
		for case_seed in [0, 42, 91]:
			seed(case_seed)
			var encounter: Dictionary = generator.generate(
				{"map": map, "mission": {"risk_level": 5 if case_seed == 0 else 9,
					"enemy_theme": "corp_samurai"}}, 40, 28)
			var players: Array[Dictionary] = []
			for row in [5, 8, 11, 14, 17]:
				players.append({"position": Vector2i(1, row)})
			var enemies: Array[Dictionary] = []
			enemies.assign(encounter.enemy_units)
			var props: Array[Dictionary] = []
			for vehicle: Dictionary in encounter.vehicles.values():
				if not vehicle.is_empty():
					props.append(vehicle)
			layout.place_encounter(players, enemies, encounter.objective, board)
			layout.place_decorative_vehicles(props, players, enemies, encounter.objective, board)
			var occupied: Array[Vector2i] = [encounter.objective.cell]
			for unit in players + enemies:
				occupied.append(unit.position)
			for vehicle in props:
				var cell: Vector2i = vehicle.position
				assert(not board.is_wall(cell) and not occupied.has(cell))
				props_checked += 1
				if not layout._has_vehicle_spawn_clearance(cell, occupied, board):
					tight += 1
					print("TIGHT_VEHICLE_PLACEMENT ", file, " ", case_seed, " ",
						vehicle.get("visual_asset", vehicle.get("vehicle_key", "")), " ", cell)
				occupied.append(cell)
	board.free()
	print("EXTERIOR_VEHICLE_PLACEMENT maps=", maps_checked, " props=", props_checked, " tight=", tight)
	assert(maps_checked > 0 and props_checked > 0 and tight == 0)
