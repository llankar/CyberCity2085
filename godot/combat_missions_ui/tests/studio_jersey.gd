extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	root.size = Vector2i(1920,1080)
	var args := OS.get_cmdline_user_args()
	var lining := "--lining" in args
	var scene := "null_studio" if lining else "longshot_studio"
	var shot = load("res://scenes/"+scene+".tscn").instantiate()
	root.add_child(shot)
	shot.set_process(false)
	shot.pose(53./24. if lining else 1./24.)
	await process_frame
	await RenderingServer.frame_post_draw
	quit(root.get_texture().get_image().save_png(args[0]))
