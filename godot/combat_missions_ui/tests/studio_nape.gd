extends SceneTree
## Inspect the central strip where the nape disappears into the jacket.
## Red is skin, blue is the costume, and green is uncovered background.

func _initialize() -> void:
	review.call_deferred()

func marker(colour: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = colour
	return mat

func review() -> void:
	root.size = Vector2i(640,360)
	var skin := marker(Color.RED)
	var cloth := marker(Color.BLUE)
	var actors := ["longshot","oracle","null","rook","male47","female08","male07","male20","male25","female29","female44","female39","female02","female04","female07","female10","female01","female03","female05","female09","female11","female12","female13","female14","female15","female16","female17","female18","female19","female20","female21","female22","female23","female24","female25","female26","female27","female28","female30","female31","female32","female33","female34","female35","female36","female37","female38","female40","female41","female42","female43","female45","female46","female47","female48","female49","female50","male01","male02","male03","male04","male05","male06","male08","male09","male10","male11","male12","male13","male15","male17","male18","male19","male21","male22","male23","male24","male26","male27","male28","male29","male30","male31","male32","male33","male34","male35","male36","male37","male38","male39","male40","male41","male42","male43","male44","male45","male46","male48","male50"]
	var requested := OS.get_cmdline_user_args()
	if not requested.is_empty():
		for actor in requested:
			if not actors.has(actor):
				push_error("Unknown studio actor: " + actor)
				quit(1)
				return
		actors.assign(Array(requested))
	for name in actors:
		var shot = load("res://scenes/"+name+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		shot.caption.hide()
		var world: WorldEnvironment = shot.find_children("*","WorldEnvironment",true,false)[0]
		world.environment.background_color = Color.GREEN
		for part: MeshInstance3D in shot.find_children("*","MeshInstance3D",true,false):
			# Inspect the neck under removable garments that cover the entire nape.
			var covers_nape := part.name in ["Rain hood","Hood binding","Hood top seam"]
			if not part.skin or "Lock" in part.name or "Hair" in part.name or part.name.begins_with("Undercut") or covers_nape:
				part.hide()
			else:
				part.material_override = skin if part == shot.face else cloth
		var rig: Skeleton3D = shot.skeleton
		var idx := rig.find_bone("Chest")
		for frame in 168:
			shot.pose((frame+1)/24.)
			var chest := rig.get_bone_global_pose(idx)*rig.get_bone_global_rest(idx).affine_inverse()
			shot.camera.position = chest*Vector3(0,1.81,-.58)
			shot.camera.look_at(chest*Vector3(0,1.48,-.06))
			if name == "longshot":
				# The original gap appears at this low angle during the turn.
				shot.camera.position = Vector3(0,1.58,-.58)
				shot.camera.look_at(Vector3(0,1.45,0))
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			var half_width := 12 if name == "longshot" else 24
			for x in range(320-half_width,321+half_width):
				var seam := -1
				var skin_rows := 0
				for y in range(50,301):
					var c := image.get_pixel(x,y)
					if c.r > .9:
						skin_rows += 1
					if c.b > .9 and seam == -1 and skin_rows >= 8:
						seam = y
					if c.g > .8 or (seam >= 0 and c.r > .9):
						push_error("Nape break %s at frame %d column %d row %d" % [name,frame,x,y])
						quit(1)
						return
				if seam < 65 or seam > 283:
					push_error("Missing skin or cloth on %s at frame %d" % [name,frame])
					quit(1)
					return
		print("NAPE ",name," 168")
		shot.queue_free()
		await process_frame
	quit()
