extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() not in [2, 3]:
		push_error("Expected actor catalogue directory, capture path and optional aid, psi or enemy mode")
		quit(1)
		return
	var aid := args.size() == 3 and args[2] == "aid"
	var psi := args.size() == 3 and args[2] == "psi"
	var enemy := args.size() == 3 and args[2] == "enemy"
	var field = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(field)
	field._actor_root = args[0]
	field.set_process(false)
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 960)
	viewport.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	field.add_child(viewport)
	field._environment_view = viewport
	var camera := Camera3D.new()
	viewport.add_child(camera)
	camera.position = Vector3(2, 8, 9)
	camera.look_at(Vector3(0, 0.6, 0))
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 15.0 if enemy else 10.0
	camera.make_current()
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-48, -12, 0)
	viewport.add_child(light)
	var count := 0
	for file: String in DirAccess.get_files_at(args[0].path_join("individual")):
		if not file.begins_with("enemy_" if enemy else ("agent_" if psi else "agent_diverse_")) or not file.ends_with(".glb"):
			continue
		var id := file.get_basename()
		var actor: Node3D = field._instantiate_actor_model("", id)
		assert(actor != null)
		var columns := 6 if enemy else (5 if aid or psi else 4)
		actor.position = Vector3((count % columns - (columns - 1) * 0.5) * 2.2, 0, (floori(float(count) / columns) - 1.5) * 2.2)
		var animation := actor.get_meta("animation_player") as AnimationPlayer
		field._update_actor_clip(actor, "psi" if psi else ("heal" if aid else "hit"), true)
		assert(animation.current_animation == ("PsiCast" if psi else ("MedicalAid" if aid else "Hit")), id)
		var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var chest := skeleton.find_bone("spine_03")
		var foot := skeleton.find_bone("foot_l")
		var hand := skeleton.find_bone("hand_l")
		assert(chest >= 0 and foot >= 0, id)
		animation.seek(0.0, true)
		var rest_chest := skeleton.get_bone_pose_rotation(chest)
		var rest_foot := skeleton.get_bone_global_pose(foot)
		var rest_hand := skeleton.get_bone_global_pose(hand) if psi else Transform3D.IDENTITY
		animation.seek(0.26 if psi else (0.33 if aid else 0.10), true)
		if psi:
			assert(hand >= 0 and not skeleton.get_bone_global_pose(hand).is_equal_approx(rest_hand), id)
		else:
			assert(not skeleton.get_bone_pose_rotation(chest).is_equal_approx(rest_chest), id)
		assert(skeleton.get_bone_global_pose(foot).is_equal_approx(rest_foot), id)
		animation.pause()
		count += 1
		print("AGENT_PSI_PASS " if psi else ("AGENT_AID_PASS " if aid else "AGENT_HIT_PASS "), id)
	assert(count > 0)
	await RenderingServer.frame_post_draw
	assert(viewport.get_texture().get_image().save_png(args[1]) == OK)
	quit(0)
