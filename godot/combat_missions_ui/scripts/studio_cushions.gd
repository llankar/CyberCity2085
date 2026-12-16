extends RefCounted

static func salvaged(part: MeshInstance3D) -> ArrayMesh:
	var cloth := part.get_active_material(0) as BaseMaterial3D
	if not cloth or cloth.resource_name != "Safehouse worn upholstery" or part.get_surface_override_material(0):
		return null
	var box := part.get_aabb()
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://shaders/studio_furniture.gdshader")
	finish.set_shader_parameter("centre",box.get_center())
	finish.set_shader_parameter("extent",box.size*.5)
	finish.set_shader_parameter("padded",true)
	finish.set_shader_parameter("rounded_pads",true)
	finish.set_shader_parameter("dye",cloth.albedo_color)
	finish.set_shader_parameter("finish_map",preload("res://scripts/studio_materials.gd").texture_for("hide"))
	if part.mesh.get_surface_count() == 2:
		var art := part.get_active_material(1) as BaseMaterial3D
		if not art or not art.albedo_texture or part.get_surface_override_material(1):
			return null
		# The original illustrated tops each use a different atlas rectangle.
		var uv: PackedVector2Array = part.mesh.surface_get_arrays(1)[Mesh.ARRAY_TEX_UV]
		if uv.size() != 4:
			return null
		var rect := Rect2(uv[0],Vector2.ZERO)
		for corner in uv:
			rect = rect.expand(corner)
		finish.set_shader_parameter("art_rect",Vector4(rect.position.x,rect.position.y,rect.size.x,rect.size.y))
		finish.set_shader_parameter("artwork",art.albedo_texture)
	part.material_override = finish
	return build(box)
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
