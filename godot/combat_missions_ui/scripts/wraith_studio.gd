extends "res://scripts/studio_stage.gd"

const Surfaces = preload("res://scripts/studio_materials.gd")
var helmet: Node3D
var jaw: Node3D
var lenses: Array[StandardMaterial3D] = []
var core: StandardMaterial3D
var glow := OmniLight3D.new()

func _ready() -> void:
	var actor := load_actor("wraith_studio.glb")
	if not actor:
		return
	helmet = actor.find_child("Helmet",true,false)
	jaw = actor.find_child("Mandible",true,false)
	core = coat(actor,lenses)
	glow.position = Vector3(0,0,.139)
	glow.light_color = Color("#ff148a")
	glow.omni_range = .123
	helmet.add_child(glow)
	setup_stage(Color.WHITE, -.39)
	if core:
		# High, cool reflection on the pale side of the crown and collar.
		light(Vector3(.38,2.24,.39),Color("#c1ddff"),1.04)
		var bounce := OmniLight3D.new()
		bounce.position = Vector3(0,-.25,.211)
		bounce.light_color = Color("#ff8416")
		bounce.omni_range = .225
		bounce.light_energy = .42
		helmet.get_parent().add_child(bounce)
	caption.add_theme_constant_override("outline_size", 9)
	caption.add_theme_color_override("font_outline_color", Color("#090512"))
	print("WRAITH_READY ",lenses.size()," ",core != null)

static func emitter(radial: bool) -> GradientTexture2D:
	var texture := GradientTexture2D.new()
	texture.width = 128
	texture.height = 128
	texture.fill = GradientTexture2D.FILL_RADIAL if radial else GradientTexture2D.FILL_LINEAR
	texture.fill_from = Vector2(.5,.5) if radial else Vector2(.5,0)
	texture.fill_to = Vector2(.5,1)
	var ramp := Gradient.new()
	if radial:
		ramp.offsets = PackedFloat32Array([0,.43,.68,.77,.91,1])
		ramp.colors = PackedColorArray([Color.WHITE,Color("#ffcf66"),Color("#e87123"),
			Color("#ffba42"),Color("#e65b16"),Color("#551408")])
	else:
		ramp.offsets = PackedFloat32Array([0,.32,.475,.525,.68,1])
		ramp.colors = PackedColorArray([Color("#54033a"),Color("#fc0575"),Color("#ffb4eb"),
			Color("#ffb4eb"),Color("#fc0575"),Color("#54033a")])
	texture.gradient = ramp
	return texture

static func coat(actor: Node3D, optics: Array[StandardMaterial3D], battlefield := false) -> StandardMaterial3D:
	var reactor: StandardMaterial3D
	var finishes := {}
	for model: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var mat := model.mesh.surface_get_material(0) as StandardMaterial3D
		if "--clay" in OS.get_cmdline_user_args():
			var clay := StandardMaterial3D.new()
			clay.albedo_color = Color("#898989")
			clay.roughness = .96
			model.material_override = clay
		elif model.name.begins_with("Optic"):
			mat.emission_enabled = true
			mat.albedo_color = Color("#48072c")
			mat.emission = Color.WHITE
			mat.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			mat.emission_texture = emitter(false)
			optics.append(mat)
		elif mat.resource_name == "Reactor":
			reactor = mat
			reactor.emission_enabled = true
			reactor.albedo_color = Color("#521302")
			reactor.emission = Color.WHITE
			reactor.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
			reactor.emission_texture = emitter(true)
		else:
			if finishes.has(mat):
				model.material_override = finishes[mat]
				continue
			var shell := ShaderMaterial.new()
			finishes[mat] = shell
			shell.shader = preload("res://shaders/studio_alloy.gdshader")
			shell.set_shader_parameter("paint", mat.albedo_color)
			shell.set_shader_parameter("metallic", mat.metallic)
			shell.set_shader_parameter("roughness", mat.roughness)
			shell.set_shader_parameter("satin", battlefield)
			shell.set_shader_parameter("machined", true)
			shell.set_shader_parameter("relief", .00021)
			shell.set_shader_parameter("surface_data", Surfaces.texture_for("alloy"))
			model.material_override = shell
	return reactor

func pose(t: float) -> void:
	var scan := smoothstep(.5,1.9,t)
	var settle := smoothstep(4.4,5.75,t)
	var push := smoothstep(0,7,t)
	helmet.rotation = Vector3(-.135 + .14*scan - .047*settle,
		.36 - .52*scan + .24*settle, .046 - .082*scan)
	var transmission := 0.0
	for beat in [2.05,2.38,2.7,3.38,3.62,3.98]:
		transmission = maxf(transmission,1.0-smoothstep(.02,.145,absf(t-beat)))
	jaw.position.y = -.006*transmission
	var pulse := 1.0 - .88*(1.0-smoothstep(.018,.11,absf(t-1.42)))
	for lens in lenses:
		lens.emission_energy_multiplier = (1.55 + .66*transmission)*pulse
	glow.light_energy = 0.0 if lenses.is_empty() else (.56+.14*transmission)*pulse
	if core:
		core.emission_energy_multiplier = 1.45 + transmission + .28*sin(t*3)
	camera.position = Vector3(.56,1.49,1.23).lerp(Vector3(.36,1.535,.95),push)
	camera.look_at(Vector3(0,lerpf(1.426,1.47,push),.045),Vector3.UP)
	caption.text = "Wraith-7  ·  Canal rétabli. Je l’entends." if t > 1.92 and t < 4.5 else ""
