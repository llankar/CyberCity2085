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
	if "--silhouette" in args:
		# Keep the armhole measurement in its original calibration pose.
		# The dialogue shoulder turn shifts the gap outside the fixed crops.
		shot.turn("Chest", Vector3(0, -.07, 0))
		for part in shot.get_children():
			if part is MeshInstance3D and part.mesh is QuadMesh:
				var key := StandardMaterial3D.new()
				key.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				key.albedo_color = Color.GREEN
				part.material_override = key
	await process_frame
	await RenderingServer.frame_post_draw
	quit(root.get_texture().get_image().save_png(args[0]))
