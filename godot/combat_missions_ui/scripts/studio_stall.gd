extends RefCounted

static func finish(part: MeshInstance3D) -> ShaderMaterial:
	var label := str(part.name)
	var support := label.begins_with("Salvaged canopy post") or label.begins_with("Scavenger counter trestle")
	var counter := label.begins_with("Salvaged market counter")
	var tray := label.begins_with("Scavenger parts bin")
	if not (support or counter or tray or label.begins_with("Scavenger recovered machine part")):
		return null
	for index in part.mesh.get_surface_count():
		if part.get_surface_override_material(index):
			return null
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/studio_stall.gdshader")
	mat.set_shader_parameter("alloy",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
	mat.set_shader_parameter("support",support)
	mat.set_shader_parameter("counter",counter)
	mat.set_shader_parameter("tray",tray)
	mat.set_shader_parameter("centre",part.get_aabb().get_center())
	mat.set_shader_parameter("extent",part.get_aabb().size*.5)
	return mat
