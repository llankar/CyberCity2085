extends SceneTree
## Compare two deployments against the same target using the live turn controller.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 4, "Expected handoff, output, seed and hostile visual ID")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == 1 and scene.enemy_units.size() == 1)
	var actor: Dictionary = scene.player_units[0]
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
		" odds=", scene._player_hit_chance(actor, hostile, "FIRE", "Rifle Burst"))
	seed(int(args[2]))
	var shots := 0
	var hits := 0
	while not scene.battle_ended and scene.turn_number <= 12:
		if scene.turn_side != "player":
			await process_frame
			continue
		if actor.ap <= 0 or not scene._is_enemy_visible_to_player(0):
			scene._end_player_turn()
			continue
		var before_ap: int = actor.ap
		var before_hp: int = hostile.hp
		scene._attack_enemy(0, "Rifle Burst")
		assert(actor.ap == before_ap - 1, scene.status_line)
		shots += 1
		hits += int(hostile.hp < before_hp)
		if shots == 1:
			await create_timer(0.18).timeout
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(args[1].path_join("first-burst.png")) == OK)
		while scene._pending_player_impacts > 0:
			await process_frame
	assert(scene.battle_ended, "Duel exceeded twelve turns")
	print("MATCHED_DUEL_PASS turns=", scene.turn_number, " shots=", shots, " hits=", hits,
		" player_hp=", actor.hp, " enemy_hp=", hostile.hp)
	quit()
