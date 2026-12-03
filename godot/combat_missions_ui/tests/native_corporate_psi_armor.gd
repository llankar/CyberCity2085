extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3, "Expected candidate root, faction and Convoy Crossing GLB")
	var output := args[0]
	var faction := args[1]
	var ids: Array[String] = []
	for role in ["commander", "psi"]:
		ids.append("enemy_%s_power_armor_%s" % [faction, role])
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	root.size = Vector2i(1920, 1080)
	var fixture := output.path_join("handoff.json")
	var file := FileAccess.open(fixture, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"map": {"path":"assets/maps/wasteland_outdoor_11_convoy_crossing.png", "environment":"wasteland",
			"model_3d":args[2]},
		"mission":{"title":"Convoy Crossing", "enemy_theme":"robot", "risk_level":10},
		"squad":[{"name":"Rook","role":"samurai","hp":30,"max_hp":30}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = fixture
	root.add_child(scene)
	await create_timer(1.0).timeout
	var board = scene._battlefield
	board._actor_root = output
	board._actor_scenes.clear()
	assert(board.has_environment_model())
	var origin: Vector2i = scene.player_units[0].position
	var offsets := [Vector2i(2,0), Vector2i(0,2), Vector2i(3,1), Vector2i(1,3)]
	scene.vehicle_units.clear()
	scene.enemy_units.clear()
	for i in ids.size():
		scene.enemy_units.append({"name":ids[i], "role":"enemy", "kind":"enemy",
			"visual_asset":ids[i], "enemy_theme":"robot", "enemy_subtype":"heavy",
			"position":origin + offsets[i], "is_giant":false, "size_scale":0.82,
			"hp":72, "max_hp":72, "ap":4, "initiative":5, "defense":6, "status_effects":[]})
	scene._spawn_all_tokens()
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.position = board.cell_to_world(origin + Vector2i(1,1))
	scene._camera.force_update_scroll()
	scene._sync_display()
	await create_timer(1.0).timeout
	for i in ids.size():
		var key := "e%d" % i
		assert(board._actor_scenes.get("individual/" + ids[i]) != null and not scene._unit_tokens[key].model_body_visible)
		assert(board._actor_models[key].model.get_meta("animation_player").has_animation("Walk"))
	await RenderingServer.frame_post_draw
	var error := root.get_texture().get_image().save_png(output.path_join("power-armor-%s-1080p.png" % faction))
	scene._audio.stop_playback()
	scene.queue_free()
	await create_timer(.15).timeout
	print("NATIVE_CORPORATE_PSI_ARMOR_CAPTURE ", error)
	quit(0 if error == OK else 1)



