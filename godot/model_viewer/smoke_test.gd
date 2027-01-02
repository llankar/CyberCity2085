extends SceneTree

const VIEWER = preload("res://viewer.tscn")

func _initialize() -> void:
	run.call_deferred()

func check(condition: bool, message: String) -> bool:
	if not condition:
		push_error(message)
	return condition

func run() -> void:
	var paths := OS.get_cmdline_user_args()
	if paths.size() != 2:
		push_error("Pass the unanimated GLB and an animated GLB.")
		quit(2)
		return
	var viewer := VIEWER.instantiate()
	root.add_child(viewer)
	if not check(viewer.load_model(paths[0]), "Static GLB failed to load"):
		quit(1)
		return
	var passed := check(viewer.tracks.is_empty() and viewer.play.disabled, "Static GLB exposed playback")
	var original_yaw: float = viewer.yaw
	viewer.spin.button_pressed = true
	viewer._process(0.5)
	passed = check(viewer.yaw > original_yaw, "Orbit did not advance") and passed
	if not check(viewer.load_model(paths[1]) and not viewer.tracks.is_empty(), "Animated GLB has no clips"):
		quit(1)
		return
	var player: AnimationPlayer = viewer.tracks[0].player
	viewer.toggle_playback()
	player.advance(0.1)
	passed = check(player.current_animation_position > 0.0, "Playback did not advance") and passed
	viewer.toggle_playback()
	passed = check(not player.is_playing(), "Pause did not stop playback") and passed
	viewer.seek_clip(viewer.timeline.max_value * 0.5)
	passed = check(is_equal_approx(player.current_animation_position, viewer.timeline.max_value * 0.5), "Seeking failed") and passed
	var loaded: Node3D = viewer.model
	passed = check(not viewer.load_model("invalid.glb") and viewer.model == loaded, "Failed load discarded the current model") and passed
	var catalogue_root := OS.get_user_data_dir().path_join("delete-test-%d" % OS.get_process_id())
	var actors_dir := catalogue_root.path_join("actors_3d")
	var deletion_fixture := actors_dir.path_join("fixture.glb")
	if not check(DirAccess.make_dir_recursive_absolute(actors_dir) == OK, "Could not create fixture catalogue"):
		quit(1)
		return
	OS.set_environment("CYBERCITY_DEV_3D_CATALOGUE", catalogue_root)
	if not check(DirAccess.copy_absolute(paths[0], deletion_fixture) == OK, "Could not create deletion fixture"):
		quit(1)
		return
	viewer.refresh_catalogue()
	passed = check(viewer.catalogue_list.item_count == 1, "Fixture missing from catalogue") and passed
	viewer.show_catalogue_model()
	if viewer.model_path == deletion_fixture:
		viewer.delete_button.pressed.emit()
		passed = check(viewer.delete_dialog.dialog_text.contains(deletion_fixture), "Confirmation omitted the file path") and passed
		viewer.delete_dialog.canceled.emit()
		passed = check(FileAccess.file_exists(deletion_fixture) and viewer.pending_delete_path.is_empty(), "Cancel did not preserve the file") and passed
		viewer.delete_button.pressed.emit()
		viewer.delete_dialog.confirmed.emit()
		passed = check(not FileAccess.file_exists(deletion_fixture), "Confirmed deletion left the file on disk") and passed
		passed = check(viewer.model == null and viewer.delete_button.disabled and viewer.tracks.is_empty(), "Confirmed deletion did not clear the viewer") and passed
		passed = check(viewer.catalogue_list.item_count == 0, "Deleted fixture remained in catalogue") and passed
	else:
		passed = check(false, "Deletion fixture failed to load")
	if FileAccess.file_exists(deletion_fixture):
		DirAccess.remove_absolute(deletion_fixture)
	DirAccess.remove_absolute(actors_dir)
	DirAccess.remove_absolute(catalogue_root)
	if passed:
		print("MODEL_VIEWER_SMOKE_OK")
	quit(0 if passed else 1)
