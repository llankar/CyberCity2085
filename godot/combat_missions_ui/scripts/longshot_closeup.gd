extends Node3D
## Standalone cinematic sketch. The same GLB is shared with tactical combat.

const MODEL := "actors_3d/individual/agent_diverse_04_trench_sniper.glb"
const TRIPO_MODEL := "actors_3d/individual/arcade_tripo_agent_male_49.glb"
const SHOT_DURATION := 7.0
const Portrait = preload("res://scripts/longshot_head.gd")
var _portrait: Portrait
const FACE_PATH := "res://cinematics/longshot_face.png"

var _camera := Camera3D.new()
var _elapsed := 0.0
var _subtitle := Label.new()
var _player: AnimationPlayer
var _skeleton: Skeleton3D
var _head := -1
var _tripo := false
var _coat_materials: Array[ShaderMaterial] = []

func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var catalogue := ""
	var capture_path := ""
	for arg in args:
		if arg.begins_with("--catalogue="):
			catalogue = arg.trim_prefix("--catalogue=")
		elif arg.begins_with("--capture="):
			capture_path = arg.trim_prefix("--capture=")
	var tripo_path := catalogue.path_join(TRIPO_MODEL)
	_tripo = "--tripo" in args or ("--clay" not in args and FileAccess.file_exists(tripo_path))
	var model_path := "" if catalogue.is_empty() else catalogue.path_join(TRIPO_MODEL if _tripo else MODEL)
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if model_path.is_empty() or document.append_from_file(model_path, state) != OK:
		push_error("Longshot GLB unavailable. Supply --catalogue=<catalogue directory>.")
		get_tree().quit(1)
		return

	var actor := document.generate_scene(state) as Node3D
	add_child(actor)
	if not _tripo:
		var face_image := Image.load_from_file(FACE_PATH)
		if face_image == null or face_image.is_empty():
			push_error("Longshot cinematic face texture unavailable.")
			get_tree().quit(1)
			return
		face_image.generate_mipmaps()
		var face_texture := ImageTexture.create_from_image(face_image)
		_portrait = Portrait.new()
		add_child(_portrait)
		_portrait.build(face_texture)
		_portrait.material_override.set_shader_parameter("clay", "--clay" in OS.get_cmdline_user_args())
	_player = actor.find_children("*", "AnimationPlayer", true, false).front() as AnimationPlayer
	_skeleton = actor.find_children("*", "Skeleton3D", true, false).front() as Skeleton3D
	_head = _skeleton.find_bone("Head")
	if _tripo:
		for index in _skeleton.get_bone_count():
			if str(_skeleton.get_bone_name(index)).ends_with("Head"):
				_head = index
				break
		if _head < 0:
			push_error("Longshot Tripo head bone unavailable.")
			get_tree().quit(1)
			return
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
	_pose_actor(0.0)
	_frame_shot(0.0)
	_skeleton.force_update_all_bone_transforms()
	if not _tripo:
		_dress_actor(actor)
	print("LONGSHOT_CLOSEUP_READY ", "TRIPO" if _tripo else "STUDIO")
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
	if _tripo:
		return
	var rest := _skeleton.get_bone_global_rest(_head)
	var motion := _skeleton.global_transform * head_pose * rest.affine_inverse() * _skeleton.global_transform.affine_inverse()
	_portrait.transform = motion * Transform3D(Basis.from_euler(Vector3(-0.09, -0.20, -0.14)), _portrait.REST_ORIGIN)
	var spine := _skeleton.find_bone("spine_03")
	var chest := _skeleton.get_bone_global_pose(spine) * _skeleton.get_bone_global_rest(spine).affine_inverse()
	var torso := _skeleton.global_transform * chest * _skeleton.global_transform.affine_inverse()
	_portrait.anchor_neck(torso * Vector3(-0.006, 1.414, 0.0), torso.basis * Basis(Vector3.UP, -0.22))
	var torso_inverse := torso.affine_inverse()
	_portrait.material_override.set_shader_parameter("torso_inverse", torso_inverse)
	for material in _coat_materials:
		material.set_shader_parameter("torso_inverse", torso_inverse)

