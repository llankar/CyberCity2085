extends SceneTree

const VIEWER = preload("res://viewer.tscn")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or args.size() > 2:
		quit(2)
		return
	var viewer := VIEWER.instantiate()
	root.add_child(viewer)
	if not viewer.load_model(args[0]):
		quit(1)
		return
	var model: Node3D = viewer.model
	var animations: int = viewer.tracks.size()
	var original_position := model.position
	for index in [1, 2, 3, 0]:
		if not viewer.select_stage(index) or viewer.model != model or viewer.tracks.size() != animations:
			push_error("Stage switch failed at %d" % index)
			quit(1)
			return
		var stage: Node3D = viewer.stage_map
		if index > 0 and (stage == null or stage.find_children("*", "MeshInstance3D", true, false).is_empty()):
			quit(1)
			return
		var starting_distance: float = viewer.distance
		var starting_yaw: float = viewer.yaw
		var zoom := InputEventMouseButton.new()
		zoom.pressed = true
		zoom.button_index = MOUSE_BUTTON_WHEEL_UP
		viewer._unhandled_input(zoom)
		var orbit := InputEventMouseMotion.new()
		orbit.button_mask = MOUSE_BUTTON_MASK_LEFT
		orbit.relative = Vector2(30, 0)
		viewer._unhandled_input(orbit)
		if viewer.distance >= starting_distance or is_equal_approx(viewer.yaw, starting_yaw):
			quit(1)
			return
		viewer.reset_camera()
		if args.size() == 2:
			await process_frame
			await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_png(args[1].path_join("preview-%d.png" % index)) != OK:
				quit(1)
				return
		print("PREVIEW_OK stage=%d clips=%d" % [index, animations])
	quit(0 if model.position.is_equal_approx(original_position) else 1)
