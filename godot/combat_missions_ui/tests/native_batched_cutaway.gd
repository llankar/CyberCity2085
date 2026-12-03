extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Expected original and batched environment GLBs")
		quit(1)
		return
	var script := load("res://scripts/visual_battlefield.gd")
	var original = script.new()
	var batched = script.new()
	root.add_child(original)
	root.add_child(batched)
	if not original.load_environment_model(args[0]) or not batched.load_environment_model(args[1]):
		push_error("Both environments must load as native geometry")
		quit(1)
		return
	var by_name := {}
	for entry: Dictionary in batched._occluders:
		by_name[entry.group.name] = entry.bounds.duplicate()
	if by_name.size() != original._occluders.size():
		push_error("Occlusion group count changed")
		quit(1)
		return
	var total := 0
	for entry: Dictionary in original._occluders:
		var remaining: Array = by_name.get(entry.group.name, [])
		if remaining.size() != entry.bounds.size():
			push_error("Occlusion box count changed for %s" % entry.group.name)
			quit(1)
			return
		for expected: AABB in entry.bounds:
			var match_index := remaining.find_custom(func(candidate: AABB):
				var same_position := expected.position.distance_to(candidate.position) < 0.001
				return same_position and expected.size.distance_to(candidate.size) < 0.001)
			if match_index < 0:
				push_error("Occlusion box moved for %s: %s" % [entry.group.name, expected])
				quit(1)
				return
			remaining.remove_at(match_index)
			total += 1
	print("NATIVE_BATCHED_CUTAWAY_PASS groups=", by_name.size(), " bounds=", total)
	original.queue_free()
	batched.queue_free()
	await process_frame
	quit()
