extends SceneTree

const ACTORS := {
	"heavy": "enemy_giant_robot_13_salvage_warbot",
	"sniper": "enemy_sniper",
	"psi": "enemy_psi",
}

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() in [2, 3], "Expected catalogue, evidence directory and optional render mode")
	var catalogue := args[0]
	var output := args[1]
	root.size = Vector2i(1920, 1080)
	const MAP_ID := "wasteland_outdoor_11_convoy_crossing"
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": false},
		"map": {"path": "assets/maps/%s.png" % MAP_ID, "environment": "wasteland",
			"model_3d": catalogue.path_join("maps_3d/%s.glb" % MAP_ID)},
		"mission": {"title": "Mixed enemy phase", "starting_enemy_count": 12, "risk_level": 3},
		"support_assets": [{"id": "phantom", "name": "Phantom", "asset_type": "support_robot", "hp": 2000, "max_hp": 2000, "visual_asset": "robot_support"}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model())
	board._actor_root = catalogue.path_join("actors_3d")
	board._actor_scenes.clear()
	var origin: Vector2i = scene.player_units[0].position
	var enemies: Array[Dictionary] = []
	var roles := ACTORS.keys()
	for cell: Vector2i in board.reachable_cells(origin, 14):
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		if distance < 7 or distance > 13 or not board.has_los(origin, cell, []):
			continue
		var role: String = roles[enemies.size() % roles.size()]
		var unit: Dictionary = scene.enemy_units[0].duplicate(true)
		unit.merge({"position": cell, "enemy_subtype": role, "enemy_theme": "corp_37", "visual_asset": ACTORS[role]}, true)
		enemies.append(unit)
		if enemies.size() == 12:
			break
	assert(enemies.size() == 12)
	scene.enemy_units.assign(enemies)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for index in roles.size():
		assert(board._actor_scenes.get("individual/" + ACTORS[roles[index]]) != null)
	assert(board._actor_scenes.get("individual/robot_support") != null)
	await RenderingServer.frame_post_draw
	for entry: Dictionary in board._actor_models.values():
		assert(not entry.token._art_sprite.visible and not entry.token._cast_shadow.visible)
	var render_mode := args[2] if args.size() == 3 else "baseline"
	match render_mode:
		"baseline":
			pass
		"no_actor_fog_prepass":
			var fog_priority: int = board.NATIVE_FOG_PRIORITY
			for entry: Dictionary in board._actor_models.values():
				for mesh: MeshInstance3D in entry.model.find_children("*", "MeshInstance3D", true, false):
					for surface in mesh.mesh.get_surface_count():
						var overlay := mesh.get_surface_override_material(surface) as BaseMaterial3D
						if (overlay != null and overlay.render_priority == fog_priority + 1
								and overlay.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS):
							mesh.set_surface_override_material(surface, null)
		"no_shadows":
			var viewport: SubViewport = board._environment_view
			for light in viewport.find_children("*", "DirectionalLight3D", true, false):
				light.shadow_enabled = false
		"no_actor_meshes":
			for entry: Dictionary in board._actor_models.values():
				for mesh in entry.model.find_children("*", "MeshInstance3D", true, false):
					mesh.layers = 0
		"no_actor_animation":
			for entry: Dictionary in board._actor_models.values():
				var player := entry.model.get_meta("animation_player", null) as AnimationPlayer
				if player != null:
					player.active = false
		"no_effects":
			scene._visual_fx.hide()
		"no_3d":
			board._environment_view.disable_3d = true
		"no_prop_occlusion":
			scene.environment_depth_enabled = false
		"no_hud_animation":
			scene._hud.set_process(false)
		"no_hud_drawing":
			scene._hud_layer.hide()
		_:
			push_error("Unknown render mode: " + render_mode)
			quit(1)
			return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	print("PROFILE_MODE ", render_mode, " native_viewport=", board._environment_view.size,
		" actor_count=", board._actor_models.size(), " visible=",
		board._actor_models.values().filter(func(entry: Dictionary) -> bool: return entry.model.visible).size())
	for sample in 3:
		seed(1)
		var frames: Array[float] = []
		var start := Time.get_ticks_usec()
		var last := start
		var dispatch := 0
		var dispatch_cpu_ms := 0.0
		var dispatch_frame_ms := 0.0
		var longest_other_frame_ms := 0.0
		var turn: int = scene.turn_number
		scene._end_player_turn()
		assert(is_equal_approx(scene.enemy_turn_timer, 0.45))
		# Hold automatic dispatch until the next rendered frame following the intro.
		scene.enemy_turn_timer = 60.0
		await create_timer(scene.enemy_turn_duration).timeout
		await RenderingServer.frame_post_draw
		last = Time.get_ticks_usec()
		var dispatch_started := last
		scene.enemy_turn_timer = 0.0
		scene._resolve_enemy_turn()
		dispatch_cpu_ms = (Time.get_ticks_usec() - dispatch_started) / 1000.0
		while scene.turn_number == turn and Time.get_ticks_usec() - start < 5000000:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			frames.append((now - last) / 1000.0)
			if dispatch == 0:
				dispatch_frame_ms = (now - last) / 1000.0
			else:
				longest_other_frame_ms = maxf(longest_other_frame_ms, (now - last) / 1000.0)
			last = now
			if dispatch == 0 and scene.enemy_turn_timer <= 0.0:
				dispatch = now
		assert(dispatch > start and scene.turn_number == turn + 1)
		assert(dispatch_frame_ms >= dispatch_cpu_ms)
		assert(scene.player_units[0].hp == [1938, 1876, 1834][sample])
		print("POSITIONS ", scene.enemy_units.map(func(unit: Dictionary): return unit.position))
		frames.sort()
		print("PHASE ", sample, " duration_ms=", (last-start)/1000.0,
			" dispatch_ms=", (dispatch-start)/1000.0,
			" presentation_ms=", (last-dispatch)/1000.0,
			" p95_frame_ms=", frames[ceili(frames.size()*.95)-1],
			" max_frame_ms=", frames.back(), " dispatch_cpu_ms=", dispatch_cpu_ms,
			" dispatch_frame_ms=", dispatch_frame_ms, " longest_other_frame_ms=", longest_other_frame_ms, " HP=", scene.player_units[0].hp)
	print("NATIVE_ENEMY_PHASE_PROFILE_PASS")
	quit()
