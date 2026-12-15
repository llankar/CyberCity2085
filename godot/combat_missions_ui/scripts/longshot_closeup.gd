extends Node3D
## Standalone cinematic sketch. The same GLB is shared with tactical combat.

const MODEL := "actors_3d/individual/agent_diverse_04_trench_sniper.glb"
const SHOT_DURATION := 7.0
const FACE_SHADER := preload("res://shaders/longshot_face.gdshader")
const FACE_PATH := "res://cinematics/longshot_face.png"

var _camera := Camera3D.new()
var _elapsed := 0.0
var _subtitle := Label.new()
var _player: AnimationPlayer
var _skeleton: Skeleton3D
var _head := -1

func _ready() -> void:
	var model_path := ""
	var capture_path := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--catalogue="):
			model_path = arg.trim_prefix("--catalogue=").path_join(MODEL)
		elif arg.begins_with("--capture="):
			capture_path = arg.trim_prefix("--capture=")
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if model_path.is_empty() or document.append_from_file(model_path, state) != OK:
		push_error("Longshot GLB unavailable. Supply --catalogue=<catalogue directory>.")
		get_tree().quit(1)
		return

	var actor := document.generate_scene(state) as Node3D
	add_child(actor)
	var face_image := Image.load_from_file(FACE_PATH)
	if face_image == null or face_image.is_empty():
		push_error("Longshot cinematic face texture unavailable.")
		get_tree().quit(1)
		return
	face_image.generate_mipmaps()
	var face_texture := ImageTexture.create_from_image(face_image)
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		mesh.mesh = _smooth_closeup_mesh(mesh.mesh)
		for surface in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(surface) as StandardMaterial3D
			if source == null:
				continue
			var material := ShaderMaterial.new()
			material.shader = FACE_SHADER
			material.set_shader_parameter("tactical_atlas", source.albedo_texture)
			material.set_shader_parameter("face_albedo", face_texture)
			mesh.set_surface_override_material(surface, material)

	_player = actor.find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	_skeleton = actor.find_children("*", "Skeleton3D", true, false).front() as Skeleton3D
	_head = _skeleton.find_bone("Head")
	_player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	_player.get_animation("Idle").loop_mode = Animation.LOOP_LINEAR
	_player.play("Idle", -1, 0.55)
	_player.advance(0.0)

	var world := WorldEnvironment.new()
	world.environment = Environment.new()
	world.environment.background_mode = Environment.BG_COLOR
	world.environment.background_color = Color("#0c151d")
	world.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.environment.ambient_light_color = Color("#92abc1")
	world.environment.ambient_light_energy = 0.42
	add_child(world)

	_add_light(Vector3(2.0, 2.45, -1.3), Color("#ffd2ad"), 2.5)
	_add_light(Vector3(1.6, 1.65, 1.7), Color("#80bbff"), 1.0)
	_add_light(Vector3(-0.85, 2.3, 0.65), Color("#35cfeb"), 4.0)
	_add_light(Vector3(-0.7, 1.35, -0.85), Color("#ff8c56"), 2.1)

	_camera.fov = 28.0
	_camera.near = 0.05
	add_child(_camera)
	_camera.make_current()
	var captions := CanvasLayer.new()
	add_child(captions)
	captions.add_child(_subtitle)
	_subtitle.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	_subtitle.offset_top = -89
	_subtitle.offset_bottom = -42
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.add_theme_font_size_override("font_size", 25)
	_subtitle.add_theme_color_override("font_shadow_color", Color.BLACK)
	_subtitle.add_theme_constant_override("shadow_offset_y", 2)
	_frame_shot(0.0)
	print("LONGSHOT_CLOSEUP_READY")
	if not capture_path.is_empty():
		_capture(capture_path)

func _process(delta: float) -> void:
	if not _camera.is_inside_tree():
		return
	if Input.is_action_just_pressed("ui_cancel"):
		get_tree().quit()
	_elapsed = minf(_elapsed + delta, SHOT_DURATION)
	_pose_actor(delta)
	_frame_shot(smoothstep(0.0, SHOT_DURATION, _elapsed))
	_update_subtitle()

func _update_subtitle() -> void:
	_subtitle.text = "Longshot  ·  J’ai encore son canal ouvert." if _elapsed > 1.0 and _elapsed < 5.5 else ""

