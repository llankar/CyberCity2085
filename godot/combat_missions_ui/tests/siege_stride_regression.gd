extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() in [2, 3], "Expected map GLB, actor directory and optional visual ID")
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var battlefield = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(battlefield)
	assert(battlefield.load_environment_model(args[0]))
	battlefield._actor_root = args[1]
	battlefield._u_axis = Vector2(400, 140)
	battlefield._v_axis = Vector2(-280, 98)
	var token = load("res://scripts/unit_visual.gd").new()
	root.add_child(token)
	token.visual_key = args[2] if args.size() == 3 else "enemy_giant_robot_02_quadruped_siege"
	var tokens := {"e0": token}
	battlefield.sync_environment_actors(tokens, "e0")
	var actor: Node3D = battlefield._actor_models.e0.model
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var start := actor.position
	var length := player.get_animation("Walk").length
	token.model_action = "move"
	token.model_action_sequence += 1
	for step in range(1, 8):
		token.position += battlefield._u_axis / 160.0
		battlefield.sync_environment_actors(tokens, "e0")
		var phase := fposmod(actor.position.distance_to(start) / 0.72 * length, length)
		assert(player.assigned_animation == "Walk")
		assert(not player.is_playing())
		assert(is_equal_approx(player.current_animation_position, phase))
		battlefield.sync_environment_actors(tokens, "e0")
		assert(is_equal_approx(player.current_animation_position, phase))
	token.play_action("idle")
	battlefield.sync_environment_actors(tokens, "e0")
	assert(player.current_animation == "Idle" and player.is_playing())
	assert(float(actor.get_meta("walk_phase")) == 0.0)
	print("SIEGE_STRIDE_PASS")
	quit()
