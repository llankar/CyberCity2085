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
	var ids: Array = index.keys() if args.size() == 2 and args[1] == "--all" else Array(args.slice(1))
	var loaded_files := {}
	for map_id: String in ids:
		var relative_path: Variant = index.get(map_id, "")
		if (not relative_path is String or not relative_path.begins_with("maps_3d/")
				or relative_path.get_file() != relative_path.trim_prefix("maps_3d/")
				or relative_path.get_extension() != "glb"):
			push_error("Invalid or missing model for " + map_id)
			quit(1)
			return
		if loaded_files.has(relative_path):
			print("PORTABLE_MAP_LOADED ", map_id, " ", relative_path)
			continue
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
		loaded_files[relative_path] = true
		print("PORTABLE_MAP_LOADED ", map_id, " ", relative_path)
	print("PORTABLE_MAP_FILES ", loaded_files.size(), " for ", ids.size(), " map IDs")
	quit()
