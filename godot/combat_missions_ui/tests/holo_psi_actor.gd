extends SceneTree
## Verify a PSI burst and a distinct native animation share the active token.

func _initialize() -> void:
	call_deferred("run")


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or args.size() > 3:
		quit(2)
		return
	var portable := FileAccess.file_exists(args[1].path_join("use_individual_models"))
	if portable:
		OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	else:
		OS.set_environment("CYBERCITY_3D_INDIVIDUAL_MODELS", "1")
	var battlefield = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(battlefield)
	if not battlefield.load_environment_model(args[0]):
		quit(1)
		return
	battlefield._actor_root = args[1]
	battlefield._u_axis = Vector2(400, 140)
	battlefield._v_axis = Vector2(-280, 98)
	var actor_uv := Vector2(0.52, 0.62)
	if args.size() == 3:
		battlefield._u_axis *= 4.0
		battlefield._v_axis *= 4.0
		battlefield.iso_origin = root.get_visible_rect().size * 0.5 - (
			battlefield._u_axis * actor_uv.x + battlefield._v_axis * actor_uv.y
		)
		var visible := {}
		for row in range(9, 26):
			for col in range(12, 32):
				visible[Vector2i(col, row)] = true
		battlefield.set_fog(visible, visible)
		battlefield.queue_redraw()
	var token = load("res://scripts/unit_visual.gd").new()
	root.add_child(token)
	token.visual_key = "agent_diverse_08_holo_hacker"
	token.unit_data = {"hp": 100, "max_hp": 100}
	token.position = battlefield.iso_origin + battlefield._u_axis * actor_uv.x + battlefield._v_axis * actor_uv.y

	var mission = load("res://scripts/combat_mission_ui.gd").new()
	mission.visual_mode = true
	mission._unit_tokens = {"p0": token}
	mission._visual_fx = load("res://scripts/combat_visual_fx.gd").new()
	root.add_child(mission._visual_fx)
	battlefield.sync_environment_actors(mission._unit_tokens, "p0")
	var actor: Node3D = battlefield._actor_models.get("p0", {}).get("model")
	if actor == null:
		mission.free()
		quit(1)
		return
	var player := actor.get_meta("animation_player", null) as AnimationPlayer
	if player == null:
		mission.free()
		quit(1)
		return

	var psi_equipment: Array = actor.get_meta("psi_equipment", [])
	var passed: bool = actor.visible and actor.get_meta("catalogue_model_key", "") == "individual/" + token.visual_key
	passed = passed and (not OS.has_environment("CYBERCITY_TEST_REQUIRE_PSI_EQUIPMENT") or not psi_equipment.is_empty())
	for prop: Node3D in psi_equipment:
		passed = passed and not prop.visible
	mission._visual_self_effect("psi")
	battlefield.sync_environment_actors(mission._unit_tokens, "p0")
	passed = passed and player.current_animation == "PsiCast"
	for prop: Node3D in psi_equipment:
		passed = passed and prop.visible
	passed = passed and player.get_animation("PsiCast").loop_mode == Animation.LOOP_NONE
	var effects: Array = mission._visual_fx.effects
	passed = passed and effects.size() == 1 and effects[0].kind == "psi" and effects[0].from == token.position
	if passed and args.size() == 3:
		player.seek(0.28, true)
		player.pause()
		effects[0].age = 0.28
		mission._visual_fx.set_process(false)
		mission._visual_fx.queue_redraw()
		await process_frame
		await RenderingServer.frame_post_draw
		await process_frame
		await RenderingServer.frame_post_draw
		passed = root.get_texture().get_image().save_png(args[2]) == OK
		player.play("PsiCast")
	player.advance(player.current_animation_length + 0.1)
	passed = passed and player.current_animation == "Idle"
	for prop: Node3D in psi_equipment:
		passed = passed and not prop.visible
	if not psi_equipment.is_empty():
		mission._visual_self_effect("psi")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		token.play_action("fire")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		passed = passed and player.current_animation == "Shoot"
		for prop: Node3D in psi_equipment:
			passed = passed and not prop.visible
		print("PSI_EQUIPMENT_VISIBILITY ", "PASS" if passed else "FAIL")
	var drawn: Array = actor.get_meta("drawn_equipment", [])
	var holstered: Array = actor.get_meta("holstered_equipment", [])
	if not drawn.is_empty() or not holstered.is_empty():
		var complete_equipment := not drawn.is_empty() and drawn.size() == holstered.size()
		passed = passed and complete_equipment
		for prop: Node3D in drawn:
			passed = passed and not prop.visible
		for prop: Node3D in holstered:
			passed = passed and prop.visible
		token.play_action("fire")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		passed = passed and player.current_animation == "Shoot"
		if portable:
			var muzzle: Vector2 = battlefield.weapon_muzzle_position("p0", mission._unit_tokens)
			passed = passed and muzzle.is_finite() and muzzle.distance_to(token.position) > 1.0
			passed = passed and battlefield.weapon_muzzle_position("absent", mission._unit_tokens) == Vector2.INF
		for prop: Node3D in drawn:
			passed = passed and prop.visible
		for prop: Node3D in holstered:
			passed = passed and not prop.visible
		mission._visual_self_effect("psi")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		passed = passed and player.current_animation == "PsiCast"
		for prop: Node3D in drawn:
			passed = passed and not prop.visible
		for prop: Node3D in holstered:
			passed = passed and prop.visible
		print("Equipment parts per pose: ", drawn.size())
	if portable:
		token.play_action("hit")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		passed = passed and player.current_animation == "Hit"
		player.advance(player.current_animation_length + 0.1)
		passed = passed and player.current_animation == "Idle"
		token.play_action("cover")
		battlefield.sync_environment_actors(mission._unit_tokens, "p0")
		passed = passed and player.current_animation == "CoverStudy"
	print("HOLO_PSI_EFFECT_AND_CLIP_PASS" if passed else "HOLO_PSI_EFFECT_AND_CLIP_FAIL")
	mission.free()
	quit(0 if passed else 1)
