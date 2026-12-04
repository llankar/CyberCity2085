extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = OS.get_cmdline_user_args()[0]
	root.add_child(combat)
	await create_timer(0.20).timeout
	var field = combat._battlefield
	var index: int = combat.player_units.find_custom(
		func(unit): return unit.visual_asset == "agent_diverse_04_trench_sniper")
	assert(index >= 0)
	var key := "p%d" % index
	var actor: Node3D = field._actor_models[key].model
	var player: AnimationPlayer = field.actor_animation_player(key)
	var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var left := skeleton.find_bone("foot_l")
	var right := skeleton.find_bone("foot_r")
	var walk := player.get_animation("Walk")
	field._update_actor_clip(actor, "move", true)
	player.advance(0)
	var min_stride := INF
	var max_stride := -INF
	for phase in range(16):
		player.seek(walk.length * phase / 16.0, true)
		var left_foot := actor.to_local(skeleton.to_global(skeleton.get_bone_global_pose(left).origin))
		var right_foot := actor.to_local(skeleton.to_global(skeleton.get_bone_global_pose(right).origin))
		var stride := left_foot.z - right_foot.z
		min_stride = minf(min_stride, stride)
		max_stride = maxf(max_stride, stride)
	var span := max_stride - min_stride
	print("LONGSHOT_STRIDE_TILES ", span)
	quit(0 if span > 0.65 else 1)
