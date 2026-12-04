extends SceneTree
## Compare two deployments against the same target using the live turn controller.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 4 or (args.size() == 5 and args[4] in ["--servo", "--salvo"]),
		"Expected handoff, output, seed, hostile visual ID and optional --servo or --salvo")
	var servo := "--servo" in args
	var salvo := "--salvo" in args
	var attack := "Servo Punch" if servo else ("Missile Salvo" if salvo else "Rifle Burst")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == 1 and scene.enemy_units.size() == 1)
	var actor: Dictionary = scene.player_units[0]
	assert(attack in actor.available_actions)
	if servo:
		var reference := Image.new()
		assert(reference.load_svg_from_string(FileAccess.get_file_as_string("res://icons/servo_punch.svg"), 2.0) == OK)
		var glyph: TextureRect = scene._hud._action_btns[attack].get_node("Glyph")
		assert(glyph.texture.get_image().get_data() == reference.get_data())
	var hostile: Dictionary = scene.enemy_units[0]
	var origin: Vector2i = actor.position
	var target := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, 4):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) == 4 and board.has_los(origin, cell, []):
			target = cell
			break
	assert(target.x >= 0)
	hostile.merge({"position": target, "hp": 28, "max_hp": 28, "defense": 6, "aim": 5,
		"enemy_subtype": "grunt", "visual_asset": args[3]}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for key in ["p0", "e0"]:
		var model: Node3D = board._actor_models[key].model
		assert(model.get_meta("catalogue_model_key") == "individual/" + str(scene._unit_tokens[key].unit_data.visual_asset))
	scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(target), 0.5)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	print("MATCHED_START ", origin, " -> ", target, " aim=", actor.aim, " ap=", actor.ap,
		" rifle_odds=", scene._player_hit_chance(actor, hostile, "FIRE", "Rifle Burst"))
	seed(int(args[2]))
	var shots := 0
	var hits := 0
	var move_ap := 0
	var checked_empty := false
	while not scene.battle_ended and scene.turn_number <= 12:
		if scene.turn_side != "player":
			await process_frame
			continue
		var attack_cost: int = scene._action_ap_cost(attack)
		if actor.ap < attack_cost or not scene._is_enemy_visible_to_player(0):
			scene._end_player_turn()
			continue
		var before_ap: int = actor.ap
		var before_hp: int = hostile.hp
		if salvo and actor.get("missiles_remaining", -1) == 0 and not checked_empty:
			assert("Missile Salvo" not in actor.available_actions)
			assert(not scene._hud._action_btns["Missile Salvo"].visible)
			scene.selected_action = "Missile Salvo"
			scene._apply_missile_salvo(hostile.position)
			assert(actor.ap == before_ap and hostile.hp == before_hp and scene.status_line == "No missiles remaining.")
			checked_empty = true
			salvo = false
			attack = "Rifle Burst"
			continue
		if servo:
			var offset: Vector2i = hostile.position - actor.position
			if absi(offset.x) + absi(offset.y) > 1:
				var route: Array[Vector2i] = board.find_path(actor.position, hostile.position)
				var steps := mini(scene._player_move_budget(actor), route.size() - 2)
				assert(steps > 0, "Expected a legal route to melee range")
				scene._execute_action("Move")
				scene._on_cell_clicked(route[steps])
				assert(actor.position == route[steps] and actor.ap == before_ap - steps, scene.status_line)
				move_ap += steps
				while scene._unit_tokens.p0.is_moving():
					await process_frame
				continue
		if salvo:
			if actor.has("missiles_remaining"):
				var button: Button = scene._hud._action_btns["Missile Salvo"]
				var ammo := button.get_node("Ammo") as Label
				var remaining: int = actor.missiles_remaining
				assert(ammo.visible and ammo.text == "×%d" % remaining)
				assert(button.tooltip_text.ends_with("Missiles remaining: %d" % remaining))
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(args[1].path_join("salvo-stock-%d.png" % remaining)) == OK)
			scene._execute_action(attack)
			scene._on_cell_clicked(hostile.position, true)
		else:
			scene._attack_enemy(0, attack)
		assert(actor.ap == before_ap - attack_cost, scene.status_line)
		shots += 1
		hits += int(hostile.hp < before_hp)
		if shots == 1:
			await create_timer(0.18).timeout
			await RenderingServer.frame_post_draw
			var filename := "first-" + attack.to_lower().replace(" ", "-") + ".png"
			assert(root.get_texture().get_image().save_png(args[1].path_join(filename)) == OK)
		while scene._pending_player_impacts > 0:
			await process_frame
	assert(scene.battle_ended, "Duel exceeded twelve turns")
	print("MATCHED_DUEL_PASS action=", attack, " turns=", scene.turn_number,
		" attempts=", shots, " hits=", hits, " move_ap=", move_ap,
		" player_hp=", actor.hp, " enemy_hp=", hostile.hp, " empty_checked=", checked_empty)
	quit()
