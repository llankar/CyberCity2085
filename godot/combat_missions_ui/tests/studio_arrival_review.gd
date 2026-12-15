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
	var squad: Array = scene.player_units.duplicate(true)
	var intro = load("res://scripts/studio_arrival.gd").new()
	if not intro.begin(scene):
		push_error("No arrival")
		quit(1)
		return
	intro.set_process(false)
	print("ENTRY_PATH ",intro.start," ",intro.end)
	print("ARRIVAL_LEAD ",intro.actor.get_meta("studio_identity"))
	var strip := Image.create_empty(1344,252,false,Image.FORMAT_RGB8)
	var column := 0
	for time in [.54,2.1,3.7]:
		intro.pose(time)
		if args.size()>1:
			await process_frame
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			if "--strip" in args:
				shot.convert(Image.FORMAT_RGB8)
				shot.resize(448,252,Image.INTERPOLATE_LANCZOS)
				strip.blit_rect(shot,Rect2i(0,0,448,252),Vector2i(column*448,0))
				column += 1
			elif shot.save_png(args[1]+str(time)+".png") != OK:
				quit(1)
				return
	if "--strip" in args and (column != 3 or strip.save_png(args[1]) != OK):
		quit(1)
		return
	var actor: Node3D = intro.actor
	var before: Transform3D = intro.original
	intro.finish()
	await process_frame
	if actor.transform != before or scene.player_units != squad or not scene.can_process():
		quit(1)
		return
	print("ARRIVAL_RETURN")
	quit()
