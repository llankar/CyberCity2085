extends SceneTree
## Use the same handoff, GPU, resolution and --disable-vsync for both runs.
## No screenshot encoding or console output during the sampled interval.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or DisplayServer.get_name() == "headless":
		push_error("A rendered handoff is required")
		quit(1)
		return
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	var begin := Time.get_ticks_usec()
	root.add_child(scene)
	await create_timer(.25).timeout
	var field = scene._battlefield
	scene._frame_squad()
	scene._camera.force_update_scroll()
	field.sync_environment_actors(scene._unit_tokens,"p0")
	await RenderingServer.frame_post_draw
	if not field.has_environment_model() or scene.player_units.size() < 3:
		push_error("Missing native map or squad")
		quit(1)
		return
	var group := Rect2()
	var profiles := PackedStringArray()
	for i in scene.player_units.size():
		var unit = scene.handoff.squad[i]
		var actor: Node3D = field._actor_models["p%d"%i].model
		var identity: String = actor.get_meta("studio_identity","")
		if identity.is_empty() or identity != unit.get("studio_profile","") or not actor.visible:
			push_error("Wrong actor "+identity)
			quit(1)
			return
		profiles.append(identity)
		var bounds: Rect2 = field.actor_body_canvas_rect(scene._unit_tokens["p%d"%i])
		if not bounds.has_area():
			push_error("Missing actor bounds")
			quit(1)
			return
		group = group.merge(bounds) if i else bounds
	var center: Vector2 = scene._camera.position + (group.get_center()-scene.size*.5)/scene._camera.zoom
	scene._zoom_at(scene.size*.5,minf(1450./group.size.x,710./group.size.y))
	scene._camera.position = center+Vector2(0,56)/scene._camera.zoom
	scene._camera.force_update_scroll()
	scene._refresh_native_camera_resolution()
	field.sync_environment_actors(scene._unit_tokens,"p0")
	await RenderingServer.frame_post_draw
	print("SQUAD_ZOOM ",scene._camera.zoom.x)
	print("SQUAD_READY ",profiles," elapsed_ms=",(Time.get_ticks_usec()-begin)/1000.)
	if args.size() > 1:
		if root.get_texture().get_image().save_png(args[1]) != OK:
			quit(1)
			return
	var previous := Time.get_ticks_usec()
	var samples := PackedFloat64Array()
	for frame in range(-60,240):
		if frame % 60 == 0:
			for i in scene.player_units.size():
				var key := "p%d"%i
				scene._unit_tokens[key].sync_defend_pose(frame % 120 == 0)
				field.sync_environment_actor(scene._unit_tokens,key)
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		if frame >= 0:
			samples.append((now-previous)/1000.)
		previous = now
	samples.sort()
	print("SQUAD_MS frames=",samples.size()," median=",samples[119]," p95=",samples[227]," max=",samples[-1])
	scene.queue_free()
	await process_frame
	await process_frame
	quit()
