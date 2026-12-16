extends SceneTree
## Separating planes for the two chassis rails and the animated helmet.

func _initialize() -> void:
	call_deferred("review")

func review() -> void:
	var shot = load("res://scenes/wraith_studio.tscn").instantiate()
	root.add_child(shot)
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
		for part: MeshInstance3D in shapes:
			var local := chassis.global_transform.affine_inverse()*part.global_transform
			for v: Vector3 in shapes[part]:
				var p := local*v
				gap = minf(gap,limit-axis.x*absf(p.x)-axis.y*p.y)
	print("COLLAR_CLEARANCE_MM ",gap*1000.)
	quit(0 if is_finite(gap) and gap > .002 else 1)
