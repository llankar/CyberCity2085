extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var stage = load("res://scenes/null_studio.tscn").instantiate()
	root.add_child(stage)
	stage.set_process(false)
	var peaks := {}
	var frames := {}
	for frame in range(18, 50):
		stage.pose(frame / 24.0)
		for lock: MeshInstance3D in stage.fringe:
			var group := String(lock.name).split("_")[0]
			var value := lock.get_blend_shape_value(lock.find_blend_shape_by_name("Sway"))
			if not is_finite(value) or value < 0 or value > 1:
				quit(1)
				return
			if value > peaks.get(group, 0.0):
				peaks[group] = value
				frames[group] = frame
	print("FRINGE_PEAKS ", frames, " ", peaks)
	if not frames.has_all(["Lock Fringe", "Lock Veil"]) or frames["Lock Veil"] < frames["Lock Fringe"] + 2:
		quit(1)
		return
	print("FRINGE_DELAY_OK")
	quit()
