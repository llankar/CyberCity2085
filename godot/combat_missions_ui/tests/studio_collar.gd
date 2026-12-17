extends SceneTree
## Separating planes for the two chassis rails and the animated helmet.

func _initialize() -> void:
	call_deferred("review")

func review() -> void:
	root.size = Vector2i(1920,1080)
	var args := OS.get_cmdline_user_args()
	var model := "wraith" if args.is_empty() else args[0]
	if model not in preload("res://scripts/studio_tactical_robot.gd").MODELS.values():
		quit(1)
		return
	var shot = load("res://scenes/%s_studio.tscn"%model).instantiate()
	root.add_child(shot)
	var city: MeshInstance3D = shot.find_children("*","MeshInstance3D",false,false).front()
	var bounds := city.get_aabb()
	var camera: Camera3D = shot.camera
	var margin := INF
	var helmet: Node3D = shot.helmet
	var chassis := helmet.get_parent() as Node3D
	var limit := INF
	var rails := []
	for label in ["rail","runner","ceramic","recess","index","signal","cap","pivot"]:
		var parts := chassis.find_children("Collar "+label+"*", "MeshInstance3D", false, false)
		if parts.size() < 2:
			quit(1)
			return
		rails.append_array(parts)
	if model == "robot08":
		for label in ["Raised collar shield", "Collar gold edge", "Exhaust port"]:
			var panels := chassis.find_children(label+"*", "MeshInstance3D", false, false)
			if panels.size() < 2:
				quit(1)
				return
			rails.append_array(panels)
	# Both planes slope outwards above the collar pivot.
	var axis := Vector3(1,-.48,0).normalized()
	for rail: MeshInstance3D in rails:
		for v: Vector3 in rail.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			var p := rail.transform * v
			limit = minf(limit,axis.x*absf(p.x)+axis.y*p.y)
	var shapes := {}
	for part: MeshInstance3D in helmet.find_children("*","MeshInstance3D",true,false):
		shapes[part] = part.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var gap := INF
	for frame in 168:
		shot.pose(frame/24.0)
		var size := camera.get_viewport().get_visible_rect().size
		for corner in [Vector2.ZERO, Vector2(size.x,0), Vector2(0,size.y), size]:
			var ray := camera.project_ray_normal(corner)
			var hit = Plane(Vector3.BACK,city.global_position.z).intersects_ray(camera.global_position,ray)
			if hit == null:
				quit(1)
				return
			var p := city.to_local(hit)
			margin = minf(margin,minf(bounds.size.x*.5-absf(p.x),bounds.size.y*.5-absf(p.y)))
		for part: MeshInstance3D in shapes:
			var local := chassis.global_transform.affine_inverse()*part.global_transform
			for v: Vector3 in shapes[part]:
				var p := local*v
				gap = minf(gap,limit-axis.x*absf(p.x)-axis.y*p.y)
	print("COLLAR_CLEARANCE_MM ",gap*1000.)
	print("BACKDROP_MARGIN_MM ",margin*1000.)
	quit(0 if is_finite(gap) and gap > .002 and is_finite(margin) and margin > .01 else 1)
