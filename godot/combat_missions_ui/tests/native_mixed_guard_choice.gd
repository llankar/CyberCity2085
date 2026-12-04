extends SceneTree
## Compare how a sniper responds to an exposed or guarding frontline ally.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3 and args[2] in ["guard", "exposed"])
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == 2 and scene.enemy_units.size() == 1)
	var rook: Dictionary = scene.player_units[0]
	var robot: Dictionary = scene.player_units[1]
	var sniper: Dictionary = scene.enemy_units[0]
	var origin: Vector2i = rook.position
	var cells: Array[Vector2i] = board.reachable_cells(origin, 6)
	var staged := false
	for contact in cells:
		if distance(origin, contact) != 3 or not board.has_los(origin, contact, []):
			continue
		for flank in cells:
			if distance(contact, flank) == 4 and distance(origin, flank) <= 3 and board.has_los(contact, flank, []):
				sniper.position = contact
				robot.position = flank
				staged = true
				break
		if staged:
			break
	assert(staged)
	sniper.merge({"enemy_subtype": "sniper", "visual_asset": "enemy_sniper", "hp": 50, "max_hp": 50}, true)
	rook.defense = robot.defense
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for key in ["p0", "p1", "e0"]:
		assert(board._actor_models.has(key) and not scene._unit_tokens[key].model_body_visible)
	scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(sniper.position), .5)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()

	var guard := args[2] == "guard"
	var defense: int = rook.defense
	var ap: int = rook.ap
	var hp := [int(rook.hp), int(robot.hp)]
	var odds_before: float = scene._enemy_hit_chance(0, 0, "FIRE", 65.0)
	if guard:
		scene._execute_action("Defend")
		assert(rook.ap == ap - 1 and rook.defense == defense + 3 and 0 in scene.defend_indices)
		assert(is_equal_approx(scene._enemy_hit_chance(0, 0, "FIRE", 65.0), odds_before - 21.0))
	await create_timer(.35).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1]) == OK)
	var target: int = scene._select_visible_player_target(sniper, "sniper", 36)
	assert(target == (1 if guard else 0), "Expected guard to change the preferred target")
	seed(1)
	var started := Time.get_ticks_msec()
	scene._end_player_turn()
	while scene.turn_number < 2 and not scene.battle_ended and Time.get_ticks_msec() - started < 15000:
		await process_frame
	assert(scene.turn_number == 2 and scene.turn_side == "player")
	assert(scene.defend_indices.is_empty() and rook.defense == defense and rook.ap == ap)
	var losses := [hp[0] - int(rook.hp), hp[1] - int(robot.hp)]
	assert(losses[target] > 0 and losses[1 - target] == 0, "The sniper must hit the preferred target")
	print("MIXED_GUARD_PASS mode=", args[2], " target=", target,
		" damage=", losses, " enemy_phase_ms=", Time.get_ticks_msec() - started)
	quit()

func distance(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)
