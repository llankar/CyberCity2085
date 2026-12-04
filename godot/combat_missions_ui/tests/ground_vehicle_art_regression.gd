extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() == 2:
		quit(0 if await verify_native_faction_vehicles(args[0], args[1]) else 1)
		return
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
			assert(original.enemy_vehicle.visual_asset == "vehicle_terrestrial_military_01_battle_tank")
			enemy["visual_asset"] = original.enemy_vehicle.visual_asset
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


func verify_native_faction_vehicles(catalogue: String, output: String) -> bool:
	const MAP_ID := "city_district_civic_center"
	const CASES := [
		[MAP_ID, "corp_37", 3, "vehicle_terrestrial_military_03_apc"],
		[MAP_ID, "corp_samurai", 3, "vehicle_terrestrial_military_01_battle_tank"],
		[MAP_ID, "raider", 3, "vehicle_terrestrial_civil_07_cargo_hauler"],
		["wasteland_outdoor_08_wrecked_highway", "corp_samurai", 5, "vehicle_terrestrial_military_08_mine_clearer"],
		["wasteland_outdoor_11_convoy_crossing", "corp_samurai", 5, "vehicle_terrestrial_military_09_anti_air_truck"],
	]
	var maps = JSON.parse_string(FileAccess.get_file_as_string(catalogue.path_join("maps_3d.json")))
	root.size = Vector2i(1920, 1080)
	for row in CASES:
		var map_id: String = row[0]
		var faction: String = row[1]
		var expected: String = row[3]
		var tag := faction if map_id == MAP_ID else map_id
		var model_path := catalogue.path_join(str(maps[map_id]))
		var handoff := output.path_join(tag + ".json")
		var file := FileAccess.open(handoff, FileAccess.WRITE)
		file.store_string(JSON.stringify({
			"asset_base_dir": catalogue,
			"audio": {"enabled": false},
			"map": {"path": "assets/maps/%s.png" % map_id,
				"environment": "wasteland" if map_id.begins_with("wasteland_") else "city", "model_3d": model_path},
			"mission": {"title": "Faction vehicle / " + faction, "enemy_theme": faction, "risk_level": row[2]},
			"squad": [{"name": "Rook", "role": "samurai", "visual_asset": "agent_samurai",
				"portrait_path": "assets/ui/portraits/agent_male_14.png", "hp": 56, "max_hp": 56}],
		}))
		file.close()
		seed(42)
		var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
		combat.handoff_path = handoff
		root.add_child(combat)
		await process_frame
		var field = combat._battlefield
		var staged_actors := OS.get_environment("CYBERCITY_TEST_ACTOR_ROOT")
		if not staged_actors.is_empty():
			field.sync_environment_actors({}, "")
			field._actor_root = staged_actors
			field._actor_scenes.clear()
		field.sync_environment_actors(combat._unit_tokens, "p0")
		var index: int = combat.vehicle_units.find_custom(
			func(vehicle): return vehicle.get("vehicle_key") == "vehicle_enemy_" + faction)
		var key := "v%d" % index
		var actor: Node3D = field._actor_models.get(key, {}).get("model")
		if not field.has_environment_model() or index < 0 or not is_instance_valid(actor) \
				or combat.vehicle_units[index].visual_asset != expected \
				or actor.get_meta("catalogue_model_key") != "individual/" + expected \
				or combat._unit_tokens[key].model_body_visible:
			push_error("Expected native faction vehicle for %s (map=%s, index=%d, model=%s, vehicles=%s)" % [
				faction, field.has_environment_model(), index,
				actor.get_meta("catalogue_model_key") if is_instance_valid(actor) else "", combat.vehicle_units])
			return false
		var vehicle_token = combat._unit_tokens[key]
		assert(not vehicle_token._uses_grounding_shadow(), "Native vehicles use the 3D shadow")
		vehicle_token.model_body_visible = true
		assert(vehicle_token._uses_grounding_shadow(), "Sprite vehicles retain their contact shadow")
		vehicle_token.model_body_visible = false
		var textured := actor.find_children("*", "MeshInstance3D", true, false).any(
			func(mesh: MeshInstance3D) -> bool:
				if mesh.mesh == null:
					return false
				for surface in mesh.mesh.get_surface_count():
					var material := mesh.get_active_material(surface) as BaseMaterial3D
					if material != null and material.roughness_texture != null and material.metallic_texture != null:
						return true
				return false)
		if not textured:
			push_error("Missing native surface texture for " + faction)
			return false
		var cell: Vector2i = combat.vehicle_units[index].position
		var visible_cells := {}
		for x in range(maxi(0, cell.x - 4), mini(field.GRID_COLS, cell.x + 5)):
			for y in range(maxi(0, cell.y - 4), mini(field.GRID_ROWS, cell.y + 5)):
				visible_cells[Vector2i(x, y)] = true
		for angle in range(4):
			if angle > 0:
				combat._pending_camera_rotation = 1
				combat._apply_pending_camera_rotation()
			field.set_fog(visible_cells, {})
			field.sync_environment_actors(combat._unit_tokens, "p0")
			combat._camera.zoom = Vector2.ONE * combat._close_zoom()
			combat._camera.position = field.cell_to_world(cell)
			combat._camera.force_update_scroll()
			# Let the native viewport settle at the new tactical zoom.
			await process_frame
			await RenderingServer.frame_post_draw
			var capture := output.path_join("%s-%d.png" % [tag, angle])
			if not actor.visible or root.get_texture().get_image().save_png(capture) != OK:
				push_error("Could not capture faction vehicle for %s at angle %d" % [faction, angle])
				return false
		print("NATIVE_FACTION_VEHICLE ", faction, " ", cell, " ", actor.get_meta("catalogue_model_key"))
		if faction == "corp_37" and (not verify_target_cutaway(combat) or not await capture_facade_cutaway(combat, output)):
			return false
		combat.queue_free()
		await process_frame
	print("NATIVE_FACTION_VEHICLES_PASS")
	return true


