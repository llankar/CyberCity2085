extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	root.size = Vector2i(1920,1080)
	var shot = load("res://scenes/longshot_studio.tscn").instantiate()
	root.add_child(shot)
	shot.set_process(false)
	shot.pose(1./24.)
	await process_frame
	await RenderingServer.frame_post_draw
	quit(root.get_texture().get_image().save_png(OS.get_cmdline_user_args()[0]))
