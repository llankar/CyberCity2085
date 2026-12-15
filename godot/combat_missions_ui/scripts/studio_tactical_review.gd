extends Node
const Field = preload("res://scripts/visual_battlefield.gd")
const Adapter = preload("res://scripts/studio_tactical_actor.gd")

func _ready() -> void:
	call_deferred("review")

func review() -> void:
	var field := Field.new()
	var shot := ""
	var clip := "Idle"
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--catalogue="):
			field._actor_root = arg.trim_prefix("--catalogue=").path_join("actors_3d")
		if arg.begins_with("--capture="):
			shot = arg.trim_prefix("--capture=")
		if arg.begins_with("--clip="):
			clip = arg.trim_prefix("--clip=")
	var stage := SubViewport.new()
	stage.size = Vector2i(1600,800)
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(stage)
	field._environment_view = stage
	var camera := Camera3D.new()
	stage.add_child(camera)
	camera.position = Vector3(0,1.48,5.9)
	camera.look_at(Vector3(0,.92,0))
	camera.fov = 22
	var light := DirectionalLight3D.new()
	stage.add_child(light)
	light.rotation_degrees = Vector3(-35,32,0)
	light.light_energy = 2.4
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#405060")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_energy = .64
	camera.environment = env
	var count := 0
	for identity: String in Adapter.PROFILES:
		var actor := field._instantiate_actor_model("agent",Adapter.PROFILES[identity][0])
		var driver := Adapter.new()
		if actor and driver.bind(actor,"unknown"):
			get_tree().quit(1)
			return
		if not actor or not driver.bind(actor,identity):
			push_error("Cannot retarget " + identity)
			get_tree().quit(1)
			return
		if "--quarter" in OS.get_cmdline_user_args():
			actor.rotation.y = .93
		actor.position.x = (count-1.5)*1.12
		var player: AnimationPlayer = actor.get_meta("animation_player")
		if shot.is_empty() and not check_clips(player,driver):
			push_error("Invalid motion for " + identity)
			get_tree().quit(1)
			return
		player.play(clip)
		player.pause()
		player.seek(.35*player.current_animation_length,true)
		driver.sync_pose()
		print("RETARGET ",identity," ",clip," ",driver.target.get_bone_count())
		count += 1
	if not shot.is_empty():
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		if stage.get_texture().get_image().save_png(shot) != OK:
			get_tree().quit(1)
			return
	field.free()
	get_tree().quit()

func check_clips(player: AnimationPlayer, driver: Node) -> bool:
	var rig: Skeleton3D = driver.target
	var count := 0
	for label in ["BootL","BootR","Gloves","Jacket","Trousers"]:
		var part := rig.get_parent().find_child(label,true,false) as MeshInstance3D
		if not part or not part.material_override.get_shader_parameter("surface_data"):
			return false
	for clip in player.get_animation_list():
		player.stop()
		driver.source.reset_bone_poses()
		player.play(clip)
		player.pause()
		var start := Vector3.ZERO
		for i in 9:
			player.seek(player.get_animation(clip).length*i/8.0,true)
			driver.sync_pose()
			for bone in rig.get_bone_count():
				var pose := rig.get_bone_global_pose(bone)
				if not pose.is_finite() or not is_equal_approx(pose.basis.determinant(),1.0):
					return false
				if bone != rig.find_bone("Pelvis") and not rig.get_bone_pose_position(bone).is_equal_approx(rig.get_bone_rest(bone).origin):
					return false
			if clip == "Walk":
				var knee := rig.get_bone_global_pose(rig.find_bone("ShinL")).origin
				if i == 0:
					start = knee
				elif i == 4 and start.distance_to(knee) < .05:
					return false
		count += 1
	print("CHECKED_CLIPS ",count)
	return true