func verify_target_cutaway(combat) -> bool:
	var field = combat._battlefield
	var camera: Camera3D = field._environment_view.get_camera_3d()
	var target = combat._unit_tokens.e0
	var model: Node3D = field._actor_models.e0.model
	var body_bounds: AABB = model.get_meta("actor_bounds")
	var focus := model.to_global(body_bounds.get_center())
	var foreground := focus + camera.global_basis.z * 2.0
	var wall := Node3D.new()
	field._environment_view.add_child(wall)
	field._occluders.append({"group": wall, "bounds": [AABB(foreground - Vector3.ONE * 0.1, Vector3.ONE * 0.2)]})
	target.visible = true
	target.set_targeted(true)
	field.sync_environment_actors(combat._unit_tokens, "p0")
	var cut_while_targeted := not wall.visible
	target.set_targeted(false)
	field.sync_environment_actors(combat._unit_tokens, "p0")
	var restored_while_untargeted := wall.visible
	target.set_targeted(true)
	target.visible = false
	field.sync_environment_actors(combat._unit_tokens, "p0")
	if not cut_while_targeted or not restored_while_untargeted or not wall.visible:
		push_error("Foreground cutaway must follow visible selected enemies only")
		return false
	print("NATIVE_VISIBLE_TARGET_CUTAWAY_PASS")
	return true


func capture_facade_cutaway(combat, output: String) -> bool:
	var field = combat._battlefield
	field._occluders.pop_back().group.queue_free() # Remove the synthetic test box.
	var token = combat._unit_tokens.e0
	var camera: Camera3D = field._environment_view.get_camera_3d()
	var actor: Node3D = field._actor_models.e0.model
	var bounds: AABB = actor.get_meta("actor_bounds")
	var cell := Vector2i(-1, -1)
	var facade: Node3D
	token.visible = true
	token.set_targeted(false)
	field.sync_environment_actors(combat._unit_tokens, "p0")
	for y in range(3, field.GRID_ROWS - 3):
		for x in range(3, field.GRID_COLS - 3):
			var candidate := Vector2i(x, y)
			if field.is_wall(candidate) or candidate == combat.player_units[0].position:
				continue
			token.position = field.cell_to_world(candidate)
			field.sync_environment_actor(combat._unit_tokens, "e0")
			var focus := actor.to_global(bounds.get_center())
			var origin := camera.project_ray_origin(camera.unproject_position(focus))
			for entry: Dictionary in field._occluders:
				if entry.group.visible and entry.bounds.any(func(box: AABB): return box.intersects_segment(origin, focus) != null):
					cell = candidate
					facade = entry.group
					break
			if facade != null:
				break
		if facade != null:
			break
	if facade == null:
		push_error("No native Civic Center facade intersects a target sightline")
		return false
	var visible_cells := {}
	for y in field.GRID_ROWS:
		for x in field.GRID_COLS:
			visible_cells[Vector2i(x, y)] = true
	field.set_fog(visible_cells, {})
	combat._camera.position = field.cell_to_world(cell)
	combat._camera.force_update_scroll()
	for targeted in [false, true, false]:
		token.set_targeted(targeted)
		field.sync_environment_actors(combat._unit_tokens, "p0")
		if facade.visible == targeted:
			push_error("The actual facade did not follow the selected target")
			return false
		await RenderingServer.frame_post_draw
		var capture := output.path_join("native-facade-%s.png" % ("targeted" if targeted else "untargeted"))
		if root.get_texture().get_image().save_png(capture) != OK:
			return false
	print("NATIVE_FACADE_TARGET_CUTAWAY_PASS ", facade.name, " ", cell)
	return true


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
