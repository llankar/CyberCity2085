extends SceneTree

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var args := OS.get_cmdline_user_args()
	var model := "wraith"
	if not args.is_empty() and args[0].begins_with("--model="):
		model = args[0].trim_prefix("--model=")
		args.remove_at(0)
	if model not in preload("res://scripts/studio_tactical_robot.gd").MODELS.values():
		quit(1)
		return
	if args.is_empty():
		root.size = Vector2i(1920,1080)
	var shot = load("res://scenes/%s_studio.tscn"%model).instantiate()
	root.add_child(shot)
	shot.set_process(false)
	if not args.is_empty():
		var sheet := Image.create_empty(3*480,4*270,false,Image.FORMAT_RGB8)
		var times := [.45,25./24.,1.18,1.4,1.64,1.94,2.52,3.21,3.57,3.88,4.21,5.08]
		for i in times.size():
			shot.pose(times[i])
			await process_frame
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image()
			image.convert(Image.FORMAT_RGB8)
			image.resize(480,270,Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(image,Rect2i(0,0,480,270),Vector2i(i%3*480,floori(i/3.)*270))
		quit(sheet.save_png(args[0]))
		return
	# Measure the positive-X receiver from the imported helmet at rest.
	var grille := 0.
	var receiver := 0.
	var grille_radius := .013 * (.83 if model == "robot01" else 1.)
	var receiver_radius := .032 * (.83 if model == "robot01" else 1.)
	for part: MeshInstance3D in shot.helmet.find_children("Ear plate*", "MeshInstance3D", true, false):
		var bounds: AABB = part.transform * part.get_aabb()
		if bounds.position.x > 0.:
			grille = bounds.end.x+.0005
			grille_radius = bounds.size.y*.5
			receiver_radius = .025 if model == "robot03" else .032
	for part: MeshInstance3D in shot.helmet.find_children("Audio*", "MeshInstance3D", true, false):
		var bounds: AABB = part.transform * part.get_aabb()
		if bounds.position.x <= 0.:
			continue
		if part.name.begins_with("Audio fin"):
			grille = maxf(grille,bounds.end.x)
		elif bounds.size.y >= 1.96*receiver_radius:
			receiver = maxf(receiver,bounds.end.x)
	if grille <= receiver or receiver <= 0.:
		push_error("Missing earpiece")
		quit(1)
		return
	var shapes := {}
	var core: MeshInstance3D
	for part: MeshInstance3D in shot.chassis.find_children("Core*", "MeshInstance3D", true, false):
		if part.mesh.surface_get_material(0) == shot.core:
			core = part
	if not core:
		push_error("Missing luminous reactor")
		quit(1)
		return
	var emitter: PackedVector3Array = core.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var clearance := INF
	for mesh: MeshInstance3D in shot.forearm.find_children("*","MeshInstance3D",true,false):
		shapes[mesh] = mesh.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var peak := 0.
	var last_pos: Vector3 = shot.tips[1].global_position
	var gap := INF
	var contact := 0.
	var sleeve := INF
	var guard := INF
	var shields: Array[AABB] = []
	var shield_gap := INF
	if model == "robot08":
		for prefix in ["Raised collar shield", "Collar gold edge", "Exhaust port"]:
			for panel: MeshInstance3D in shot.chassis.find_children(prefix+"*", "MeshInstance3D", false, false):
				shields.append(panel.transform * panel.get_aabb())
		if shields.is_empty():
			quit(1)
			return
	var expected: int = {"robot02":6,"robot04":4,"robot05":6,"robot09":4,"robot18":6}.get(model,2)
	if shot.glints.size() != expected or shot.glints[0].get_parent() == shot.glints[1].get_parent():
		push_error("Missing paired optical reflections")
		quit(1)
		return
	if model == "robot18":
		var ruby := 0
		for glow: OmniLight3D in shot.glints:
			var red := glow.get_parent().name.begins_with("Optic ruby")
			var lens := glow.get_parent() as MeshInstance3D
			var ramp: GradientTexture2D = lens.material_override.emission_texture
			if red:
				ruby += 1
			if (glow.light_color.r > glow.light_color.b) != red or (ramp.gradient.colors[1].r > ramp.gradient.colors[1].b) != red:
				push_error("Polar reflection and lens mismatch")
				quit(1)
				return
		if ruby != 4:
			quit(1)
			return
	var light_track := PackedFloat32Array()
	var travel_track := PackedFloat32Array()
	var initial: Transform3D = shot.palm.global_transform
	for frame in 168:
		shot.pose(frame/24.)
		if not shot.spill or not is_equal_approx(shot.spill.light_energy, .62*shot.core.emission_energy_multiplier):
			push_error("Detached reactor light at frame %d" % frame)
			quit(1)
			return
		light_track.append(shot.glints[0].light_energy)
		travel_track.append(-shot.jaw.position.y)
		for glow in shot.glints:
			if not glow.get_parent().name.begins_with("Optic") or not is_equal_approx(glow.light_energy,light_track[frame]):
				push_error("Asymmetric visor reflection")
				quit(1)
				return
		var line_active := frame >= 47 and frame < 108
		if line_active:
			for point in emitter:
				var pixel: Vector2 = shot.camera.unproject_position(core.to_global(point))
				clearance = minf(clearance,shot.caption.position.y-pixel.y)
			if clearance < root.get_visible_rect().size.y*.012:
				push_error("Reactor within caption margin at frame %d: %.2f px" % [frame,clearance])
				quit(1)
				return
		if shot.caption.text.is_empty() == line_active or (line_active and shot.caption_shade.modulate.a < .99):
			push_error("Missing or mistimed Wraith caption at frame %d" % frame)
			quit(1)
			return
		if (frame < 43 or frame >= 112) and shot.caption_shade.modulate.a > .001:
			push_error("Caption shadow remained on armour")
			quit(1)
			return
		var tip: Vector3 = shot.tips[1].global_position
		var speed: float = 24.*tip.distance_to(last_pos)
		peak = maxf(peak,speed)
		last_pos = tip
		var nearest := INF
		var finger := false
		var last := 0.
		for slide: Node3D in shot.slides:
			if slide.position.z < last or slide.position.z-last > .05101:
				push_error("Elbow sleeve disconnected")
				quit(1)
				return
			last = slide.position.z
		if not is_equal_approx(last,shot.forearm.position.z):
			quit(1)
			return
		for mesh: MeshInstance3D in shapes:
			var local: Transform3D = shot.helmet.global_transform.affine_inverse()*mesh.global_transform
			var upper: Transform3D = shot.arm.global_transform.affine_inverse()*mesh.global_transform
			if not shields.is_empty():
				var rel: Transform3D = shot.chassis.global_transform.affine_inverse()*mesh.global_transform
				var bounds := rel * mesh.get_aabb()
				for shield in shields:
					var delta := (bounds.position-shield.end).max(shield.position-bounds.end)
					var separation := delta[delta.max_axis_index()]
					shield_gap = minf(shield_gap,separation)
			for v: Vector3 in shapes[mesh]:
				var p := local*v
				var g := upper*v
				# Check the upper arm barrel and the forward shoulder chamfer.
				if g.y > -.24 and g.y < -.105:
					sleeve = minf(sleeve,Vector2(g.x,g.z).length()-.086)
				if absf(g.x)<.09 and g.y>-.11 and g.y<.09:
					guard = minf(guard,g.z-(.1142-.23*g.x-.06*g.y))
				# Two nested envelopes around the grille and outer receiver.
				var radius := Vector2(p.y-.023,p.z+.004).length()
				var d := minf(maxf(p.x-grille,radius-grille_radius),maxf(p.x-receiver,radius-receiver_radius))
				if d < nearest:
					nearest = d
					finger = mesh.name.begins_with("Finger pad")
		gap = minf(gap,nearest)
		if frame >= 45 and frame <= 75:
			contact = maxf(contact,nearest)
			if not finger:
				push_error("Missed finger contact at %d" % frame)
				quit(1)
				return
	var flashes := maxima(light_track)
	var strokes := maxima(travel_track)
	print("REPLY_TIMING ",flashes," ",strokes)
	if flashes.size() != 8 or strokes.size() != 8 or light_track[34] > .1:
		quit(1)
		return
	for i in flashes.size():
		if strokes[i]-flashes[i] not in [1,2]:
			push_error("Mandible out of sync")
			quit(1)
			return
	if travel_track[77] > .00001 or travel_track[55] >= travel_track[56] or travel_track[56] < .005:
		push_error("Missing inter-clause pause or emphasis")
		quit(1)
		return
	print("TIP_SPEED_MPS ",peak)
	if not shields.is_empty():
		print("SHIELD_GAP_MM ",shield_gap*1000)
		if shield_gap < .001:
			quit(1)
			return
	print("CAPTION_CLEARANCE_PX ",clearance)
	print("LISTEN_MM ",gap*1000," ",contact*1000," ",sleeve*1000," ",guard*1000)
	var restored := initial.is_equal_approx(shot.palm.global_transform)
	quit(0 if gap >= 0 and contact < .003 and sleeve > 0 and guard > 0 and peak < 3. and restored else 1)

func maxima(values: PackedFloat32Array) -> Array[int]:
	var frames: Array[int] = []
	for i in range(46,108):
		if values[i-1] < values[i] and values[i] >= values[i+1]:
			frames.append(i)
	return frames
