extends SceneTree
## Play one isolated containment mission through the normal combat inputs.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() in [3, 4] and args[2].is_valid_int(), "Expected handoff, output, seed and optional guard mode")
	seed(int(args[2]))
	root.size = Vector2i(1280, 720)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.3).timeout
	assert(scene.battle_started and scene.objective.type == "containment")
	assert(scene._battlefield.has_environment_model())
	for index in scene.player_units.size():
		var key := "p%d" % index
		var model: Node3D = scene._battlefield._actor_models.get(key, {}).get("model")
		assert(is_instance_valid(model) and not scene._unit_tokens[key].model_body_visible, key)
	var agent = preload("res://tests/campaign_agent.gd").new()
	# This passive objective is resolved by the combat engine during turns.
	agent.policy = "containment_guard" if "--guard" in args else "attack"
	var actions := 0
	var deadline := Time.get_ticks_msec() + 90000
	while not scene.battle_ended and scene.turn_number <= 60 and Time.get_ticks_msec() < deadline:
		if scene.turn_side == "player":
			if agent.act(scene):
				actions += 1
			else:
				scene._end_player_turn()
		await create_timer(0.08).timeout
	if not scene.battle_ended:
		push_error("Containment reached the QA limit without a natural result")
		quit(2)
		return
	await create_timer(0.75).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1].path_join("result.png")) == OK)
	var report := {"seed": int(args[2]), "turn": scene.turn_number, "outcome": scene._results._outcome,
		"policy": agent.policy, "overwatches": agent.overwatches, "visible_contact_turns": agent.visible_contact_turns,
		"actions": actions, "attacks": agent.attacks, "moves": agent.moves,
		"allies": scene.player_units.map(func(unit): return {"name": unit.name, "hp": unit.hp})}
	var result := FileAccess.open(args[1].path_join("result.json"), FileAccess.WRITE)
	result.store_string(JSON.stringify(report, "  "))
	result.close()
	print("NATIVE_CONTAINMENT_PLAYTHROUGH_PASS ", JSON.stringify(report))
	quit()
