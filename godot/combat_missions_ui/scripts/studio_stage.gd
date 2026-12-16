extends Node3D
## Shared lighting, framing and capture for the standalone character studies.
var camera := Camera3D.new()
var elapsed := 0.0
var caption := Label.new()

func load_actor(filename: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var path := ProjectSettings.globalize_path("res://cinematics/" + filename)
	if doc.append_from_file(path, state) != OK:
		get_tree().quit(1)
		return null
	var actor := doc.generate_scene(state)
	add_child(actor)
	return actor

func setup_stage(tint := Color.WHITE, backdrop_offset := 0., reflections: Sky = null,
		backdrop_height := 1.7) -> void:
	var world := WorldEnvironment.new()
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#101a25")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#becbe0")
	env.ambient_light_energy = .23 if reflections else .42
	if reflections:
		env.sky = reflections
		env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	world.environment = env
	add_child(world)
	if "--clay" not in OS.get_cmdline_user_args():
		var city := MeshInstance3D.new()
		var plane := QuadMesh.new()
		plane.size = Vector2(2.6, backdrop_height)
		city.mesh = plane
		var lights := ShaderMaterial.new()
		lights.shader = preload("res://shaders/studio_city.gdshader")
		lights.set_shader_parameter("tint", tint)
		city.material_override = lights
		var centre := .22 if tint.g > tint.b and tint.g > tint.r else -.2
		city.position = Vector3(centre + backdrop_offset, 1.46, -1.05)
		add_child(city)
	# Balance the warm key against the reflected strip on polished panels.
	light(Vector3(0.72,2.08,1.15),Color("#ffe0c4"),1.03 if reflections else 1.53)
	light(Vector3(-1,1.7,1.0),Color("#abcff8"),0.52)
	light(Vector3(-0.48,1.76,-0.22),Color("#8585ff"),2.1)
	light(Vector3(0.55,1.64,-0.29),Color("#fa658b") if tint == Color.WHITE else tint,2.3)
	add_child(camera)
	camera.fov = 24
	get_viewport().msaa_3d = Viewport.MSAA_4X
	camera.make_current()
	add_child(caption)
	caption.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	var scale_factor := get_viewport().get_visible_rect().size.y / 720.0
	caption.offset_top = -76 * scale_factor
	caption.offset_bottom = -32 * scale_factor
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size", roundi(23 * scale_factor))
	caption.add_theme_color_override("font_shadow_color", Color.BLACK)
	caption.add_theme_color_override("font_outline_color", Color(0,0,0,.7))
	caption.add_theme_constant_override("outline_size", 4)
	caption.add_theme_constant_override("shadow_offset_y", 2)
	pose(0)
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--capture="):
			set_process(false)
			# Windows may clamp the initial window to the work area.
			if "--capture-1080p" in OS.get_cmdline_user_args():
				get_window().size = Vector2i(1920,1080)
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

func pose(_t: float) -> void:
	pass

func _process(delta: float) -> void:
	elapsed += delta
	pose(elapsed)
	if Input.is_action_just_pressed("ui_cancel"):
		get_tree().quit()
