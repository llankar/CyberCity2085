extends SceneTree

const TRIALS := [
	["Katana Slash", 1, 1],
	["Precision Shot", 14, 2],
	["Mind Spike", 10, 1],
	["Plasma Burst", 14, 2],
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected bridge handoff and evidence directory")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == TRIALS.size())
	var enemy: Dictionary = scene.enemy_units[0]
	for index in TRIALS.size():
		var trial: Array = TRIALS[index]
		var action: String = trial[0]
		var attacker: Dictionary = scene.player_units[index]
		var origin: Vector2i = attacker.position
		var candidate := Vector2i(-1, -1)
		for cell: Vector2i in board.reachable_cells(origin, trial[1]):
			var offset := cell - origin
			if absi(offset.x) + absi(offset.y) == trial[1] and board.has_los(origin, cell, []):
				if not scene.player_units.any(func(unit: Dictionary): return unit.position == cell):
					candidate = cell
					break
		assert(candidate.x >= 0, "Expected a legal target for " + action)
		enemy.merge({"position": candidate, "hp": 100, "max_hp": 100}, true)
		scene._spawn_all_tokens()
		scene._update_player_visibility()
		scene._on_unit_clicked(index, false)
		scene._frame_squad()
		scene._camera.force_update_scroll()
		board.sync_environment_actors(scene._unit_tokens, "p%d" % index)
		var token = scene._unit_tokens["p%d" % index]
		var visual_id := str(attacker.get("visual_asset", ""))
		if visual_id.is_empty():
			visual_id = str(token.visual_key)
		assert(not token.model_body_visible)
		assert(board._actor_scenes.get("individual/" + visual_id) != null)
		assert(action in scene._hud._visible_actions)
		var hp: int = enemy.hp
		var ap: int = attacker.ap
		scene._execute_action(action)
		assert(scene.selected_action == action)
		var chance: float = scene._player_hit_chance(attacker, enemy, scene._action_type(action), action)
		var roll_seed := 1
		seed(roll_seed)
		while roll_seed < 100 and randf() * 100.0 >= chance:
			roll_seed += 1
			seed(roll_seed)
		seed(roll_seed)
		scene._on_unit_clicked(0, true)
		assert(attacker.ap == ap - trial[2] and enemy.hp < hp, action)
		await create_timer(0.28).timeout
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join("%s.png" % attacker.role)) == OK)
		print("STARTER_ACTION ", attacker.name, " ", action, " distance=", trial[1],
			" AP=", ap - attacker.ap, " damage=", hp - enemy.hp, " hit_chance=", chance)
	print("NATIVE_STARTER_LOADOUTS_PASS")
	quit()
