extends SceneTree
## Sample the actual Plasma Burst clip and its projected visual origin.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var field = scene._battlefield
	var token = scene._unit_tokens.p0
	var actor: Node3D = field._actor_models.p0.model
	var driver: Node = actor.get_meta("studio_driver")
	var clip: String = field.weapon_animation_action("p0","Plasma Burst","fire")
	token.play_action(clip,token.position+field.cell_to_world(Vector2i(0,1))-field.cell_to_world(Vector2i.ZERO))
	var muzzle: Vector2 = field.weapon_muzzle_position("p0",scene._unit_tokens,.22)
	var player: AnimationPlayer = driver.player
	print("FIRE ",clip," ",player.assigned_animation," ",player.current_animation_length," ",muzzle)
	if player.assigned_animation not in ["Shoot","CarbineFire"] or not muzzle.is_finite() or not driver.action_visual:
		quit(1)
		return
	player.pause()
	if args.size() > 1:
		scene._zoom_at(scene.size*.5,3.8/scene._camera.zoom.x)
		scene._refresh_native_camera_resolution()
		scene._camera.position = field.to_global(field._environment_point_to_world(driver.carry.global_position))
		scene._camera.force_update_scroll()
		for i in 3:
			await RenderingServer.frame_post_draw
	var worst := 0.
	var times := [0.,.05,.10,.15,.20,.22,.26,.30,.39,.45,.50,player.current_animation_length]
	if "--film" in args:
		times.clear()
		for i in range(ceili(player.current_animation_length*48.)):
			times.append(i/48.)
		times.append_array([.22,player.current_animation_length])
		times.sort()
	var frame := 0
	for t in times:
		player.seek(minf(t,player.current_animation_length),true)
		driver.sync_pose()
		if not driver.action_visual or not driver.shared_grip():
			quit(1)
			return
		var prop: Node3D = driver.carry
		if not prop.visible or prop.get_meta("item_id") != "plasma_carbine":
			quit(1)
			return
		var left: Vector3 = driver.parts.ForearmL.to_global(Vector3(0,-.415,0))
		var right: Vector3 = driver.parts.ForearmR.to_global(Vector3(0,-.415,0))
		worst = maxf(worst,maxf(left.distance_to(prop.to_global(Vector3(0,0,.225))),right.distance_to(prop.global_position)))
		if t == .22:
			var tip: Vector3 = prop.to_global(Vector3(0,.065,.426))
			var error: float = muzzle.distance_to(field._environment_point_to_world(tip))
			var alignment := actor.global_basis.z.normalized().dot(prop.global_basis.z.normalized())
			print("EMITTER_ERROR ",error," AIM ",alignment)
			if error > .1 or alignment < .999:
				quit(1)
				return
		if args.size() > 1:
			scene._camera.position = field.to_global(field._environment_point_to_world(prop.global_position))
			scene._camera.force_update_scroll()
			await RenderingServer.frame_post_draw
			var index := frame if "--film" in args else roundi(100*t)
			if root.get_texture().get_image().save_jpg(args[1]+"-%03d.jpg"%index,.96) != OK:
				quit(1)
				return
			frame += 1
	print("PALM_DRIFT ",worst)
	scene.queue_free()
	await process_frame
	await process_frame
	quit(0 if worst < .002 else 1)
