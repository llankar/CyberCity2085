extends RefCounted
## Install after catalogue setup so the animation player and sockets survive.
const Human = preload("res://scripts/studio_tactical_actor.gd")
const Robot = preload("res://scripts/studio_tactical_robot.gd")
const ROLES := {"rook":"samurai","oracle":"psi","null":"psi","longshot":"sniper","wraith-7":"robot"}
static var tactical_shaders := {}

static func animation_source(unit: Dictionary, fallback: String) -> String:
	var profile := str(unit.get("studio_profile",""))
	if Human.PROFILES.has(profile) and FileAccess.file_exists("res://cinematics/"+profile+"_studio.glb"):
		return Human.PROFILES[profile][0]
	return fallback

static func displayed_item(unit: Dictionary) -> String:
	var primary := str(unit.get("primary_visual",""))
	return primary if not primary.is_empty() else str(unit.get("sidearm_visual",""))

static func select_visual(actor: Node3D, selection: String) -> void:
	var driver: Node = actor.get_meta("studio_driver")
	if driver.arrival or driver.action_visual:
		return
	var use_secondary := not selection.is_empty() and selection == str(actor.get_meta("studio_sidearm_action"))
	var next: Node3D = actor.get_meta("studio_sidearm" if use_secondary else "studio_primary")
	if driver.carry != next:
		if driver is Human:
			driver.begin_swap(next)
		driver.carry.hide()
		driver.carry = next
		driver.sync_pose()

static func install(actor: Node3D, unit: Dictionary, layer: int, priority: int) -> bool:
	if actor.has_meta("studio_driver"):
		return false
	var identity := str(unit.get("studio_profile",""))
	# Pre-profile handoffs and standalone studio previews use the original cast.
	if not unit.has("studio_profile"):
		identity = str(unit.get("name","")).strip_edges().to_lower()
		if ROLES.get(identity,"") != str(unit.get("role","")).strip_edges().to_lower():
			return false
	if identity != "wraith-7" and not Human.PROFILES.has(identity):
		return false
	var robot := identity == "wraith-7"
	var filename := "wraith" if robot else identity
	if not FileAccess.file_exists("res://cinematics/"+filename+"_studio.glb"):
		return false
	var driver: Node = Robot.new() if robot else Human.new()
	var bound: bool = driver.bind(actor) if robot else driver.bind(actor,identity)
	if not bound:
		driver.free()
		return false
	# A visual prop only. Keep the catalogue action nodes and pick bounds intact.
	var item := displayed_item(unit)
	actor.set_meta("studio_item",item)
	var carry := preload("res://scripts/studio_arrival_prop.gd").build(item)
	if carry:
		carry.name = "StudioCarry"
		carry.hide()
		driver.source.add_child(carry)
		driver.carry = carry
		var secondary := str(unit.get("sidearm_visual",""))
		if not secondary.is_empty() and secondary != item:
			var other := preload("res://scripts/studio_arrival_prop.gd").build(secondary)
			if other:
				other.name = "StudioSidearm"
				other.hide()
				driver.source.add_child(other)
				actor.set_meta("studio_primary",carry)
				actor.set_meta("studio_sidearm",other)
				actor.set_meta("studio_sidearm_action",str(unit.get("sidearm_action","")))
		driver.sync_pose()
	actor.set_meta("studio_identity",identity)
	actor.set_meta("studio_driver",driver)
	var model: Node3D = driver.studio_model
	var meshes := model.find_children("*","MeshInstance3D",true,false)
	# Separate recruits sharing the same Arcade face by their jacket tabs.
	var accents := {"iris":Color("#ae83cf"),"null":Color("#56c4bd"),"siren":Color("#df774e")}
	var callsign := str(unit.get("name","")).to_lower()
	var bounds := AABB()
	var configured := {}
	for mesh: MeshInstance3D in meshes:
		mesh.layers |= layer
		var local := actor.global_transform.affine_inverse()*mesh.global_transform
		var box := local*mesh.get_aabb()
		bounds = bounds.merge(box) if bounds.has_volume() else box
		var material := mesh.get_active_material(0)
		if material is ShaderMaterial:
			if identity == "female08" and callsign == "lumen" and mesh.name.begins_with("Safety stripe"):
				material.set_shader_parameter("dye",Color("#f2ba58"))
			if identity == "female39" and callsign == "nova" and mesh.name.begins_with("Safety stripe"):
				material.set_shader_parameter("dye",Color("#ba7cf9"))
			if identity == "male47" and accents.has(callsign) and mesh.name.begins_with("Patch"):
				material.set_shader_parameter("dye",accents[callsign])
			# Several plates can share one finish. Never wrap a variant twice.
			if configured.has(material):
				continue
			configured[material] = true
			# Retain the uniform values from the cinematic material.
			var shader: Shader = material.shader
			if not tactical_shaders.has(shader):
				var variant := Shader.new()
				variant.code = "#define TACTICAL\n"+shader.code
				tactical_shaders[shader] = variant
			material.shader = tactical_shaders[shader]
		elif material is BaseMaterial3D:
			material = material.duplicate()
			material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
			mesh.material_override = material
		if material:
			material.render_priority = priority
	actor.set_meta("pick_meshes",meshes)
	actor.set_meta("actor_bounds",bounds)
	actor.set_meta("health_height",bounds.end.y)
	return true
