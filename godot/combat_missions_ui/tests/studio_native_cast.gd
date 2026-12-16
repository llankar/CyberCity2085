extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	if not await verify(scene,args[1] if args.size() > 1 else ""):
		quit(1)
		return
	scene.queue_free()
	await process_frame
	await process_frame
	quit()

static func verify(scene, capture: String = "") -> bool:
	var field = scene._battlefield
	scene._frame_squad()
	if not capture.is_empty():
		scene._camera.zoom *= 2.45
		scene._camera.position = field.cell_to_world(scene.player_units[2].position)
	scene._camera.force_update_scroll()
	field.sync_environment_actors(scene._unit_tokens,"p0")
	await scene.get_tree().process_frame
	await scene.get_tree().process_frame
	print("MAP ",field.has_environment_model()," ",scene.player_units.size())
	for i in scene.player_units.size():
		var key := "p%d"%i
		var token = scene._unit_tokens[key]
		var actor: Node3D = field._actor_models[key].model
		var installer = preload("res://scripts/studio_battle_cast.gd")
		var other: Dictionary = token.unit_data.duplicate()
		other.name = "Recruit"
		if installer.install(actor,other,2,101):
			return false
		var center: Vector2 = field.actor_body_canvas_rect(token).get_center()
		var picked = field.pick_native_combatant(center)
		var textured := 0
		var finishes := {}
		if not actor.visible or token.model_body_visible or picked != token or actor.get_meta("studio_identity","") != token.unit_data.name.to_lower():
			push_error("Bad selection or identity "+key)
			return false
		for mesh: MeshInstance3D in actor.get_meta("pick_meshes",[]):
			var mat := mesh.get_active_material(0) as ShaderMaterial
			if mat and mat.get_shader_parameter("surface_data") != null:
				if mat.render_priority != field.NATIVE_FOG_PRIORITY+1 or not mesh.layers & field.ACTOR_LIGHT_LAYER:
					return false
				if actor.get_meta("studio_identity") == "wraith-7":
					var source := mesh.mesh.surface_get_material(0) as StandardMaterial3D
					if not mat.get_shader_parameter("satin"):
						push_error("Missing battlefield finish on "+mesh.name)
						return false
					if mat.shader.code.count("#define TACTICAL") != 1 or not is_equal_approx(mat.get_shader_parameter("metallic"),source.metallic) or not is_equal_approx(mat.get_shader_parameter("roughness"),source.roughness):
						push_error("Incorrect tactical alloy "+mesh.name)
						return false
					if finishes.get(source.resource_name,mat) != mat:
						push_error("Duplicate tactical material "+source.resource_name)
						return false
					finishes[source.resource_name] = mat
				textured += 1
		if actor.get_meta("studio_identity") == "wraith-7":
			var expected := ["Carbon","Titanium","Violet","Aubergine","Brass","Ceramic","Palladium"]
			if finishes.size() != expected.size() or not finishes.has_all(expected):
				push_error("Unexpected armour finishes "+str(finishes.keys()))
				return false
		if not textured:
			return false
		print("CAST ",key," ",actor.get_meta("studio_identity","missing")," ",token.unit_data.get("role")," ",actor.visible," pick=",picked==token," tex=",textured," center=",center)
	var show_cover := not capture.is_empty() and "--show-cover" in OS.get_cmdline_user_args()
	if not capture.is_empty() and not show_cover:
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture) != OK:
			return false
	for key: String in field._actor_models:
		var actor: Node3D = field._actor_models[key].model
		if not key.begins_with("p"):
			if actor.has_meta("studio_identity"):
				return false
			continue
		var token = scene._unit_tokens[key]
		token.hide()
		field.sync_environment_actor(scene._unit_tokens,key)
		if actor.visible:
			return false
		token.show()
		var start: Vector2 = token.position
		var start_3d := actor.position
		var step: Vector2 = field.cell_to_world(Vector2i(1,0))-field.cell_to_world(Vector2i.ZERO)
		token.play_action("move",start+step)
		token.position += step*.25
		field.sync_environment_actor(scene._unit_tokens,key)
		var player: AnimationPlayer = field.actor_animation_player(key)
		var driver: Node = actor.get_meta("studio_driver")
		driver.sync_pose()
		if not actor.visible or player.assigned_animation != "Walk" or not actor.position.is_equal_approx(start_3d+Vector3.RIGHT*.25) or actor.basis.z.dot(Vector3.RIGHT) < .99:
			push_error("Wrong stride "+key+" "+str(actor.position-start_3d)+" "+str(actor.basis.z))
			return false
		token.position = start
		token.play_action("idle")
		field.sync_environment_actor(scene._unit_tokens,key)
		if actor.position.distance_to(start_3d) > .001 or player.assigned_animation != "Idle":
			return false
		print("MOVE_RETURN ",key)
		token.play_action("cover")
		field.sync_environment_actor(scene._unit_tokens,key)
		if player.assigned_animation != "CoverStudy":
			push_error("Missing cover clip "+key+" "+player.assigned_animation)
			return false
		player.advance(player.current_animation_length+.05)
		driver.sync_pose()
		if player.assigned_animation != "CoverStudy" or player.is_playing():
			push_error("Cover playback "+key+" "+player.assigned_animation+" playing="+str(player.is_playing()))
			return false
		var robot: bool = actor.get_meta("studio_identity") == "wraith-7"
		var height: float = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
		if height > .6:
			push_error("Cover not held "+key+" "+str(height))
			return false
		token.play_action("idle")
		field.sync_environment_actor(scene._unit_tokens,key)
		var standing := height
		for i in 7:
			player.advance(.05)
			driver.sync_pose(.05)
			var previous := standing
			standing = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
			if standing-previous > .09 or standing-previous < -.02:
				push_error("Abrupt cover recovery "+key)
				return false
		if player.assigned_animation != "Idle" or standing-height < .15:
			push_error("Cover recovery "+key+" "+player.assigned_animation+" height="+str(standing)+" from="+str(height))
			return false
		print("COVER_RETURN ",key)
	if show_cover:
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture) != OK:
			return false
		for i in scene.player_units.size():
			var key := "p%d"%i
			scene._unit_tokens[key].play_action("cover")
			field.sync_environment_actor(scene._unit_tokens,key)
			var clip: AnimationPlayer = field.actor_animation_player(key)
			clip.advance(clip.current_animation_length+.05)
			field._actor_models[key].model.get_meta("studio_driver").sync_pose()
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture.get_basename()+"-cover.png") != OK:
			return false
	print("NATIVE_CAST_PASS")
	return true
