extends SceneTree
## Check the sides of the raised collar against posed skin in chest space.
## This does not cover the open front or the join at the back.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var shot = load("res://scenes/longshot_studio.tscn").instantiate()
	root.add_child(shot)
	shot.set_process(false)
	var rig: Skeleton3D = shot.skeleton
	var face: MeshInstance3D = shot.face
	var chest := rig.find_bone("Chest")
	var sides := [INF,INF]
	for part: MeshInstance3D in rig.get_parent().find_children("Raised lapel*","MeshInstance3D",true,false):
		var data := part.mesh.surface_get_arrays(0)
		var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
		for i in points.size():
			var p := points[i]
			if p.y < 1.4 or p.z < -.03 or p.z > .08:
				continue
			for j in 4:
				if weights[4*i+j] > 0. and joint(rig,part,bones[4*i+j]) != chest:
					push_error("Collar moved outside chest space")
					quit(1)
					return
			var side := int(p.x > 0)
			sides[side] = minf(sides[side],absf(p.x))
	var data := face.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
	var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
	var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
	var selects := PackedInt32Array()
	for i in points.size():
		if points[i].y > 1.35 and points[i].y < 1.51 and absf(points[i].x) < .11:
			selects.append(i)
	var offsets := []
	var shapes := face.mesh.surface_get_blend_shape_arrays(0)
	for shape in shapes:
		var positions: PackedVector3Array = shape[Mesh.ARRAY_VERTEX]
		if face.mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED:
			for i in selects:
				positions[i] -= points[i]
		offsets.append(positions)
	var clearance := [INF,INF]
	var moved := points.duplicate()
	var worst := [-1,-1]
	for frame in 168:
		shot.pose(frame/24.)
		var local := rig.get_bone_global_rest(chest)*rig.get_bone_global_pose(chest).affine_inverse()
		var poses: Array[Transform3D] = []
		for b in face.skin.get_bind_count():
			poses.append(local*rig.get_bone_global_pose(joint(rig,face,b))*face.skin.get_bind_pose(b))
		for i in selects:
			moved[i] = points[i]
		for k in offsets.size():
			var amount := face.get_blend_shape_value(k)
			if amount != 0.:
				var delta: PackedVector3Array = offsets[k]
				for i in selects:
					moved[i] += amount*delta[i]
		for i in selects:
			var p := Vector3.ZERO
			for j in 4:
				var index := 4*i+j
				if weights[index] > 0.:
					p += (poses[bones[index]]*moved[i])*weights[index]
			if p.y < 1.4 or p.y > 1.46 or p.z < -.03 or p.z > .08:
				continue
			var side := int(p.x > 0)
			var gap: float = sides[side]-absf(p.x)
			if gap < clearance[side]:
				clearance[side] = gap
				worst[side] = frame
	print("COLLAR_SIDES 168 ",sides," clearance ",clearance," frames ",worst)
	quit(0 if clearance.min() > .006 and clearance.max() < .05 else 1)

func joint(rig: Skeleton3D, part: MeshInstance3D, bind: int) -> int:
	var id := part.skin.get_bind_bone(bind)
	return id if id >= 0 else rig.find_bone(part.skin.get_bind_name(bind))
