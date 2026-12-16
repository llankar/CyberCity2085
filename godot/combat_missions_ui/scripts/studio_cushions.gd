extends RefCounted
## Split the rectangular catalogue proxy into individually rounded pads.
## Keep the seat and backrest inside their shared tactical footprint.
static func build(box: AABB) -> ArrayMesh:
	var axis := Vector3.AXIS_X if box.size.x > box.size.z else Vector3.AXIS_Z
	var count := maxi(1,roundi(box.size[axis]/1.05))
	var width := box.size[axis]/count
	var half_size := box.size*.5
	half_size[axis] = width*.5-.004
	var radius := minf(.074,half_size[half_size.min_axis_index()]*.72)
	var core := half_size-Vector3.ONE*radius
	var form := BoxMesh.new()
	form.size = Vector3.ONE*2.
	form.subdivide_width = 15
	form.subdivide_height = 15
	form.subdivide_depth = 15
	var arrays := form.get_mesh_arrays()
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var vertices := PackedVector3Array()
	var normals := PackedVector3Array()
	var triangles := PackedInt32Array()
	for pad in count:
		var centre := box.get_center()
		centre[axis] += width*(pad+.5-count*.5)
		var start := vertices.size()
		for p in points:
			# Put more samples on curved returns than on planar sections.
			var q := Vector3(sin(p.x*PI*.5),sin(p.y*PI*.5),sin(p.z*PI*.5))*half_size
			var inside := q.clamp(-core,core)
			var normal := (q-inside).normalized()
			vertices.append(centre+inside+normal*radius)
			normals.append(normal)
		for index in indices:
			triangles.append(start+index)
	var result := ArrayMesh.new()
	var surface := []
	surface.resize(Mesh.ARRAY_MAX)
	surface[Mesh.ARRAY_VERTEX] = vertices
	surface[Mesh.ARRAY_NORMAL] = normals
	surface[Mesh.ARRAY_INDEX] = triangles
	result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface)
	return result
