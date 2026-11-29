extends SceneTree


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("Expected catalogue root and at least one map identifier")
		quit(1)
		return
	var folder: String = args[0]
	var index = JSON.parse_string(FileAccess.get_file_as_string(folder.path_join("maps_3d.json")))
	if not index is Dictionary:
		push_error("Invalid portable catalogue index")
		quit(1)
		return
	for map_id in args.slice(1):
		var relative_path: String = index.get(map_id, "")
		if not relative_path.begins_with("maps_3d/") or relative_path.get_file() != relative_path.trim_prefix("maps_3d/"):
			push_error("Invalid or missing model for " + map_id)
			quit(1)
			return
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(folder.path_join(relative_path), state) != OK:
			push_error("Could not import " + map_id)
			quit(1)
			return
		var environment := document.generate_scene(state)
		if environment == null or environment.find_children("*", "MeshInstance3D", true, false).is_empty():
			if environment != null:
				environment.free()
			push_error("Missing scene geometry for " + map_id)
			quit(1)
			return
		environment.free()
		print("PORTABLE_MAP_LOADED ", map_id, " ", relative_path)
	quit()
