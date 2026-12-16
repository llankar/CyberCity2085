extends SceneTree

const Studio = preload("res://scripts/studio_arrival.gd")


func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	var index := FileAccess.open(folder.path_join("captures.csv"), FileAccess.READ)
	if not index:
		quit(1)
		return
	index.get_csv_line()
	var checked := 0
	root.size = Vector2i(1920,1080)
	var intro = Studio.new()
	intro.field = load("res://scripts/visual_battlefield.gd").new()
	intro.actor = Node3D.new()
	root.add_child(intro.actor)
	intro.camera = Camera3D.new()
	root.add_child(intro.camera)
	var errors := 0
	var pattern := RegEx.create_from_string("(?m)^ENTRY_PATH \\(([^)]+)\\) \\(([^)]+)\\)")
	while index.get_position() < index.get_length():
		var row := index.get_csv_line()
		if row.size() != 4 or row[2] != "CAPTURED" or not row[0].is_valid_filename():
			errors += 1
			continue
		var log_text := FileAccess.get_file_as_string(folder.path_join(row[0]+".log"))
		var path := pattern.search(log_text)
		if not path:
			errors += 1
			continue
		checked += 1
		intro.actor.set_meta("studio_identity",row[1])
		var a := path.get_string(1).split_floats(",")
		var b := path.get_string(2).split_floats(",")
		if a.size() != 3 or b.size() != 3:
			errors += 1
			continue
		intro.start = Vector3(a[0],a[1],a[2])
		intro.end = Vector3(b[0],b[1],b[2])
		intro.forward = (intro.end-intro.start).normalized()
		intro.side = -1.0 if Vector3.UP.cross(intro.forward).dot(intro.end) < 0 else 1.0
		var worst := -100.0
		for i in 102:
			intro.frame_shot(i/24.0)
			for corner in [Vector2.ZERO,Vector2(1920,0),Vector2(0,1080),Vector2(1920,1080)]:
				var hit = Plane(Vector3.UP,0).intersects_ray(intro.camera.position,intro.camera.project_ray_normal(corner))
				worst = maxf(worst,100.0 if hit == null else maxf(absf(hit.x)-intro.field.GRID_COLS*.5,absf(hit.z)-intro.field.GRID_ROWS*.5))
		# A long inward crossing should end in front of the actor.
		# The short corner route must keep its safe following view.
		var camera_offset: Vector3 = intro.camera.position-intro.actor.position
		camera_offset.y = 0.
		var forward_view := camera_offset.normalized().dot(intro.forward)
		if row[0].begins_with("reveal-") and forward_view < .6:
			print("MISSING REVEAL ",row[0])
			errors += 1
		if row[0] == "medbay" and forward_view >= 0.:
			print("UNSAFE CORNER ",row[0])
			errors += 1
		if worst > 0.0:
			print("BORDER ",row[0]," ",worst)
			errors += 1
	print("CHECKED ",checked," ERRORS ",errors)
	intro.actor.free()
	intro.camera.free()
	intro.field.free()
	intro.free()
	quit(1 if errors or not checked else 0)
