extends RefCounted
## Install after catalogue setup so the animation player and sockets survive.
const Human = preload("res://scripts/studio_tactical_actor.gd")
const Robot = preload("res://scripts/studio_tactical_robot.gd")
const ROLES := {"rook":"samurai","oracle":"psi","null":"psi","longshot":"sniper","wraith-7":"robot"}
static var tactical_shaders := {}

static func install(actor: Node3D, unit: Dictionary, layer: int, priority: int) -> bool:
	var identity := str(unit.get("name","")).strip_edges().to_lower()
	if not ROLES.has(identity) or ROLES[identity] != str(unit.get("role","")).strip_edges().to_lower():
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
	actor.set_meta("studio_identity",identity)
	actor.set_meta("studio_driver",driver)
	var model: Node3D = driver.studio_model
	var meshes := model.find_children("*","MeshInstance3D",true,false)
	var bounds := AABB()
	var configured := {}
	for mesh: MeshInstance3D in meshes:
		mesh.layers |= layer
		var local := actor.global_transform.affine_inverse()*mesh.global_transform
		var box := local*mesh.get_aabb()
		bounds = bounds.merge(box) if bounds.has_volume() else box
		var material := mesh.get_active_material(0)
		if material is ShaderMaterial:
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