func _pose_actor(delta: float) -> void:
	_player.advance(delta)
	if _head < 0:
		return
	var head_pose := _skeleton.get_bone_global_pose(_head)
	var lift := smoothstep(0.7, 3.2, _elapsed)
	var lift_axis := (_skeleton.global_basis.inverse() * Vector3.BACK).normalized()
	head_pose.basis = head_pose.basis.rotated(lift_axis, deg_to_rad(14.0) * lift)
	var roll_axis := (_skeleton.global_basis.inverse() * Vector3.RIGHT).normalized()
	head_pose.basis = head_pose.basis.rotated(roll_axis, deg_to_rad(-9.0) * lift)
	_skeleton.set_bone_global_pose(_head, head_pose)

func _smooth_closeup_mesh(source: ArrayMesh) -> ArrayMesh:
	var result := ArrayMesh.new()
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var projection := PackedVector2Array()
		var mask := PackedColorArray()
		projection.resize(vertices.size())
		mask.resize(vertices.size())
		var groups := {}
		for i in vertices.size():
			var vertex := vertices[i]
			var pixel := Vector2(300.0 - vertex.z * 1500.0, 300.0 - (vertex.y - 1.625) * 1500.0)
			var center := lerpf(290.0, 270.0, smoothstep(217.0, 296.0, pixel.y))
			var radius := lerpf(115.0, 80.0, smoothstep(335.0, 458.0, pixel.y))
			var face_weight := 1.0 - smoothstep(radius - 28.0, radius, absf(pixel.x - center))
			face_weight *= smoothstep(192.0, 220.0, pixel.y) * (1.0 - smoothstep(447.0, 470.0, pixel.y))
			face_weight *= smoothstep(0.02, 0.085, vertex.x)
			var face_pixel := Vector2(625.0 + (pixel.x - center) * 2.86, _face_texture_y(pixel.y))
			projection[i] = face_pixel / 1254.0
			var copper := 1.0 - smoothstep(173.0, 213.0, pixel.y)
			mask[i] = Color(face_weight, copper, 0.0, 1.0)
			var key := Vector3i((vertex * 100000.0).round())
			if not groups.has(key):
				groups[key] = PackedInt32Array()
			groups[key].append(i)
			# Preserve the aspect ratio of the reference in the center of the face.
			var aligned_y := 1.625 + (4.0 - (face_pixel.y - 549.0) / 2.86) / 1500.0
			var aligned_z := (30.0 - (face_pixel.x - 625.0) / 2.86) / 1500.0
			var profile := 0.105 + (vertex.x - 0.105) * 0.45
			vertices[i] = vertex.lerp(Vector3(profile, aligned_y, aligned_z), face_weight * 0.70)
		var smoothed := normals.duplicate()
		for indices: PackedInt32Array in groups.values():
			for i in indices:
				var average := Vector3.ZERO
				for other in indices:
					if normals[i].dot(normals[other]) > 0.55:
						average += normals[other]
				smoothed[i] = average.normalized()
		arrays[Mesh.ARRAY_VERTEX] = vertices
		arrays[Mesh.ARRAY_NORMAL] = smoothed
		arrays[Mesh.ARRAY_TEX_UV2] = projection
		arrays[Mesh.ARRAY_COLOR] = mask
		result.add_surface_from_arrays(source.surface_get_primitive_type(surface), arrays)
		result.surface_set_material(surface, source.surface_get_material(surface))
	return result

func _frame_shot(weight: float) -> void:
	_camera.position = Vector3(1.92, 1.68, 0.14).lerp(Vector3(1.52, 1.65, 0.49), weight)
	_camera.look_at(Vector3(0.0, 1.49, 0.035), Vector3.UP)

func _face_texture_y(y: float) -> float:
	if y < 296.0:
		return remap(y, 216.0, 296.0, 290.0, 549.0)
	if y < 365.0:
		return remap(y, 296.0, 365.0, 549.0, 744.0)
	if y < 401.0:
		return remap(y, 365.0, 401.0, 744.0, 905.0)
	return remap(y, 401.0, 469.0, 905.0, 1165.0)

func _add_light(at: Vector3, color: Color, energy: float) -> void:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = color
	light.light_energy = energy
	light.omni_range = 5.0
	add_child(light)

func _capture(path: String) -> void:
	set_process(false)
	_elapsed = 4.6
	_pose_actor(_elapsed)
	_frame_shot(smoothstep(0.0, SHOT_DURATION, _elapsed))
	_update_subtitle()
	await RenderingServer.frame_post_draw
	var status := get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit(0 if status == OK else 1)
