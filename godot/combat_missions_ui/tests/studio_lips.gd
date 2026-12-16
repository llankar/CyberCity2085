extends SceneTree
## Count visible oral surfaces through the lip seam in actual dialogue poses.
func _initialize() -> void:
	review.call_deferred()

func marker(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = color
	return material

func review() -> void:
	root.size = Vector2i(1920,1080)
	var teeth := marker(Color.RED)
	var mouth := marker(Color.GREEN)
	var skin := marker(Color.BLACK)
	# Each shot has a different camera distance. Compare the paused
	# silhouette to an open vowel in the same take, at 24 fps.
	var samples := {
		"longshot": [90,45,125], "oracle": [100,75,130],
		"null": [52,79,129], "rook": [101,85,120,126],
	}
	for actor in samples:
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		shot.caption.hide()
		for part: MeshInstance3D in shot.find_children("*","MeshInstance3D",true,false):
			if part.name.begins_with("Incisors"):
				part.material_override = teeth
			elif part.name.begins_with("Mouth"):
				part.material_override = mouth
			else:
				part.material_override = skin
		var open_area := 0
		for frame in samples[actor]:
			shot.pose(frame/24.)
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image().get_region(Rect2i(640,420,660,360))
			var enamel := 0
			var inside := 0
			for i in image.get_width():
				for j in image.get_height():
					var c := image.get_pixel(i,j)
					if c.r > .8:
						enamel += 1
					if c.g > .8:
						inside += 1
			print("LIPS ",actor," ",frame," ",enamel," ",inside)
			if frame == samples[actor][0]:
				open_area = enamel + inside
				if enamel < 200 or inside < 350:
					push_error("Missing open vowel on "+actor)
					quit(1)
					return
			elif (enamel+inside)*10 > open_area:
				push_error("Exposed mouth on %s at frame %d" % [actor,frame])
				quit(1)
				return
		shot.queue_free()
		await process_frame
	print("LIP_PAUSES_OK")
	quit()
