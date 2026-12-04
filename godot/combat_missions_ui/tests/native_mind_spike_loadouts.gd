extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected a handoff for two PSI-equipped agents and an evidence directory")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == 2)
	var audio_events: Array[String] = []
	root.get_node("CombatSignals").audio_event.connect(func(event: String): audio_events.append(event))
	for index in range(2):
		var agent: Dictionary = scene.player_units[index]
		assert("Mind Spike" in agent.available_actions)
		var origin: Vector2i = agent.position
		var occupied: Array[Vector2i] = []
		for unit: Dictionary in scene.player_units:
			occupied.append(unit.position)
		var targets: Array[Vector2i] = board.reachable_cells(origin, 2, occupied)
		assert(not targets.is_empty())
		var enemy: Dictionary = scene.enemy_units[0]
		enemy.merge({"position": targets[0], "hp": 70, "max_hp": 70}, true)
		scene._spawn_all_tokens()
		scene._on_unit_clicked(index, false)
		board.sync_environment_actors(scene._unit_tokens, "p%d" % index)
		scene._execute_action("Mind Spike")
		var ap: int = agent.ap
		var chance: float = scene._player_hit_chance(agent, enemy, "PSI", "Mind Spike")
		var expect_hit := index == 0
		var roll_seed := 0
		while true:
			seed(roll_seed)
			if (randf() * 100.0 < chance) == expect_hit:
				break
			roll_seed += 1
		seed(roll_seed)
		audio_events.clear()
		scene._on_unit_clicked(0, true)
		assert(agent.ap == ap - 1 and enemy.hp == (63 if expect_hit else 70))
		assert(audio_events.count("psi") == 1, str(audio_events))
		var token = scene._unit_tokens.e0
		assert(not is_instance_valid(token._feedback_label))
		var expected_kind := "psi_strike" if expect_hit else "psi_fizzle"
		var effect_index: int = scene._visual_fx.effects.find_custom(
			func(effect: Dictionary): return effect.kind == expected_kind)
		assert(effect_index >= 0)
		var effect: Dictionary = scene._visual_fx.effects[effect_index]
		var center: Vector2 = board.actor_body_center("e0")
		var end: Vector2 = effect.to
		assert(end.is_equal_approx(center if expect_hit else effect.from.lerp(center, 0.72)))
		await create_timer(0.12).timeout
		await RenderingServer.frame_post_draw
		assert(board._actor_scenes.has("individual/" + str(agent.visual_asset)))
		var model: Node3D = board._actor_models["p%d" % index].model
		assert(model.get_meta("animation_player").current_animation == "PsiCast")
		assert(root.get_texture().get_image().save_png(args[1].path_join("mind-spike-%d.png" % index)) == OK)
		await create_timer(0.20).timeout
		assert(is_instance_valid(token._feedback_label))
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join("mind-spike-result-%d.png" % index)) == OK)
	print("NATIVE_MIND_SPIKE_LOADOUTS_PASS")
	quit()
