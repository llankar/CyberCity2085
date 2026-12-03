extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] == "--reduced"),
		"Expected catalogue, evidence directory and optional reduced motion flag")
	var catalogue := args[0]
	var output := args[1]
	for suit: String in ["power_armor", "power_armor_heavy"]:
		if not await check_suit(catalogue, output, suit, "--reduced" in args):
			quit(1)
			return
	print("NATIVE_SERVO_PUNCH_PASS")
	quit()

func check_suit(catalogue: String, output: String, suit: String, reduced: bool) -> bool:
	root.size = Vector2i(1920, 1080)
	const MAP := "wasteland_outdoor_11_convoy_crossing"
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": reduced},
		"map": {"path": "assets/maps/%s.png" % MAP, "environment": "wasteland",
			"model_3d": catalogue.path_join("maps_3d/%s.glb" % MAP)},
		"mission": {"title": "Servo Punch – native combat", "starting_enemy_count": 1, "risk_level": 3},
		"support_assets": [{"id": "mantis", "name": "Mantis", "asset_type": "power_armor", "hp": 40, "aim": 100, "action_points": 4, "visual_asset": suit}],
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

	var attacker: Dictionary = scene.player_units[0]
	var origin: Vector2i = attacker.position
	var enemy: Dictionary = scene.enemy_units[0]
	var cells: Array[Vector2i] = []
	for cell in board.reachable_cells(origin, 2):
		if absi(cell.x - origin.x) + absi(cell.y - origin.y) == 1 and board.has_los(origin, cell, []):
			cells.append(cell)
	assert(not cells.is_empty(), "Expected an adjacent open attack cell")
	enemy.merge({"position": cells[0], "hp": 100, "max_hp": 100, "visual_asset": "enemy_grunt"}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	var model: Node3D = board._actor_models.p0.model
	var animation: AnimationPlayer = model.get_meta("animation_player")
	assert(board._actor_scenes.get("individual/" + suit) != null)
	var recipient = scene._unit_tokens.e0
	var contacts: Array[float] = []
	var record_contact := func(event: String):
		if event == "hit_organic":
			contacts.append(animation.current_animation_position if animation.current_animation == "Melee" else 0.0)
	root.get_node("CombatSignals").audio_event.connect(record_contact)
	if DisplayServer.get_name() != "headless":
		for frame in range(20):
			await RenderingServer.frame_post_draw
	var ap: int = attacker.ap
	# Hit chance is capped, so choose a repeatable successful roll.
	var chance: float = scene._player_hit_chance(attacker, enemy, "MELEE", "Servo Punch")
	var roll_seed := 1
	seed(roll_seed)
	while roll_seed < 100 and randf() * 100.0 >= chance:
		roll_seed += 1
		seed(roll_seed)
	seed(roll_seed)
	scene._attack_enemy(0, "Servo Punch")
	assert(attacker.ap == ap - 1 and enemy.hp < 100 and enemy.hp > 0)
	if not reduced:
		assert(recipient.displayed_hp() == 100 and contacts.is_empty())
	await process_frame
	board.sync_environment_actors(scene._unit_tokens, "p0")
	if (animation.current_animation == "Melee") == reduced:
		push_error("%s played %s: %s" % [suit, animation.current_animation, scene.status_line])
		return false
	if not reduced:
		assert(is_equal_approx(animation.get_playing_speed(), 2.0))
		await create_timer(0.35).timeout
		await process_frame
		assert(contacts.size() == 1 and absf(contacts[0] - 0.633) < 0.10, str(contacts))
	assert(contacts.size() == 1 and recipient.displayed_hp() == enemy.hp)
	assert(scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "impact_organic"))
	assert(not scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "melee"))
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(suit + ".png")) == OK)
	root.get_node("CombatSignals").audio_event.disconnect(record_contact)
	print("SERVO_CONTACT ", suit, " reduced=", reduced, " clip_seconds=", contacts[0])
	scene.queue_free()
	await process_frame
	return true
