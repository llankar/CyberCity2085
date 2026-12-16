extends SceneTree

func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var combat = load("res://scripts/combat_mission_ui.gd").new()
	var field = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(field)
	var shared_image := Image.create_empty(16, 16, false, Image.FORMAT_RGBA8)
	shared_image.fill(Color.WHITE)
	var shared_atlas := ImageTexture.create_from_image(shared_image)
	var surfaces: Array[Node] = []
	for index in range(2):
		var instance := MeshInstance3D.new()
		instance.mesh = PlaneMesh.new()
		var material := StandardMaterial3D.new()
		material.albedo_texture = shared_atlas
		instance.set_surface_override_material(0, material)
		surfaces.append(instance)
	field._prepare_albedo_sampling(surfaces)
	var first := (surfaces[0] as MeshInstance3D).get_active_material(0) as BaseMaterial3D
	var second := (surfaces[1] as MeshInstance3D).get_active_material(0) as BaseMaterial3D
	assert(first.albedo_texture.get_image().has_mipmaps())
	assert(first.albedo_texture == second.albedo_texture, "shared textures reuse one mip chain")
	assert(first.texture_filter == BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC)
	for instance in surfaces:
		instance.free()
	field.set_process(false)
	field.viewport_size = Vector2(1920, 1080)
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1600, 1120)
	field.add_child(viewport)
	field._environment_view = viewport
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 52.0
	viewport.add_child(camera)
	camera.position = Vector3(34, 50, 34)
	camera.look_at(Vector3.ZERO)
	camera.make_current()
	field._update_environment_uvs(camera)
	field._compute_rect()

	combat.visual_mode = true
	combat.size = Vector2(1920, 1080)
	combat._battlefield = field
	combat._camera = Camera2D.new()
	root.add_child(combat._camera)
	combat._camera.make_current()
	var passed := true
	combat.player_units.append({"position": Vector2i(8, 10), "hp": 1})
	combat._frame_squad()
	var tile_width: float = absf(field.cell_to_world(Vector2i.RIGHT).x - field.cell_to_world(Vector2i.ZERO).x) * combat._camera.zoom.x * 2.0
	if absf(tile_width - 69.0) > 1.0:
		push_error("Default native 3D zoom must match the 69 px reference tile width")
		passed = false
	combat._camera.zoom = Vector2.ONE * combat._ZOOM_MIN
	combat._refresh_native_camera_resolution()
	var starting_resolution := viewport.size
	for turn in range(4):
		var reference: float = combat._close_zoom()
		combat._camera.zoom = Vector2.ONE * reference
		var corners: PackedVector2Array = field._iso_corners_inner(Vector2i.ZERO, field.MOVE_MARKER_SCALE)
		var bounds := Rect2(corners[0], Vector2.ZERO)
		for corner in corners:
			bounds = bounds.expand(corner)
		var width: float = bounds.size.x * combat._camera.zoom.x
		if absf(width - 64.0) > 1.0:
			push_error("Unexpected move marker width at rotation %d: %f" % [turn, width])
			passed = false
		var cursor := Vector2(900, 500)
		var offset: Vector2 = cursor - combat.size * 0.5
		var anchor: Vector2 = combat._camera.position + offset / reference
		for step in range(40):
			combat._zoom_at(cursor, 1.12)
		# The internal board can be much larger than the actual display.
		var screen_center: Vector2 = field.get_viewport_rect().size * .5
		var focus: Vector2 = field.get_global_transform_with_canvas().affine_inverse() * screen_center
		var center_3d := camera.project_position(Vector2(viewport.size) * .5, 10.0)
		if camera.size >= 52.0 or field._environment_point_to_world(center_3d).distance_to(focus) > .05:
			push_error("Close orthographic window missed the screen center")
			passed = false
		if viewport.size.x > field.GRID_COLS * field.ENVIRONMENT_HIGH_MAX_PIXELS_PER_CELL:
			push_error("Close render exceeded the viewport budget")
			passed = false
		var ratio: float = combat._camera.zoom.x / reference
		if not is_equal_approx(ratio, pow(1.12, 40)) or anchor.distance_to(combat._camera.position + offset / combat._camera.zoom.x) > .01:
			push_error("Manual zoom stopped or lost cursor anchor")
			passed = false
		field.rotate_environment(1)
		combat._frame_squad(ratio)
		if not is_equal_approx(combat._camera.zoom.x, ratio * combat._close_zoom()):
			push_error("Rotation reset manual zoom")
			passed = false
		for step in range(40):
			combat._zoom_at(cursor, 1.0 / 1.12)
		if not is_equal_approx(combat._camera.zoom.x, combat._close_zoom()):
			push_error("Zoom did not return to the reference scale")
			passed = false
	if viewport.size.x <= starting_resolution.x:
		push_error("Close zoom must increase viewport resolution before the next process tick")
		passed = false
	var checkpoint = load("res://scripts/tactical_checkpoint.gd")
	field._update_environment_resolution()
	var high_resolution := viewport.size
	if viewport.msaa_3d != Viewport.MSAA_2X:
		push_error("High quality native combat must antialias 3D geometry")
		passed = false
	field.quality = 1
	field._update_environment_resolution()
	if viewport.msaa_3d != Viewport.MSAA_DISABLED or viewport.size.x > high_resolution.x:
		push_error("Medium quality must preserve the lighter render path")
		passed = false
	checkpoint.restore_orientation({"camera": {"quarter_turns": 3}}, combat)
	if field.environment_quarter_turns != 3 or field.world_to_cell(field.cell_to_world(Vector2i(8, 10))) != Vector2i(8, 10):
		push_error("Restored rotation displaced the tactical grid")
		passed = false
	checkpoint.restore_camera({"camera": {"position": [250.0, 300.0], "zoom": 8.0,
		"visual_mode": true, "native_map": true, "top_down": false}}, combat)
	if not is_equal_approx(combat._camera.zoom.x, 8.0):
		push_error("Restored checkpoint lost manual zoom")
		passed = false
	combat._camera.zoom = Vector2.ONE * 0.10018
	combat._zoom_at(Vector2(900, 500), 1.0 / 1.12)
	if not is_equal_approx(combat._camera.zoom.x, combat._ZOOM_MIN):
		push_error("Zoom out stopped above the minimum")
		passed = false
	var args := OS.get_cmdline_user_args()
	if not args.is_empty() and not verify_actor_sampling(field, args[0]):
		passed = false
	combat._camera.queue_free()
	combat.free()
	if passed:
		print("Manual native 3D zoom preserved across four rotations")
	quit(0 if passed else 1)

func verify_actor_sampling(field, actor_root: String) -> bool:
	field._actor_root = actor_root
	for key in ["agent_samurai", "agent_diverse_16_heavy_breacher",
			"robot_titan_combat", "enemy_giant_robot_13_salvage_warbot"]:
		var packed: PackedScene = field._load_actor_scene("individual/" + key)
		if packed == null:
			push_error("Missing native actor: " + key)
			return false
		var actor := packed.instantiate()
		var textured := 0
		var mipmapped := 0
		for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
			for index in mesh.mesh.get_surface_count():
				var material := mesh.get_active_material(index) as BaseMaterial3D
				if material == null or material.albedo_texture == null:
					continue
				textured += 1
				var image := material.albedo_texture.get_image()
				if material.texture_filter == BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC \
						and image != null and image.has_mipmaps():
					mipmapped += 1
		actor.free()
		if textured == 0 or mipmapped != textured:
			push_error("Missing anisotropic mipmaps on %s (%d/%d)" % [key, mipmapped, textured])
			return false
		print("NATIVE_ACTOR_SAMPLING ", key, " ", mipmapped, "/", textured)
	return true
