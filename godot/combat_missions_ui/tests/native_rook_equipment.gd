extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3 or (args.size() == 4 and args[3] in ["--plasma", "--overwatch", "--last-burst"]),
		"Expected handoff, actor directory, output directory and optional combat case")
	var reaction := "--overwatch" in args
	var last_burst := "--last-burst" in args
	var fire_action := "Plasma Burst" if args.size() == 4 else "Magnum Shot"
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
	assert(not adjacent.is_empty() and fire_action in rook.available_actions)
	var firing_cell: Vector2i = adjacent[0]
	if fire_action == "Plasma Burst":
		var origin: Vector2i = rook.position
		for cell: Vector2i in field.reachable_cells(origin, 6, occupied):
			var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
			if distance >= 4 and field.has_los(origin, cell, []):
				firing_cell = cell
				break
		assert(firing_cell != adjacent[0], "Plasma review needs a clear distant target")
	var hostile: Dictionary = scene.enemy_units[0]
	hostile.merge({"position": firing_cell, "hp": 70, "max_hp": 70}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	var fire_cost := scene._hud._action_btns[fire_action].get_node("ActionCost") as Label
	var caption := scene._hud._action_btns[fire_action].get_node("Caption") as Label
	assert(caption.text == fire_action.to_upper() and caption.get_theme_font_size("font_size") == 18)
	assert(caption.get_line_count() > 0 and caption.get_visible_line_count() == caption.get_line_count())
	assert(fire_cost.visible and fire_cost.text == "%d AP" % scene._action_ap_cost(fire_action))
	assert(not scene._hud._action_btns["Move"].get_node("ActionCost").visible)
	field.sync_environment_actors(scene._unit_tokens, "p0")
	var actor: Node3D = field._actor_models.p0.model
	assert(actor.get_meta("catalogue_model_key") == "individual/agent_samurai")
	assert(not actor.get_meta("drawn_equipment", []).is_empty())
	assert(not actor.get_meta("melee_equipment", []).is_empty())
	assert(actor.has_meta("weapon_muzzle_socket") or actor.has_meta("weapon_muzzle_skeleton"))
	if last_burst:
		for unit: Dictionary in scene.player_units:
			unit.ap = 0
		rook.ap = scene._action_ap_cost(fire_action)
	var ap: int = rook.ap
	scene._on_unit_clicked(0, false)
	if reaction:
		assert(scene._overwatch_weapon(rook) == fire_action)
		scene._execute_action("Overwatch")
		assert(scene.overwatch_indices == [0])
		var watch_button := scene._hud._action_btns["Overwatch"] as Button
		assert(watch_button.get_node("ActionCost").text == "0 AP")
		assert("Cancel overwatch" in watch_button.tooltip_text)
		scene._trigger_overwatch(0)
		assert(scene.overwatch_indices.is_empty())
		var reaction_events: int = scene.combat_log.count("Rook fires on overwatch.")
		assert(reaction_events == 1)
		scene._trigger_overwatch(0)
		assert(scene.combat_log.count("Rook fires on overwatch.") == reaction_events)
		assert(watch_button.get_node("ActionCost").text == "1 AP")
	else:
		scene._execute_action(fire_action)
		scene._on_unit_clicked(0, true)
	assert(rook.ap == ap - scene._action_ap_cost("Overwatch" if reaction else fire_action))
	if last_burst:
		if scene.turn_side == "player":
			scene._end_player_turn()
		scene.enemy_turn_timer = 0.0
		var token = scene._unit_tokens.e0
		var projectiles: Array = scene._visual_fx.effects.filter(
			func(effect: Dictionary): return effect.kind == "plasma")
		assert(projectiles.size() == 3 and scene._pending_player_impacts == 1)
		assert(projectiles.back().age < projectiles.front().age)
		assert(scene.turn_side == "enemy")
		await create_timer(0.30).timeout
		assert(scene._pending_player_impacts == 1 and not scene._enemy_handoff_pending)
		assert(not is_instance_valid(token._feedback_label))
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[2].path_join("burst-in-flight.png")) == OK)
		await create_timer(0.23).timeout
		assert(scene._pending_player_impacts == 0 and is_instance_valid(token._feedback_label))
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[2].path_join("burst-result.png")) == OK)
		print("NATIVE_ROOK_LAST_BURST_PASS")
		quit()
		return
	var player: AnimationPlayer = field.actor_animation_player("p0")
	var carbine: Array = actor.get_meta("carbine_equipment", [])
	var uses_carbine := fire_action == "Plasma Burst"
	if uses_carbine:
		assert(not carbine.is_empty(), "Plasma Burst must use the authored carbine")
	var fire_clip := "CarbineFire" if uses_carbine else "Shoot"
	var deadline := Time.get_ticks_msec() + 1000
	while player.assigned_animation != fire_clip and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(player.assigned_animation == fire_clip)
	var muzzle: Vector2 = field.weapon_muzzle_position("p0", scene._unit_tokens)
	assert(muzzle.is_finite())
	if uses_carbine:
		var projectile: Dictionary = scene._visual_fx.effects.filter(
			func(effect: Dictionary): return effect.kind == "plasma").front()
		assert(muzzle.distance_to(projectile.from) < 0.5, "Effect must start at the carbine muzzle")
	assert(actor.get_meta("drawn_equipment").all(func(part: Node3D): return part.is_visible_in_tree() != uses_carbine))
	assert(carbine.all(func(part: Node3D): return part.is_visible_in_tree() == uses_carbine))
	assert(actor.get_meta("melee_equipment").all(func(part: Node3D): return not part.is_visible_in_tree()))
	# Let the live firing animation reach its authored contact pose before sampling it.
	while player.current_animation == fire_clip and player.current_animation_position < 0.22 \
			and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(player.current_animation == fire_clip)
	var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var right := skeleton.find_bone("DEF-hand.R")
	var left := skeleton.find_bone("DEF-hand.L")
	assert(right >= 0 and left >= 0)
	var hand_distance := skeleton.get_bone_global_pose(right).origin.distance_to(
		skeleton.get_bone_global_pose(left).origin)
	var support := actor.find_child("CarbineSupportStudy", true, false) as Node3D
	if support == null or (not uses_carbine and not carbine.is_empty()):
		assert(hand_distance < 0.12, "The support hand must reach the firing hand at contact")
	else:
		var wrist := skeleton.to_global(skeleton.get_bone_global_pose(left).origin)
		var support_gap := skeleton.to_local(wrist).distance_to(skeleton.to_local(support.global_position))
		assert(support_gap < 0.05, "The support hand must reach the carbine grip at contact")
		print("ROOK_CARBINE_SUPPORT_GAP ", support_gap)
	print("ROOK_FIRE_POSE time=", player.current_animation_position, " hand_distance=", hand_distance)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.position = field.actor_body_center("p0")
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[2].path_join(fire_action.to_lower().replace(" ", "-") + ".png")) == OK)
	var fire_ap: int = ap - rook.ap
	await create_timer(0.65).timeout
	if firing_cell != adjacent[0]:
		hostile.position = adjacent[0]
		scene._spawn_all_tokens()
		scene._update_player_visibility()
		scene._sync_display()
		field.sync_environment_actors(scene._unit_tokens, "p0")
		actor = field._actor_models.p0.model
		player = field.actor_animation_player("p0")
	ap = rook.ap
	var melee_action := "Katana Slash" if "Katana Slash" in rook.available_actions else "Silent Kill"
	assert(melee_action in rook.available_actions)
	scene._execute_action(melee_action)
	scene._on_unit_clicked(0, true)
	assert(rook.ap == ap - scene._action_ap_cost(melee_action))
	var melee_effect := "knife" if melee_action == "Silent Kill" else "melee"
	var melee_effects: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == melee_effect)
	assert(not melee_effects.is_empty())
	assert(melee_effects.back().from.is_equal_approx(field.actor_body_center("p0")))
	assert(melee_effects.back().to.is_equal_approx(field.actor_body_center("e0")))
	if not await capture_pose(player, "Melee", 0.5, args[2].path_join(melee_action.to_lower().replace(" ", "-") + ".png")):
		quit(1)
		return
	var knife: Array = actor.get_meta("knife_equipment", [])
	var uses_knife := melee_action == "Silent Kill"
	if uses_knife:
		assert(not knife.is_empty(), "Silent Kill must draw the Mono-Knife")
	assert(knife.all(func(part: Node3D): return part.is_visible_in_tree() == uses_knife))
	assert(actor.get_meta("melee_equipment").all(func(part: Node3D): return part.is_visible_in_tree() != uses_knife))
	assert(actor.get_meta("drawn_equipment").all(func(part: Node3D): return not part.is_visible_in_tree()))
	assert(actor.get_meta("carbine_equipment", []).all(func(part: Node3D): return not part.is_visible_in_tree()))
	await create_timer(0.55).timeout
	rook.hp = int(rook.max_hp) - 4
	scene._sync_display()
	ap = rook.ap
	scene._execute_action("Trauma Patch")
	assert(rook.hp == rook.max_hp and rook.ap == ap - 1)
	if not await capture_pose(player, "MedicalAid", 0.25, args[2].path_join("trauma-patch.png")):
		quit(1)
		return
	assert(actor.get_meta("melee_equipment").all(func(part: Node3D): return not part.is_visible_in_tree()))
	assert(knife.all(func(part: Node3D): return not part.is_visible_in_tree()))
	assert(actor.get_meta("drawn_equipment").all(func(part: Node3D): return not part.is_visible_in_tree()))
	print("NATIVE_ROOK_EQUIPMENT_PASS action=", fire_action, " overwatch=", reaction,
		" fire_ap=", fire_ap, " muzzle=", muzzle, " heal=4")
	quit()


func capture_pose(player: AnimationPlayer, clip: String, sample_time: float, output: String) -> bool:
	var deadline := Time.get_ticks_msec() + 1500
	while Time.get_ticks_msec() < deadline:
		await RenderingServer.frame_post_draw
		if player.current_animation == clip and player.current_animation_position >= sample_time:
			return root.get_texture().get_image().save_png(output) == OK
	push_error("Expected %s at %.2f seconds" % [clip, sample_time])
	return false
