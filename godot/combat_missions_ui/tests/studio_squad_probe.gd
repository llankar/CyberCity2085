extends SceneTree
## Run with --disable-vsync and a paired handoff from tools.studio_squad_probe.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	var walking := "--walk" in args
	args.erase("--walk")
	if args.size() != 2 or DisplayServer.get_name() == "headless":
		quit(1)
		return
	root.size = Vector2i(1920,1080)
	seed(2085)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var field = scene._battlefield
	if not field.has_environment_model() or scene.player_units.size() != 5:
		quit(1)
		return
	scene._frame_squad()
	scene._camera.force_update_scroll()
	field.sync_environment_actors(scene._unit_tokens,"p0")
	for i in 5:
		var actor: Node3D = field._actor_models["p%d"%i].model
		var expected: String = scene.handoff.squad[i].studio_profile
		var actual := str(actor.get_meta("studio_identity", ""))
		if actual != expected or not actor.is_visible_in_tree():
			push_error("Wrong squad member %d expected %s got %s"%[i,expected,actual])
			quit(1)
			return
		print("MEMBER ",i," ",actual," ",actor.get_meta("catalogue_model_key",""))
	print("FRAMING ",scene._camera.position," ",scene._camera.zoom," ",root.size)
	var routes: Array[Tween] = []
	if walking:
		# Same grid displacement per rendered frame in both samples. No AI,
		# movement costs or mission state updates in this rendering probe.
		var step: Vector2 = field.cell_to_world(Vector2i(1,0))-field.cell_to_world(Vector2i.ZERO)
		for i in 5:
			var token = scene._unit_tokens["p%d"%i]
			var path: Array[Vector2] = []
			for lap in 6:
				path.append_array([token.position+step,token.position+step*2,token.position+step,token.position])
			token.move_route(path,token.unit_data)
			token._moving.pause()
			routes.append(token._moving)
	var ms := PackedFloat64Array()
	var last := Time.get_ticks_usec()
	for i in 300:
		if walking:
			for tween in routes:
				tween.custom_step(.13/16.)
			field.sync_environment_actors(scene._unit_tokens,"p0")
			for j in 5:
				var player: AnimationPlayer = field.actor_animation_player("p%d"%j)
				if not player or not "walk" in player.assigned_animation.to_lower():
					push_error("Missing walk on member %d at frame %d"%[j,i])
					quit(1)
					return
		await RenderingServer.frame_post_draw
		var now := Time.get_ticks_usec()
		if i >= 60:
			ms.append((now-last)/1000.)
		last = now
	print("WALKING ",walking," MEMBERS ",routes.size())
	if root.get_texture().get_image().save_png(args[1]) != OK:
		quit(1)
		return
	print("FRAME_TIMES ",ms)
	ms.sort()
	print("SQUAD_MS median=%.3f p95=%.3f"%[(ms[119]+ms[120])*.5,ms[227]])
	scene.queue_free()
	await process_frame
	await process_frame
	quit()
