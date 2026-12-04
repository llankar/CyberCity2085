extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() >= 2, "Expected a combat handoff and evidence directory")
	var reduced := "--reduced-motion" in args
	var boar := "--boar" in args
	var lethal := "--lethal" in args
	var mixed := "--mixed" in args or "--mixed-reverse" in args
	var sequence := "--sequence" in args or mixed
	var model := "enemy_mutant_animal_01_sewer_boar" if boar else "enemy_starver_20_long_claw"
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
	if sequence and adjacent.size() < 2:
		for cell: Vector2i in board.reachable_cells(origin, 6):
			var neighbors: Array[Vector2i] = board.reachable_cells(cell, 1)
			if neighbors.size() >= 2:
				scene.player_units[0].position = cell
				adjacent = neighbors
				break
	assert(not adjacent.is_empty())
	if sequence:
		await check_attack_sequence(scene, adjacent, args[1], mixed, "--mixed-reverse" in args)
		quit()
		return
	var enemy: Dictionary = scene.enemy_units[0]
	enemy.merge({"position": adjacent[0], "enemy_theme": "mutant_animal" if boar else "starver",
		"enemy_subtype": "grunt", "visual_asset": model, "hp": 30, "max_hp": 30}, true)
	scene.enemy_units.assign([enemy])
	var target: Dictionary = scene.player_units[0]
	if lethal:
		target.hp = 5
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	assert(board._actor_scenes.get("individual/" + model) != null)
	var actor: Node3D = board._actor_models.e0.model
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
	var contact_pose := 0.0
	var extension := 0.0
	player.play("Melee")
	player.seek(0.0, true)
	var head := skeleton.find_bone("Head")
	var head_start := skeleton.get_bone_global_pose(head).basis.get_rotation_quaternion()
	for frame in range(ceili(player.current_animation_length * 30.0) + 1):
		var time := frame / 30.0
		player.seek(time, true)
		var reference := skeleton.get_bone_global_pose(skeleton.find_bone("Body" if boar else "pelvis")).origin
		for tip in (["Head"] if boar else ["middle_04_leaf_l", "middle_04_leaf_r"]):
			var offset := skeleton.get_bone_global_pose(skeleton.find_bone(tip)).origin - reference
			var reach := head_start.angle_to(skeleton.get_bone_global_pose(head).basis.get_rotation_quaternion()) \
				if boar else Vector2(offset.x, offset.z).length()
			if reach > extension:
				extension = reach
				contact_pose = time
	print("ENEMY_MELEE_EXTENSION model=", model, " seconds=", contact_pose)
	player.stop()
	board._update_actor_clip(actor, "idle", true)
	scene._camera.position = (scene._unit_tokens.e0.position + scene._unit_tokens.p0.position) * 0.5
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	scene.turn_side = "enemy"
	scene.enemy_turn_timer = 5.0
	target.defense = 0
	var hp_before: int = target.hp
	seed(1)
	scene._enemy_attack(0, 0, "grunt")
	assert(target.hp == maxi(0, hp_before - 6))
	var recipient = scene._unit_tokens.p0
	assert(recipient.displayed_hp() == (target.hp if reduced else hp_before))
	assert(recipient._death == (lethal and reduced))
	if lethal:
		scene._enemy_handoff_pending = true
		if not reduced:
			scene._try_finish_enemy_turn()
			assert(scene.turn_side == "enemy")
	var started := Time.get_ticks_msec()
	while recipient.displayed_hp() > int(target.hp) and Time.get_ticks_msec() - started < 1500:
		await process_frame
	assert(recipient.displayed_hp() == target.hp)
	print("ENEMY_MELEE_CONTACT elapsed_ms=", Time.get_ticks_msec() - started,
		" clip_position=", player.current_animation_position, " loss=", hp_before - int(target.hp))
	if not reduced:
		assert(player.current_animation == "Melee")
		assert(absf(player.current_animation_position - contact_pose) < 0.07)
		assert(scene._enemy_feedback_until > scene.elapsed_time)
	assert(recipient._death == lethal)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1].path_join("contact.png")) == OK)
	if lethal:
		var deadline := Time.get_ticks_msec() + 1500
		while scene.turn_side == "enemy" and Time.get_ticks_msec() < deadline:
			await process_frame
		assert(scene.turn_side == "ended" and "Squad eliminated" in scene.status_line)
	print("NATIVE_ENEMY_MELEE_PASS model=", model, " reduced=", reduced, " lethal=", lethal)
	quit()


func check_attack_sequence(scene, adjacent: Array[Vector2i], output: String, mixed: bool, reverse: bool) -> void:
	assert(adjacent.size() >= 2)
	var enemy: Dictionary = scene.enemy_units[0]
	var boar := enemy.duplicate(true)
	var claw := enemy.duplicate(true)
	boar.merge({"position": adjacent[0], "enemy_theme": "mutant_animal",
		"enemy_subtype": "grunt", "visual_asset": "enemy_mutant_animal_01_sewer_boar"}, true)
	claw.merge({"position": adjacent[1], "enemy_theme": "" if mixed else "starver",
		"enemy_subtype": "grunt", "visual_asset": "enemy_grunt" if mixed else "enemy_starver_20_long_claw"}, true)
	scene.enemy_units.assign([claw, boar] if reverse else [boar, claw])
	var target: Dictionary = scene.player_units[0]
	var start_hp := 9 if mixed else 11
	var midpoint := start_hp - (4 if reverse else 6)
	target.hp = start_hp
	target.defense = 0
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	var board = scene._battlefield
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for key in ["p0", "e0", "e1"]:
		assert(board._actor_models.has(key) and not scene._unit_tokens[key].model_body_visible)
	scene._camera.position = scene._unit_tokens.p0.position
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	scene.turn_side = "enemy"
	scene.enemy_turn_timer = 5.0
	seed(1)
	scene._enemy_attack(0, 0, "grunt")
	seed(1)
	scene._enemy_attack(1, 0, "grunt")
	var recipient = scene._unit_tokens.p0
	assert(target.hp == 0 and recipient.displayed_hp() == start_hp and not recipient._death)
	scene._enemy_handoff_pending = true
	var observed: Array[int] = [start_hp]
	var deadline := Time.get_ticks_msec() + 2500
	while scene.turn_side == "enemy" and Time.get_ticks_msec() < deadline:
		await process_frame
		var hp: int = recipient.displayed_hp()
		if hp != observed.back():
			observed.append(hp)
			if mixed and ((hp == midpoint) != reverse):
				var arcs: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == "melee")
				var anchor: Vector2 = board.actor_body_center("p0")
				var source: Vector2 = board.actor_body_center("e1" if reverse else "e0")
				assert(arcs.any(func(effect: Dictionary):
					return effect.from.distance_to(source) < 1.0 and effect.to.distance_to(anchor) < 1.0),
					"The delayed melee arc must connect both native models at contact")
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join("melee-anchor.png")) == OK)
			if hp == midpoint:
				assert(not recipient._death)
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join("first-contact.png")) == OK)
	assert(observed == [start_hp, midpoint, 0], str(observed))
	assert(recipient._death and recipient.pending_impact_damage == 0)
	assert(scene.turn_side == "ended" and "Squad eliminated" in scene.status_line)
	print("NATIVE_ENEMY_MELEE_SEQUENCE_PASS hp=", observed)
