extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var actor = load("res://scenes/oracle_studio.tscn").instantiate()
	root.add_child(actor)
	actor.set_process(false)
	await process_frame
	for mesh in actor.find_children("*","MeshInstance3D",true,false):
		if mesh != actor.face:
			mesh.hide()
	actor.pose(3.2)
	actor.camera.position = Vector3(-.57,1.46,.32)
	actor.camera.look_at(Vector3(0.,1.417,.058))
	actor.camera.fov = 17.
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	quit(frame.save_png(OS.get_cmdline_user_args()[0]))
