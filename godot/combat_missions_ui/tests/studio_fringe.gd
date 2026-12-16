extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	for actor in ["longshot","rook","oracle"]:
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		if shot.fringe.is_empty():
			quit(1)
			return
		var peak := 1.56 if actor == "oracle" else 1.1
		for time in [0.,peak,peak+1.,6.9]:
			shot.pose(time)
			for strand: MeshInstance3D in shot.fringe:
				var amplitude := strand.get_blend_shape_value(strand.find_blend_shape_by_name("Sway"))
				var curl := strand.name.begins_with("Lock Curl")
				if not is_finite(amplitude) or (time == peak and curl and amplitude < .68) or (time != peak and absf(amplitude-.3) > .1):
					quit(1)
					return
		if actor == "oracle":
			# Check both reversals and seek backwards into the first.
			var first : Array[float] = []
			for time in [1.38,4.64,1.38]:
				shot.pose(time)
				var weights : Array[float] = []
				for lock: MeshInstance3D in shot.fringe:
					if lock.name.begins_with("Lock Sweep"):
						weights.append(lock.get_blend_shape_value(lock.find_blend_shape_by_name("Sway")))
				print("ORACLE_SWEEP ",time," ",weights)
				if weights.size() != 5 or weights.max()-weights.min() < .05:
					quit(1)
					return
				if time == 1.38:
					if not first.is_empty() and first != weights:
						quit(1)
						return
					first = weights
			var maxima := {}
			var times := {}
			for frame in range(30,49):
				shot.pose(frame/24.)
				for lock: MeshInstance3D in shot.fringe:
					var kind := String(lock.name).split("_")[0]
					var weight := lock.get_blend_shape_value(lock.find_blend_shape_by_name("Sway"))
					if weight > maxima.get(kind,0.):
						maxima[kind] = weight
						times[kind] = frame
			print("ORACLE_HAIR ",times)
			if not times.has_all(["Lock Sweep","Lock Curl"]) or times["Lock Curl"]-times["Lock Sweep"] < 2:
				quit(1)
				return
			if maxima["Lock Sweep"] < .85 or maxima["Lock Sweep"] > .98:
				quit(1)
				return
		print("CURL_SETTLED ",actor)
		shot.free()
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
