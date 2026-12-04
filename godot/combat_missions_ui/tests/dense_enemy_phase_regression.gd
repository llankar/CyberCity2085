extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := args[0]
	var catalogue := args[1]
	var reduced := "--reduced" in OS.get_cmdline_user_args()
	var hit_target := ""
	var hit_option := args.find("--hit-target")
	if hit_option >= 0:
		assert(hit_option + 1 < args.size())
		hit_target = args[hit_option + 1]
	root.size = Vector2i(1920, 1080)
	var fixture := output.path_join("handoff.json")
	var file := FileAccess.open(fixture, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false}, "accessibility": {"reduced_motion": reduced},
		"map": {"path":"assets/maps/city_interior_server_room.png", "environment":"city",
			"model_3d":catalogue.path_join("maps_3d/city_interior_server_room.glb")},
		"mission":{"title":"Breach the AI Node Cache", "id":"sm_act4_archive", "enemy_theme":"corp_samurai_robot", "risk_level":9, "objective_type":"sabotage"},
		"squad":[{"name":"Rook","role":"samurai","hp":200,"max_hp":200,"visual_asset":hit_target}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = fixture
	root.add_child(scene)
	await create_timer(.12).timeout
	var board = scene._battlefield
	board._actor_root = catalogue.path_join("actors_3d")
	assert(board.has_environment_model())
	var origin: Vector2i = scene.player_units[0].position
	var heavy: Dictionary = {}
	for unit: Dictionary in scene.enemy_units:
		if unit.get("visual_asset") == "enemy_giant_robot_02_quadruped_siege":
			heavy = unit
			break
	assert(not heavy.is_empty())
	var starts: Array[Vector2i] = []
	var candidates: Array[Vector2i] = board.reachable_cells(origin, 6)
	var units: Array[Dictionary] = []
	var ids := ["enemy_giant_robot_06_flame_unit", "enemy_giant_robot_05_railgun_sniper", "enemy_giant_robot_18_anti_air", "enemy_giant_robot_03_missile_artillery", "enemy_giant_robot_16_twin_cannon", "enemy_giant_robot_01_assault_mech"]
	for candidate in candidates:
		var distance := absi(candidate.x-origin.x) + absi(candidate.y-origin.y)
		if distance >= 1 and distance <= 5 and board.has_los(candidate, origin, []) and board.has_los(origin, candidate, []):
			starts.append(candidate)
			var unit := heavy.duplicate(true)
			unit["position"] = candidate
			unit["visual_asset"] = ids[units.size()]
			units.append(unit)
			if units.size() == ids.size(): break
	assert(units.size() == ids.size())
	scene.enemy_units.assign(units)
	scene.vehicle_units.clear()
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	if hit_target.is_empty():
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	else:
		scene._frame_squad()
	scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(starts.back()), 0.5)
	scene._camera.force_update_scroll()
	await create_timer(.15).timeout
	for index in ids.size():
		var model: Node3D = board._actor_models.get("e%d" % index, {}).get("model")
		assert(is_instance_valid(model) and model.get_meta("catalogue_model_key") == "individual/" + ids[index])
	if not hit_target.is_empty():
		var model: Node3D = board._actor_models.get("p0", {}).get("model")
		assert(is_instance_valid(model) and model.get_meta("catalogue_model_key") == "individual/" + hit_target)
	var turn: int = scene.turn_number
	seed(1)
	scene._end_player_turn()
	var first_turn: float = scene.elapsed_time
	var fire_times: Array[float] = []
	var fire_origins := {}
	var hit_times: Array[float] = []
	var hit_actions: Array[String] = []
	root.get_node("CombatSignals").audio_event.connect(func(key: String):
		if key in ["hit_organic", "miss"]:
			hit_times.append(scene.elapsed_time-first_turn)
			if key == "hit_organic": hit_actions.append(scene._unit_tokens.p0.model_action)
	)
	var captured_hit := false
	while scene.turn_number == turn and scene.elapsed_time-first_turn < 8:
		await process_frame
		# Each shooter has a distinct origin. Launch audio is optional for rockets.
		for effect: Dictionary in scene._visual_fx.effects:
			if effect.kind in ["fire", "rail", "rocket", "flame"] and not fire_origins.has(effect.from):
				fire_origins[effect.from] = true
				fire_times.append(scene.elapsed_time - first_turn - effect.age)
		if not reduced and not hit_target.is_empty() and not captured_hit:
			var animation: AnimationPlayer = board._actor_models.p0.model.get_meta("animation_player")
			if animation.current_animation == "Hit" and animation.current_animation_position >= 0.06:
				assert(not hit_times.is_empty())
				assert(scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "impact_organic"))
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join("agent-hit.png")) == OK)
				captured_hit = true
	var duration: float = scene.elapsed_time-first_turn
	print("DENSE_PHASE reduced=", reduced, " fires=", fire_times, " impacts=", hit_times, " duration=", duration, " hp=", scene.player_units[0].hp)
	assert(hit_times.size() == 6 and scene.turn_number == turn+1)
	assert(int(scene.player_units[0].hp) == 164)
	if not reduced and not hit_target.is_empty():
		assert(captured_hit and not hit_actions.is_empty() and hit_actions.all(func(action: String): return action == "hit"))
		var delay := hit_times[0] - fire_times[0]
		assert(absf(delay - preload("res://scripts/combat_visual_fx.gd").BALLISTIC_TRAVEL_TIME) < 0.06)
		print("NATIVE_AGENT_IMPACT_PASS ", hit_target, " first impact delay=", delay)
	if reduced:
		assert(fire_times.is_empty(), "Reduced motion suppresses projectile trails")
		assert(hit_times.back() - hit_times.front() < .03 and duration < 1.0)
	else:
		assert(fire_times.size() == 6)
		var spread: float = fire_times.back() - fire_times.front()
		assert(spread >= .47 and spread <= .56)
		assert(duration >= hit_times.back() and duration < 1.9)
	print("DENSE_PHASE_PASS")
	quit()