func _dress_actor(actor: Node3D) -> void:
	var image := Image.load_from_file("res://cinematics/longshot_coat.png")
	if image == null or image.is_empty():
		push_error("Missing Longshot costume texture")
		get_tree().quit(1)
		return
	image.generate_mipmaps()
	var costume := ImageTexture.create_from_image(image)
	for model: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		model.mesh = _smooth_closeup_mesh(model.mesh, _reference_transforms(model.skin))
		for surface in model.mesh.get_surface_count():
			var source := model.mesh.surface_get_material(surface) as StandardMaterial3D
			var material := ShaderMaterial.new()
			material.shader = preload("res://shaders/longshot_coat.gdshader")
			material.set_shader_parameter("clay", "--clay" in OS.get_cmdline_user_args())
			material.set_shader_parameter("atlas", source.albedo_texture)
			material.set_shader_parameter("costume", costume)
			_coat_materials.append(material)
			material.set_shader_parameter("torso_inverse", _portrait.material_override.get_shader_parameter("torso_inverse"))
			model.set_surface_override_material(surface, material)

# Capture the opening pose once, before the idle animation moves the garment.
func _reference_transforms(skin: Skin) -> Array[Transform3D]:
	var transforms: Array[Transform3D] = []
	for bind in skin.get_bind_count():
		var bone := skin.get_bind_bone(bind)
		if bone < 0:
			bone = _skeleton.find_bone(skin.get_bind_name(bind))
		var pose := _skeleton.get_bone_global_pose(bone)
		transforms.append(_skeleton.global_transform * pose * skin.get_bind_pose(bind))
	return transforms

func _smooth_closeup_mesh(source: ArrayMesh, transforms: Array[Transform3D]) -> ArrayMesh:
	var result := ArrayMesh.new()
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
		var mask := PackedColorArray()
		var groups := {}
		var bones: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
		var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
		var costume_uv := PackedVector2Array()
		var viewport_size := get_viewport().get_visible_rect().size
		var influences := bones.size() / vertices.size()
		for i in vertices.size():
			var vertex := vertices[i]
			var point := Vector3.ZERO
			for slot in influences:
				var index := i * influences + slot
				point += (transforms[bones[index]] * vertex) * weights[index]
			costume_uv.append(_camera.unproject_position(point) / viewport_size)
			var cut := 1.47 + 0.19 * smoothstep(0.074, 0.098, absf(vertex.z))
			var hide := smoothstep(cut - 0.01, cut + 0.01, vertex.y) * smoothstep(-0.09, -0.035, vertex.x)
			var shadow := (1.0 - smoothstep(0.077, 0.127, absf(vertex.z))) * smoothstep(1.34, 1.47, vertex.y)
			mask.append(Color(hide, shadow, 0))
			var key := Vector3i((vertex * 100000.0).round())
			if not groups.has(key):
				groups[key] = PackedInt32Array()
			groups[key].append(i)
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
		arrays[Mesh.ARRAY_COLOR] = mask
		arrays[Mesh.ARRAY_TEX_UV2] = costume_uv
		result.add_surface_from_arrays(source.surface_get_primitive_type(surface), arrays)
		result.surface_set_material(surface, source.surface_get_material(surface))
	return result

func _frame_shot(weight: float) -> void:
	_camera.position = Vector3(2.12, 1.52, 0.20).lerp(Vector3(1.12, 1.65, 0.36), weight)
	_camera.look_at(Vector3(0.0, lerpf(1.34, 1.55, weight), 0.035), Vector3.UP)

func _add_light(at: Vector3, color: Color, energy: float) -> void:
	var light := OmniLight3D.new()
	light.position = at
	light.light_color = color
	light.light_energy = energy
	light.omni_range = 5.0
	add_child(light)

func _capture(path: String) -> void:
	set_process(false)
	_elapsed = 0.0
	var angle := 0.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--time="):
			_elapsed = clampf(arg.trim_prefix("--time=").to_float(), 0.0, SHOT_DURATION)
		if arg.begins_with("--angle="):
			angle = deg_to_rad(arg.trim_prefix("--angle=").to_float())
	_pose_actor(_elapsed)
	_frame_shot(smoothstep(0.0, SHOT_DURATION, _elapsed))
	if angle != 0.0:
		var pivot := Vector3(0.0, 1.5, 0.0)
		_camera.position = pivot + (_camera.position - pivot).rotated(Vector3.UP, angle)
		_camera.look_at(pivot)
	_update_subtitle()
	await RenderingServer.frame_post_draw
	var status := get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit(0 if status == OK else 1)
