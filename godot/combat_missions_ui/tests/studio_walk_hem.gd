extends RefCounted
## Conservative horizontal separation of the moving gloves and lower jacket.
## Negative values mean the projected envelopes overlap, not necessarily
## that the triangles intersect at the same height.
var hands := [PackedVector3Array(),PackedVector3Array()]
var coat := []
var minimum := INF
var worst := -1

func _init(rig: Skeleton3D, identity: String) -> void:
	var model := rig.get_parent()
	var glove := model.find_child("Gloves",true,false) as MeshInstance3D
	var rest: PackedVector3Array = glove.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var shapes := glove.mesh.surface_get_blend_shape_arrays(0)
	for side in ["L","R"]:
		var shape: PackedVector3Array = shapes[glove.find_blend_shape_by_name("Relax"+side)][Mesh.ARRAY_VERTEX]
		var points := PackedVector3Array()
		for i in rest.size():
			if (rest[i].x > 0) == (side == "L"):
				points.append(shape[i] if glove.mesh.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED else rest[i]+shape[i])
		hands[int(side == "R")] = points
	var prefix := "Jacket" if identity == "longshot" else "Jacket wrap"
	for node: MeshInstance3D in model.find_children(prefix+"*", "MeshInstance3D",true,false):
		if String(node.name).rstrip("0123456789._") != prefix:
			continue
		var data := node.mesh.surface_get_arrays(0)
		var points: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var bones: PackedInt32Array = data[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = data[Mesh.ARRAY_WEIGHTS]
		for i in points.size():
			if points[i].y > 1.12:
				continue
			var binds := []
			for j in 4:
				if weights[4*i+j] > 0:
					var b := bones[4*i+j]
					var bone := node.skin.get_bind_bone(b)
					if bone < 0:
						bone = rig.find_bone(node.skin.get_bind_name(b))
					binds.append([bone, node.skin.get_bind_pose(b)*points[i],weights[4*i+j]])
			coat.append(binds)

func sample(rig: Skeleton3D, frame: int) -> void:
	var outline := PackedVector2Array()
	var poses := []
	for i in rig.get_bone_count():
		poses.append(rig.get_bone_global_pose(i))
	for binds: Array in coat:
		var p := Vector3.ZERO
		for bind: Array in binds:
			p += (poses[bind[0]]*bind[1])*bind[2]
		outline.append(Vector2(p.x,p.z))
	var hull := Geometry2D.convex_hull(outline)
	if hull.size() < 3:
		minimum = -INF
		return
	for side in 2:
		var joint := rig.find_bone("ForearmL" if side == 0 else "ForearmR")
		var delta: Transform3D = poses[joint]*rig.get_bone_global_rest(joint).affine_inverse()
		var palm := PackedVector2Array()
		for point: Vector3 in hands[side]:
			var p := delta*point
			palm.append(Vector2(p.x,p.z))
		var glove := Geometry2D.convex_hull(palm)
		if glove.size() < 3:
			minimum = -INF
			return
		var best := -INF
		for i in 33:
			var axis := Vector2.RIGHT.rotated(PI*(i/32.-.5))
			if side == 1:
				axis.x *= -1.
			var inner := INF
			var outer := -INF
			for p in glove:
				inner = minf(inner,axis.dot(p))
			for p in hull:
				outer = maxf(outer,axis.dot(p))
			best = maxf(best,inner-outer)
		if best < minimum:
			minimum = best
			worst = frame
