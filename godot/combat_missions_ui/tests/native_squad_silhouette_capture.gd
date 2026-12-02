extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected handoff path and evidence directory")
	var output := args[1]
	root.size = Vector2i(1920,1080)
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = args[0]
	root.add_child(combat)
	await create_timer(0.25).timeout
	var field = combat._battlefield
	assert(field.has_environment_model())
	assert(combat.player_units.size() > 0)
	for index in combat.player_units.size():
		var key := "p%d" % index
		var token = combat._unit_tokens[key]
		var expected: String = combat.player_units[index].visual_asset
		assert(token.visual_key == expected and field._actor_scenes.get("individual/" + expected) != null)
		var native_actor: Node3D = field._actor_models.get(key, {}).get("model")
		assert(is_instance_valid(native_actor) and native_actor.visible and not token.model_body_visible)
		if expected == "robot_support":
			assert(token.native_health_top < 0.0)
			var bar: Rect2 = token._health_bar_rect(false)
			assert(is_equal_approx(bar.position.y, token.native_health_top - 40.0 * token._screen_pixel().y))
		print("EXACT ", combat.player_units[index].name, " ", expected)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("deployment.png")) == OK)
	var center := Vector2.ZERO
	for index in combat.player_units.size():
		center += Vector2(combat._unit_tokens["p%d" % index].position)
	combat._camera.position = center / combat.player_units.size()
	combat._camera.zoom = Vector2.ONE * combat._close_zoom()
	combat._camera.force_update_scroll()
	await create_timer(0.25).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("close.png")) == OK)
	var started := Time.get_ticks_usec()
	for frame in range(120): await RenderingServer.frame_post_draw
	print("RENDER_MS ", (Time.get_ticks_usec() - started) / 120000.0)
	print("NATIVE_SQUAD_SILHOUETTE_CAPTURE_PASS")
	quit()
