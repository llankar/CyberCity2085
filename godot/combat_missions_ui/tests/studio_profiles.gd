extends SceneTree
## Matched portrait lighting for checking both temples and the jaw seam.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not DirAccess.dir_exists_absolute(args[0]):
		push_error("Expected an existing profile output directory")
		quit(1)
		return
	root.size = Vector2i(1280,720)
	for id in ["rook","oracle","longshot","null"]:
		var stage = load("res://scenes/"+id+"_studio.tscn").instantiate()
		root.add_child(stage)
		stage.set_process(false)
		stage.pose(0.0)
		for joint in ["Chest","Neck","Head","EyeL","EyeR"]:
			stage.turn(joint,Vector3.ZERO)
		stage.set_blink(.12)
		stage.caption.hide()
		stage.camera.position = Vector3(0,1.52,.62)
		stage.camera.look_at(Vector3(0,1.50,.06))
		for side in [-1,1]:
			stage.turn("Head",Vector3(0,side*.88,0))
			await process_frame
			await RenderingServer.frame_post_draw
			var path := args[0].path_join("%s-%d.png" % [id,side])
			if root.get_texture().get_image().save_png(path) != OK:
				quit(1)
				return
		stage.queue_free()
		await process_frame
		print("PROFILE_PAIR ",id)
	quit()
