extends Node3D
## Standalone cinematic character. Coordinates are in metres.

var camera := Camera3D.new()
var skeleton: Skeleton3D
var face: MeshInstance3D
var elapsed := 0.0
var caption := Label.new()

func _ready() -> void:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var path := ProjectSettings.globalize_path("res://cinematics/longshot_studio.glb")
	if doc.append_from_file(path, state) != OK:
		get_tree().quit(1)
		return
	var actor := doc.generate_scene(state)
	add_child(actor)
	skeleton = actor.find_children("*", "Skeleton3D", true, false).front()
	for model: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if model.get_blend_shape_count() > 0:
			face = model
			var skin := ShaderMaterial.new()
			skin.shader = preload("res://shaders/studio_skin.gdshader")
			skin.set_shader_parameter("portrait", model.mesh.surface_get_material(0).albedo_texture)
			model.material_override = skin
		else:
			var source := model.mesh.surface_get_material(0) as StandardMaterial3D
			source.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
			source.metallic_specular = 0.15
			if model.name.begins_with("Globe") or model.name.begins_with("Iris") or model.name.begins_with("Pupil"):
				var ocular := ShaderMaterial.new()
				ocular.shader = preload("res://shaders/studio_eye.gdshader")
				ocular.set_shader_parameter("iris", model.name.begins_with("Iris"))
				ocular.set_shader_parameter("pupil", model.name.begins_with("Pupil"))
				model.material_override = ocular
			elif not model.name.begins_with("Stud"):
				var fabric := ShaderMaterial.new()
				fabric.shader = preload("res://shaders/studio_fabric.gdshader")
				fabric.set_shader_parameter("dye", source.albedo_color)
				fabric.set_shader_parameter("knit", model.name.begins_with("Neck") or model.name.begins_with("Undersuit"))
				fabric.set_shader_parameter("hair", model.name.begins_with("Lock") or model.name.begins_with("Undercut"))
				model.material_override = fabric
		if "--clay" in OS.get_cmdline_user_args():
			var clay := StandardMaterial3D.new()
			clay.albedo_color = Color("#898989")
			clay.roughness = 0.96
			model.material_override = clay
	if face == null:
		push_error("Missing portrait morphs")
		get_tree().quit(1)
		return
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#101a25")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#becbe0")
	env.ambient_light_energy = 0.54
	world.environment = env
	add_child(world)
	light(Vector3(1,2.4,1.3),Color("#ffe0c4"),1.68)
	light(Vector3(-1,1.7,1.0),Color("#abcff8"),0.80)
	light(Vector3(-0.7,2.1,-0.65),Color("#5ecaff"),2.0)
	light(Vector3(1.0,1.83,-0.8),Color("#ff9761"),1.5)
	add_child(camera)
	camera.fov = 24
	get_viewport().msaa_3d = Viewport.MSAA_4X
	camera.make_current()
	add_child(caption)
	caption.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	caption.offset_top = -76
	caption.offset_bottom = -32
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size", 25)
	caption.add_theme_color_override("font_shadow_color", Color.BLACK)
	caption.add_theme_constant_override("shadow_offset_y", 2)
	pose(0)
	print("STUDIO_READY ", face.name, " ", skeleton.get_bone_count())
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture="):
			set_process(false)
			pose(5.5)
			await RenderingServer.frame_post_draw
			var status := get_viewport().get_texture().get_image().save_png(arg.trim_prefix("--capture="))
			get_tree().quit(status)

func light(at: Vector3, color: Color, energy: float) -> void:
	var key := OmniLight3D.new()
	key.shadow_enabled = false
	key.shadow_bias = 0.018
	key.position = at
	key.light_color = color
	key.light_energy = energy
	key.omni_range = 5
	add_child(key)

func turn(label: String, angles: Vector3) -> void:
	var index := skeleton.find_bone(label)
	var rest := skeleton.get_bone_rest(index).basis
	var axis := skeleton.get_bone_global_rest(index).basis
	var rotation := axis.inverse() * Basis.from_euler(angles) * axis
	skeleton.set_bone_pose_rotation(index, (rest * rotation).get_rotation_quaternion())

func pose(t: float) -> void:
	var push := smoothstep(0.0, 7.0, t)
	var lift := smoothstep(0.8, 2.6, t)
	var breath := sin(t * 1.68)
	turn("Chest", Vector3(0.009 * breath, -0.07, 0))
	turn("Neck", Vector3(0.05 * (1-lift), 0.035, 0.012))
	turn("Head", Vector3(0.12 * (1-lift) + 0.008 * breath, lerpf(-0.11, 0.14, lift), -0.035))
	var glance := lerpf(-0.04, 0.055, smoothstep(0.6,0.8,t))
	for eye in ["EyeL", "EyeR"]:
		turn(eye, Vector3(0.02, glance, 0))
	var blink := 0.0
	for beat in [1.32, 4.93]:
		blink = maxf(blink, 1.0-smoothstep(0.02,0.12,absf(t-beat)))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"), blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"), 0.65 * lift)
	var speech := 0.0
	for beat in [2.4, 2.68, 3.03, 3.32, 3.69, 3.9, 4.25, 4.53]:
		speech = maxf(speech, 1.0-smoothstep(0.0,0.14,absf(t-beat)))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Speak"), speech)
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	camera.position = Vector3(0.28,1.515,1.48).lerp(Vector3(0.18,1.51,1.09),push)
	camera.look_at(Vector3(0,lerpf(1.416,1.485,push),0.065),Vector3.UP)

func _process(delta: float) -> void:
	elapsed += delta
	pose(elapsed)
	if Input.is_action_just_pressed("ui_cancel"):
		get_tree().quit()
