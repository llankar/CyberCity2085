extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 1, "Pass an absolute path to a catalogue map GLB.")
	var field = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(field)
	assert(field.load_environment_model(args[0]))
	var cells: Array[Vector2i] = [Vector2i(1, 2), Vector2i(4, 7)]
	field.show_move_range(cells)
	await create_timer(.10).timeout
	var instances: MultiMesh = field._native_move_markers.multimesh
	assert(instances.instance_count == cells.size())
	for index in range(cells.size()):
		var point := instances.get_instance_transform(index).origin
		assert(is_equal_approx(point.x, cells[index].x + .5 - field.GRID_COLS * .5))
		assert(is_equal_approx(point.z, cells[index].y + .5 - field.GRID_ROWS * .5))
	field.show_attack_range(cells)
	await create_timer(.10).timeout
	assert(instances.instance_count == 0)
	assert(field.attack_range_cells == cells)
	field.show_move_range(cells)
	await create_timer(.10).timeout
	assert(instances.instance_count == cells.size())
	field.clear_highlights()
	await create_timer(.10).timeout
	assert(instances.instance_count == 0)
	print("NATIVE_MOVE_MARKERS_PASS")
	quit()
