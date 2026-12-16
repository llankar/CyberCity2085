extends RefCounted

## Match the footprint painted beneath each top, including all four feet.
static func build(top: MeshInstance3D, stage: SubViewport) -> MeshInstance3D:
	var bounds := top.global_transform*top.get_aabb()
	var half_size := Vector2(bounds.size.x,bounds.size.z)*.5
	# Command Deck has an illustrated brass foot rail outside the top.
	# Cover its baked footprint without moving the four contact shadows.
	var border := Vector2(.16,.23) if top.name == &"west_middle_table worktop" else Vector2(.062,.062)
	var extent := half_size+border
	var plate := BoxMesh.new()
	plate.size = Vector3(extent.x*2.,.025,extent.y*2.)
	var base := MeshInstance3D.new()
	base.mesh = plate
	base.position = Vector3(bounds.get_center().x,-.0125,bounds.get_center().z)
	base.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://shaders/studio_table_base.gdshader")
	finish.set_shader_parameter("extent",extent)
	finish.set_shader_parameter("feet",half_size*Vector2(.71,.70))
	finish.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
	base.material_override = finish
	stage.add_child(base)
	return base
