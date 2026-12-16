extends RefCounted
## Material slots local to the arrival shot. Original GLBs stay shared.
const Surfaces = preload("res://scripts/studio_materials.gd")
var slots: Dictionary = {}
var shadows: Array[MeshInstance3D] = []

func dress_switchgear(part: MeshInstance3D) -> void:
	if part.name not in [&"Batch_Occludable_west_console",&"Batch_Occludable_west_substation"]:
		return
	for i in part.mesh.get_surface_count():
		var source := part.get_active_material(i) as BaseMaterial3D
		if not source or source.resource_name != "Substation switchgear casing weathered":
			continue
		if part.get_surface_override_material(i):
			return
		var finish := ShaderMaterial.new()
		finish.shader = preload("res://shaders/studio_switchgear.gdshader")
		finish.set_shader_parameter("grain",Surfaces.texture_for("alloy"))
		finish.set_shader_parameter("cabinet",part.name.ends_with("_console"))
		finish.set_shader_parameter("centre",part.get_aabb().get_center())
		finish.set_shader_parameter("extent",part.get_aabb().size*.5)
		part.set_surface_override_material(i,finish)
		slots[part] = i
		return

func dress_chamber(part: MeshInstance3D, origin: Vector3) -> void:
	if "_pods north_pods " not in str(part.name) or part.global_position.distance_to(origin) > 8.:
		return
	if part.mesh.get_surface_count() != 1 or part.get_surface_override_material(0):
		return
	var source := part.get_active_material(0) as BaseMaterial3D
	if not source or source.resource_name not in ["Lab containment blue glass","Lab brushed steel"]:
		return
	var box := part.get_aabb()
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://shaders/studio_chamber.gdshader")
	finish.set_shader_parameter("glass",source.resource_name == "Lab containment blue glass")
	finish.set_shader_parameter("centre",box.get_center())
	finish.set_shader_parameter("extent",box.size*.5)
	finish.set_shader_parameter("grain",Surfaces.texture_for("alloy"))
	part.set_surface_override_material(0,finish)
	slots[part] = 0

func dress(part: MeshInstance3D, origin: Vector3, vault: bool) -> void:
	var label := str(part.name)
	if vault:
		if not label.begins_with("Vault service case"):
			return
	elif "_forklift " not in label:
		return
	var box := part.get_aabb()
	var anchor := part.to_global(box.get_center()) if vault else part.get_parent_node_3d().global_position
	if anchor.distance_to(origin) > 9.:
		return
	for i in part.mesh.get_surface_count():
		var source := part.get_active_material(i) as BaseMaterial3D
		if not source or part.get_surface_override_material(i):
			continue
		var mat := ShaderMaterial.new()
		if vault:
			if source.resource_name != "Server bank graphite weathered":
				continue
			mat.shader = preload("res://shaders/studio_vault_case.gdshader")
		else:
			var paint := source.resource_name == "Forklift worn safety paint"
			var tire := source.resource_name == "Industrial forklift tire rubber"
			var seat := " seat " in label
			if not paint and not tire and not seat and source.resource_name != "Forklift worn frame steel":
				continue
			if tire or "counterweight" in label:
				contact(part,Vector2(.44,.34) if tire else Vector2(2.84,1.52))
			mat.shader = preload("res://shaders/studio_dock.gdshader")
			mat.set_shader_parameter("seat",seat)
			mat.set_shader_parameter("tire",tire)
			mat.set_shader_parameter("hub","wheel hub" in label)
			mat.set_shader_parameter("paint",paint)
		mat.set_shader_parameter("centre",box.get_center())
		mat.set_shader_parameter("extent",box.size*.5)
		mat.set_shader_parameter("grain",Surfaces.texture_for("rubber" if "tire" in source.resource_name else "alloy"))
		part.set_surface_override_material(i,mat)
		slots[part] = i
		break

func contact(part: MeshInstance3D, size: Vector2) -> void:
	var plane := PlaneMesh.new()
	plane.size = size
	var shade := MeshInstance3D.new()
	shade.mesh = plane
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/studio_dock_contact.gdshader")
	shade.material_override = mat
	# Attach beside the wheel so its axle rotation does not tilt the shadow.
	part.get_parent_node_3d().add_child(shade)
	shade.position = Vector3(part.position.x,-.022,part.position.z)
	shadows.append(shade)

func restore() -> void:
	for shade in shadows:
		shade.free()
	shadows.clear()
	for part in slots:
		part.set_surface_override_material(slots[part],null)
	slots.clear()
