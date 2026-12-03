extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3, "Expected handoff, candidate actor directory and output directory")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var field = scene._battlefield
	field._actor_root = args[1]
	field._actor_scenes.clear()
	field.sync_environment_actors({}, "")
	var rook: Dictionary = scene.player_units[0]
	var occupied: Array[Vector2i] = []
	for ally: Dictionary in scene.player_units:
		occupied.append(ally.position)
	var adjacent: Array[Vector2i] = field.reachable_cells(rook.position, 1, occupied)
	assert(not adjacent.is_empty() and "Magnum Shot" in rook.available_actions)
	var hostile: Dictionary = scene.enemy_units[0]
	hostile.position = adjacent[0]
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	field.sync_environment_actors(scene._unit_tokens, "p0")
	var actor: Node3D = field._actor_models.p0.model
	assert(actor.get_meta("catalogue_model_key") == "individual/agent_samurai")
	assert(not actor.get_meta("drawn_equipment", []).is_empty())
	assert(not actor.get_meta("melee_equipment", []).is_empty())
	assert(actor.has_meta("weapon_muzzle_socket") or actor.has_meta("weapon_muzzle_skeleton"))
	var ap: int = rook.ap
	scene._on_unit_clicked(0, false)
	scene._execute_action("Magnum Shot")
	scene._on_unit_clicked(0, true)
	assert(rook.ap == ap - scene._action_ap_cost("Magnum Shot"))
	var player: AnimationPlayer = field.actor_animation_player("p0")
	var deadline := Time.get_ticks_msec() + 1000
	while player.assigned_animation != "Shoot" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(player.assigned_animation == "Shoot")
	var muzzle: Vector2 = field.weapon_muzzle_position("p0", scene._unit_tokens)
	assert(muzzle.is_finite())
	assert(actor.get_meta("drawn_equipment").all(func(part: Node3D): return part.is_visible_in_tree()))
	assert(actor.get_meta("melee_equipment").all(func(part: Node3D): return not part.is_visible_in_tree()))
	player.pause()
	player.seek(0.22, true)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.position = field.actor_body_center("p0")
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[2].path_join("magnum-shot.png")) == OK)
	print("NATIVE_ROOK_EQUIPMENT_PASS magnum_ap=", ap - rook.ap, " muzzle=", muzzle)
	quit()
