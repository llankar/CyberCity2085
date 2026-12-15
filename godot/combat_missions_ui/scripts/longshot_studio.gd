extends "res://scripts/studio_stage.gd"
var skeleton: Skeleton3D
var face: MeshInstance3D
var skin := ShaderMaterial.new()

func _ready() -> void:
	var actor := load_actor("longshot_studio.glb")
	if not actor:
		return
	skeleton = actor.find_children("*", "Skeleton3D", true, false).front()
	for model: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		if model.get_blend_shape_count() > 0:
			face = model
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
			elif not (model.name.begins_with("Stud") or model.name.begins_with("Buckle")):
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
	setup_stage()
	print("STUDIO_READY ", face.name, " ", skeleton.get_bone_count())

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
	turn("ArmL", Vector3(-.08,0,-.36))
	turn("ArmR", Vector3(-.10,0,.39))
	turn("Neck", Vector3(0.05 * (1-lift), 0.035, 0.012))
	turn("Head", Vector3(0.12 * (1-lift) + 0.008 * breath + 0.038 * sin(PI*smoothstep(3.3,4.7,t)), lerpf(-0.11, 0.14, lift), -0.035))
	var glance := lerpf(-0.04, 0.024, smoothstep(0.6,0.8,t))
	glance += 0.052 * (smoothstep(3.21,3.32,t) - smoothstep(4.91,5.08,t))
	for eye in ["EyeL", "EyeR"]:
		turn(eye, Vector3(0.047, glance, 0))
	var blink := 0.12 + 0.065 * smoothstep(3.9,5.3,t)
	for beat in [1.32, 4.93]:
		blink = maxf(blink, 1.0-smoothstep(0.015,0.085 if t < beat else 0.155,absf(t-beat)))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"), blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"), lift * (0.41 + 0.45 * smoothstep(3.8, 5.2, t)))
	var speech := 0.0
	var rounded := 0.0
	# Timing, jaw opening and lip rounding for the silent French line.
	for beat in [
		Vector3(2.42, .62, .08), Vector3(2.76, .86, .14), Vector3(3.08, .68, .68),
		Vector3(3.43, .56, .94), Vector3(3.74, .94, .05), Vector3(3.96, .72, .12),
		Vector3(4.23, .42, .98), Vector3(4.56, .86, .06)
	]:
		var strength := 1.0 - smoothstep(.025, .21, absf(t-beat.x))
		speech = maxf(speech, beat.y * strength)
		rounded = maxf(rounded, beat.z * strength)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Round"), rounded)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Speak"), speech)
	skin.set_shader_parameter("opening", speech)
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	camera.position = Vector3(0.32,1.515,1.32).lerp(Vector3(0.165,1.51,1.025),push)
	camera.look_at(Vector3(0,lerpf(1.449,1.494,push),0.065),Vector3.UP)
