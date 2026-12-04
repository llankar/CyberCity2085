extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	var args := OS.get_cmdline_user_args()
	combat.handoff_path = args[0]
	root.size = Vector2i(1920, 1080)
	root.add_child(combat)
	await create_timer(0.20).timeout
	var field = combat._battlefield
	var index: int = combat.player_units.find_custom(
		func(unit): return unit.visual_asset == "agent_diverse_04_trench_sniper")
	assert(index >= 0)
	var key := "p%d" % index
	var actor: Node3D = field._actor_models[key].model
	var player: AnimationPlayer = field.actor_animation_player(key)
	var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var left := skeleton.find_bone("foot_l")
	var right := skeleton.find_bone("foot_r")
	var walk := player.get_animation("Walk")
	field._update_actor_clip(actor, "move", true)
	player.advance(0)
	var min_stride := INF
	var max_stride := -INF
	var max_width := 0.0
	var min_width := INF
	for phase in range(16):
		player.seek(walk.length * phase / 16.0, true)
		var left_foot := actor.to_local(skeleton.to_global(skeleton.get_bone_global_pose(left).origin))
		var right_foot := actor.to_local(skeleton.to_global(skeleton.get_bone_global_pose(right).origin))
		var stride := left_foot.x - right_foot.x
		min_stride = minf(min_stride, stride)
		max_stride = maxf(max_stride, stride)
		var width := right_foot.z - left_foot.z
		max_width = maxf(max_width, width)
		min_width = minf(min_width, width)
	var span := max_stride - min_stride
	print("LONGSHOT_STRIDE_TILES ", span, " STANCE_WIDTH_TILES ", min_width, " to ", max_width)
	var passed := span > 0.45 and min_width > 0.10 and max_width < 0.36
	combat.active_player_index = index
	combat.selected_action = "Move"
	combat._sync_display()
	var origin: Vector2i = combat.player_units[index].position
	var destination := origin
	for distance in [3, 2, 1]:
		for cell: Vector2i in field.move_range_cells:
			if cell.distance_to(origin) == distance and (cell.x == origin.x or cell.y == origin.y):
				destination = cell
				break
		if destination != origin:
			break
	if destination == origin:
		push_error("Longshot needs a reachable adjacent cell")
		quit(1)
		return
	combat._camera.position = field.cell_to_world(origin).lerp(field.cell_to_world(destination), 0.5)
	combat._camera.zoom = Vector2.ONE * combat._close_zoom()
	combat._camera.force_update_scroll()
	await create_timer(0.7).timeout
	var previous := actor.position
	combat._move_active_unit_to(destination)
	var followed := false
	for frame in range(12):
		await process_frame
		var travel := actor.position - previous
		if player.assigned_animation == "Walk" and travel.length_squared() > 0.001:
			followed = actor.basis.x.normalized().dot(travel.normalized()) > 0.99
			if followed and args.size() > 1 and DisplayServer.get_name() != "headless":
				await RenderingServer.frame_post_draw
				passed = root.get_texture().get_image().save_png(args[1]) == OK and passed
			break
	print("LONGSHOT_FOLLOWS_ROUTE ", followed)
	await create_timer(0.8).timeout
	quit(0 if passed and followed else 1)
