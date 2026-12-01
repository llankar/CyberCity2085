extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Expected actor catalogue directory and capture path")
		quit(1)
		return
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
	camera.size = 10.0
	camera.make_current()
	var light := DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-48, -12, 0)
	viewport.add_child(light)
	var count := 0
	for file: String in DirAccess.get_files_at(args[0].path_join("individual")):
		if not file.begins_with("agent_diverse_") or not file.ends_with(".glb"):
			continue
		var id := file.get_basename()
		var actor: Node3D = field._instantiate_actor_model("", id)
		assert(actor != null)
		actor.position = Vector3((count % 4 - 1.5) * 2.2, 0, (floori(count / 4.0) - 1.5) * 2.2)
		var animation := actor.get_meta("animation_player") as AnimationPlayer
		field._update_actor_clip(actor, "hit", true)
		assert(animation.current_animation == "Hit", id)
		var skeleton := actor.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
		var chest := skeleton.find_bone("spine_03")
		var foot := skeleton.find_bone("foot_l")
		assert(chest >= 0 and foot >= 0, id)
		animation.seek(0.0, true)
		var rest_chest := skeleton.get_bone_pose_rotation(chest)
		var rest_foot := skeleton.get_bone_global_pose(foot)
		animation.seek(0.10, true)
		assert(not skeleton.get_bone_pose_rotation(chest).is_equal_approx(rest_chest), id)
		assert(skeleton.get_bone_global_pose(foot).is_equal_approx(rest_foot), id)
		animation.pause()
		count += 1
		print("AGENT_HIT_PASS ", id)
	assert(count > 0)
	await RenderingServer.frame_post_draw
	assert(viewport.get_texture().get_image().save_png(args[1]) == OK)
	quit(0)
