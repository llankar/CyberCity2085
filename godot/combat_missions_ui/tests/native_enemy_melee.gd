extends SceneTree

const MODEL := "enemy_starver_20_long_claw"

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] == "--reduced-motion"),
		"Expected a combat handoff, evidence directory and optional reduced-motion check")
	var reduced := "--reduced-motion" in args
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	scene.handoff["accessibility"] = {"reduced_motion": reduced}
	var board = scene._battlefield
	assert(board.has_environment_model())
	var origin: Vector2i = scene.player_units[0].position
	var adjacent: Array[Vector2i] = board.reachable_cells(origin, 1)
	assert(not adjacent.is_empty())
	var enemy: Dictionary = scene.enemy_units[0]
	enemy.merge({"position": adjacent[0], "enemy_theme": "starver", "enemy_subtype": "grunt",
		"visual_asset": MODEL, "hp": 30, "max_hp": 30}, true)
	scene.enemy_units.assign([enemy])
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	assert(board._actor_scenes.get("individual/" + MODEL) != null)
	var actor: Node3D = board._actor_models.e0.model
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var contact_pose := 0.0
	var extension := 0.0
	player.play("Melee")
	for frame in range(31):
		var time := frame / 30.0
		player.seek(time, true)
		var pelvis := skeleton.get_bone_global_pose(skeleton.find_bone("pelvis")).origin
		for hand in ["middle_04_leaf_l", "middle_04_leaf_r"]:
			var offset := skeleton.get_bone_global_pose(skeleton.find_bone(hand)).origin - pelvis
			var reach := Vector2(offset.x, offset.z).length()
			if reach > extension:
				extension = reach
				contact_pose = time
	print("LONG_CLAW_EXTENSION seconds=", contact_pose)
	player.stop()
	board._update_actor_clip(actor, "idle", true)
	scene._camera.position = (scene._unit_tokens.e0.position + scene._unit_tokens.p0.position) * 0.5
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	scene.turn_side = "enemy"
	scene.enemy_turn_timer = 5.0
	var target: Dictionary = scene.player_units[0]
	target.defense = 0
	var hp_before: int = target.hp
	seed(1)
	scene._enemy_attack(0, 0, "grunt")
	assert(target.hp == hp_before - 6)
	var recipient = scene._unit_tokens.p0
	assert(recipient.displayed_hp() == (target.hp if reduced else hp_before))
	var started := Time.get_ticks_msec()
	while recipient.displayed_hp() > int(target.hp) and Time.get_ticks_msec() - started < 1500:
		await process_frame
	assert(recipient.displayed_hp() == target.hp)
	print("LONG_CLAW_CONTACT elapsed_ms=", Time.get_ticks_msec() - started,
		" clip_position=", player.current_animation_position, " loss=", hp_before - int(target.hp))
	if not reduced:
		assert(player.current_animation == "Melee")
		assert(absf(player.current_animation_position - contact_pose) < 0.07)
		assert(scene._enemy_feedback_until > scene.elapsed_time)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1].path_join("contact.png")) == OK)
	print("NATIVE_ENEMY_MELEE_PASS reduced=", reduced)
	quit()
