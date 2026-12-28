extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] in ["--reduced", "--lethal", "--final", "--guard", "--robot-guard", "--arcade-armor"]),
		"Expected catalogue, evidence directory and optional scenario")
	var catalogue := args[0]
	var output := args[1]
	var scenario := args[2] if args.size() == 3 else ""
	var chassis := ["robot_combat", "robot_support"] if scenario == "--robot-guard" else ["power_armor", "power_armor_heavy"]
	if scenario == "--arcade-armor":
		chassis = ["arcade_tripo_power_armor"]
	for suit: String in chassis:
		if not await check_suit(catalogue, output, suit, scenario):
			quit(1)
			return
	print("NATIVE_SERVO_PUNCH_PASS")
	quit()

func check_suit(catalogue: String, output: String, suit: String, scenario: String) -> bool:
	var reduced := scenario == "--reduced"
	var lethal := scenario in ["--lethal", "--final"]
	var final := scenario == "--final"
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
		"mission": {"title": "Servo Punch – native combat", "starting_enemy_count": 1, "risk_level": 3,
			"objective_type": "eliminate"},
		"support_assets": [{"id": "mantis", "name": "Mantis", "asset_type": {"robot_combat": "combat_robot",
			"robot_support": "support_robot"}.get(suit, "power_armor"),
			"hp": 40, "aim": 100, "action_points": 4, "visual_asset": suit}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model())
	board._actor_root = OS.get_environment("CYBERCITY_TEST_ACTOR_ROOT")
	if board._actor_root.is_empty():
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
	var initial_hp := 3 if lethal else 100
	enemy.merge({"position": cells[0], "hp": initial_hp, "max_hp": initial_hp, "visual_asset": "enemy_grunt"}, true)
	scene.enemy_units.assign([enemy])
	if lethal and not final:
		for cell: Vector2i in board.reachable_cells(origin, 4):
			if cell != origin and cell != cells[0]:
				var reserve := enemy.duplicate(true)
				reserve.merge({"position": cell, "hp": 100, "max_hp": 100}, true)
				scene.enemy_units.append(reserve)
				break
		assert(scene.enemy_units.size() == 2)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	var model: Node3D = board._actor_models.p0.model
	var animation: AnimationPlayer = model.get_meta("animation_player")
	assert(board._actor_scenes.get("individual/" + suit) != null)
	if scenario in ["--guard", "--robot-guard"]:
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(suit + "-idle.png")) == OK)
		var before := int(attacker.defense)
		var guard_ap := int(attacker.ap)
		scene._on_action_pressed("Defend")
		await create_timer(0.35).timeout
		var drone := suit == "robot_support"
		assert(animation.assigned_animation == ("CoverStudyRotor" if drone else "CoverStudy"))
		if drone:
			assert(animation.is_playing() and animation.get_animation("CoverStudyRotor").loop_mode == Animation.LOOP_LINEAR)
		assert(attacker.ap == guard_ap - 1 and attacker.defense == before + 3)
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(suit + "-guard.png")) == OK)
		scene._on_action_pressed("Defend")
		board.sync_environment_actors(scene._unit_tokens, "p0")
		assert(animation.assigned_animation == ("Rotor_Spin" if drone else "Idle"))
		assert(attacker.ap == guard_ap - 1 and attacker.defense == before)
		scene.queue_free()
		await process_frame
		print("NATIVE_SUPPORT_GUARD_PASS ", suit)
		return true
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
	assert(attacker.ap == ap - 1 and enemy.hp < initial_hp and (enemy.hp == 0) == lethal)
	assert(not scene.battle_ended)
	if lethal:
		assert((scene.turn_side == "ended") == final)
	if not reduced:
		assert(recipient.displayed_hp() == initial_hp and contacts.is_empty())
		assert(recipient.visible and not recipient._death)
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
	assert(recipient._death == lethal)
	assert(scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "impact_organic"))
	assert(not scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "melee"))
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(suit + ".png")) == OK)
	if final:
		await create_timer(0.35).timeout
		await process_frame
		assert(scene.battle_ended and scene._results.visible)
	elif lethal:
		assert(not scene.battle_ended and scene.turn_side == "player" and scene._enemy_alive_count() == 1)
	root.get_node("CombatSignals").audio_event.disconnect(record_contact)
	print("SERVO_CONTACT ", suit, " scenario=", scenario, " clip_seconds=", contacts[0])
	scene.queue_free()
	await process_frame
	return true
