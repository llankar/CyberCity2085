extends SceneTree
## Sample the moving hoops in the chest's rest frame. Both are rigidly bound.
const CELL := .008

func _initialize() -> void:
	review.call_deferred()

func skin_pose(rig: Skeleton3D, bone: int) -> Transform3D:
	return rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()

func review() -> void:
	var shot = load("res://scenes/null_studio.tscn").instantiate()
	root.add_child(shot)
	shot.set_process(false)
	var rig: Skeleton3D = shot.skeleton
	var head := rig.find_bone("Head")
	var chest := rig.find_bone("Chest")
	var bins := {}
	var hoops := PackedVector3Array()
	var counts := {"Stud hoop":4, "Collar pad":3, "Collar guard":3, "Collar rebate":6}
	for label in ["Raised collar","Collar roll","Collar guard","Collar pad","Collar rebate",
			"Collar facing","Collar lip","Collar cord","Stud hoop"]:
		var parts: Array[Node] = shot.find_children(label+"*", "MeshInstance3D", true, false)
		if parts.size() != counts.get(label,2):
			push_error("Missing trim "+label+" found "+str(parts.size()))
			quit(1)
			return
		for part: MeshInstance3D in parts:
			var vertices: PackedVector3Array = part.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
			if label == "Stud hoop":
				hoops.append_array(vertices)
				continue
			for p in vertices:
				if p.y < 1.26:
					continue
				var key := Vector3i((p/CELL).floor())
				if not bins.has(key):
					bins[key] = []
				bins[key].append(p)
	var gap := CELL
	var closest := -1
	for frame in 168:
		shot.pose(frame/24.)
		var relative := skin_pose(rig,chest).affine_inverse()*skin_pose(rig,head)
		for point in hoops:
			var p := relative*point
			if p.y < 1.30:
				push_error("Hoop entered the flexible lapel zone")
				quit(1)
				return
			var key := Vector3i((p/CELL).floor())
			for x in range(-1,2):
				for y in range(-1,2):
					for z in range(-1,2):
						var nearby = bins.get(key+Vector3i(x,y,z))
						if nearby == null:
							continue
						for v: Vector3 in nearby:
							var distance := p.distance_to(v)
							if distance < gap:
								gap = distance
								closest = frame
	print("HOOP_CLEARANCE 168 frames, lower bound mm ",gap*1000.," closest ",closest)
	quit(0 if gap > .004 and not hoops.is_empty() else 1)
