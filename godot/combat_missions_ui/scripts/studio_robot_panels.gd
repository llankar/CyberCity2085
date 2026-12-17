extends RefCounted
## Combine opaque plates only within one rigid joint and one alloy finish.
## Keep local paint coordinates for the procedural shader, even on rotated bolts.

static func combine(model: Node3D) -> void:
	var groups := {}
	for panel: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		if not panel.material_override is ShaderMaterial or panel.get_child_count() or panel.mesh.get_surface_count() != 1:
			continue
		# These contact patches are sampled separately during knockdown.
		if panel.name.begins_with("Lumbar") or panel.name.begins_with("Sacral") or panel.name.begins_with("Dorsal") or panel.name.begins_with("Scapula"):
			continue
		var pivot := panel.get_parent()
		if not groups.has(pivot):
			groups[pivot] = {}
		var finish := panel.material_override
		if not groups[pivot].has(finish):
			groups[pivot][finish] = []
		groups[pivot][finish].append(panel)
	for pivot in groups:
		for panels in groups[pivot].values():
			if panels.size() > 1:
				merge(panels)

static func merge(panels: Array) -> void:
	var tool := SurfaceTool.new()
	var local := PackedVector3Array()
	var normals := PackedVector3Array()
	for panel: MeshInstance3D in panels:
		var data := panel.mesh.surface_get_arrays(0)
		local.append_array(data[Mesh.ARRAY_VERTEX])
		normals.append_array(data[Mesh.ARRAY_NORMAL])
		tool.append_from(panel.mesh,0,panel.transform)
	var arrays := tool.commit_to_arrays()
	if arrays[Mesh.ARRAY_VERTEX].size() != local.size():
		return
	arrays[Mesh.ARRAY_CUSTOM0] = local.to_byte_array().to_float32_array()
	arrays[Mesh.ARRAY_CUSTOM1] = normals.to_byte_array().to_float32_array()
	var mesh := ArrayMesh.new()
	var flags := (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM0_SHIFT) | (Mesh.ARRAY_CUSTOM_RGB_FLOAT << Mesh.ARRAY_FORMAT_CUSTOM1_SHIFT)
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays,[],{},flags)
	if mesh.get_surface_count() != 1:
		return
	var first: MeshInstance3D = panels.front()
	mesh.surface_set_material(0,first.mesh.surface_get_material(0))
	first.mesh = mesh
	first.transform = Transform3D.IDENTITY
	for i in range(1,panels.size()):
		panels[i].free()
