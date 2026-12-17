extends SceneTree

const RobotStage = preload("res://scripts/wraith_studio.gd")
const Materials = preload("res://scripts/studio_materials.gd")
## Capture selected standalone studies at their authored 24 fps pose times.
## Godot --script res://tests/studio_takes.gd -- OUTPUT ACTOR... [--clay] [--proof] [--angles]

func _initialize() -> void:
	capture.call_deferred()

func capture() -> void:
	var args := OS.get_cmdline_user_args()
	var clay := "--clay" in args
	var angles := "--angles" in args
	args.erase("--angles")
	var proof := "--proof" in args or angles
	args.erase("--clay")
	args.erase("--proof")
	if args.size() < 2:
		push_error("Expected output directory and at least one actor")
		quit(1)
		return
	var folder := args[0]
	if not folder.is_absolute_path() or not DirAccess.dir_exists_absolute(folder):
		push_error("Provide an existing absolute output directory")
		quit(1)
		return
	root.size = Vector2i(1920,1080)
	var frames := [24,81,131] if proof else range(168)
	for actor: String in args.slice(1):
		var path := folder.path_join(actor+("_clay" if clay else ""))
		if angles:
			path += "_angles"
		if actor not in ["longshot","oracle","null","rook","wraith","robot01","robot02","robot03","robot04","robot05","robot06","robot07","robot08","robot09","robot10","robot11","robot12","robot13","male47","female08","male07","male20","male25","female29","female44","female39","female02","female04","female07","female10","female01","female03","female05","female09","female11","female12","female13","female14","female15","female16","female17","female18","female19","female20","female21","female22","female23","female24","female25","female26","female27","female28","female30","female31","female32","female33","female34","female35","female36","female37","female38","female40","female41","female42","female43","female45","female46","female47","female48","female49","female50","male01","male02","male03","male04","male05","male06","male08","male09","male10","male11","male12","male13","male15","male17","male18","male19","male21","male22","male23","male24","male26","male27","male28","male29","male30","male31","male32","male33","male34","male35","male36","male37","male38","male39","male40","male41","male42","male43","male44","male45","male46","male48","male50"] or DirAccess.dir_exists_absolute(path) or DirAccess.make_dir_absolute(path) != OK:
			push_error("Unknown actor or unavailable output path "+actor)
			quit(1)
			return
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		for frame: int in frames:
			if angles:
				# Freeze one closed-mouth pose and change yaw only.
				var yaw := (frames.find(frame)-1)*.52
				shot.pose(5.65)
				if shot is RobotStage:
					shot.chassis.rotation = Vector3.ZERO
					shot.helmet.rotation = Vector3(0,yaw,0)
				else:
					shot.turn("Chest",Vector3.ZERO)
					shot.turn("Neck",Vector3.ZERO)
					shot.turn("Head",Vector3(.02,yaw,0))
					for eye in ["EyeL","EyeR"]:
						shot.turn(eye,Vector3(.01,-.51*yaw+(-.021 if eye=="EyeL" else .021),0))
				shot.camera.position = Vector3(0,1.535,1.10)
				shot.camera.look_at(Vector3(0,1.51,.075),Vector3.UP)
				shot.caption.text = ""
			else:
				shot.pose((frame+1)/24.)
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			if image.get_size() != Vector2i(1920,1080) or image.save_jpg(path.path_join("%03d.jpg"%frame),.99) != OK:
				push_error("Capture failed for %s at frame %d" % [actor,frame])
				quit(1)
				return
		shot.queue_free()
		await process_frame
		await process_frame
		print("TAKE ",actor," ",frames.size())
	Materials.textures.clear()
	await process_frame
	quit()
