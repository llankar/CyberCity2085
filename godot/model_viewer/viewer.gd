extends Node3D

const GlbLoader = preload("res://glb_loader.gd")

const PreviewMaps = preload("res://preview_maps.gd")

var stage_menu := OptionButton.new()
var stage_map: Node3D
var model_origin := Vector3.ZERO
var model_bounds := AABB()
var focus := Vector3.ZERO
var map_hint := Label.new()

var camera := Camera3D.new()
var file_dialog := FileDialog.new()
var catalogue_dialog := ConfirmationDialog.new()
var catalogue_filter := LineEdit.new()
var catalogue_list := ItemList.new()
var catalogue_paths := PackedStringArray()
var clips := OptionButton.new()
var play := Button.new()
var speed := OptionButton.new()
var timeline := HSlider.new()
var status := Label.new()
var spin := CheckButton.new()
var delete_button := Button.new()
var delete_dialog := ConfirmationDialog.new()
var model_path := ""
var pending_delete_path := ""
var model: Node3D
var players: Array[AnimationPlayer] = []
var tracks: Array[Dictionary] = []
var target := Vector3.ZERO
var distance := 3.0
var frame_distance := 3.0
var yaw := 0.15
var pitch := 0.12
var scrubbing := false
var speeds := [0.25, 0.5, 1.0, 1.5, 2.0]

func _ready() -> void:
	setup_stage()
	setup_controls()
	setup_catalogue()
	setup_delete()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--model="):
			load_model(arg.trim_prefix("--model="))
			break

func setup_stage() -> void:
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#192734")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#e0edff")
	environment.ambient_light_energy = 0.62
	world.environment = environment
	add_child(world)
	add_light(Vector3(-35, -30, 0), Color("#ffe4ca"), 1.15)
	add_light(Vector3(-25, 155, 0), Color("#9ccbff"), 0.85)
	camera.fov = 34.0
	add_child(camera)
	camera.make_current()
	update_camera()

func add_light(angles: Vector3, color: Color, energy: float) -> void:
	var light := DirectionalLight3D.new()
	light.rotation_degrees = angles
	light.light_color = color
	light.light_energy = energy
	add_child(light)

func setup_controls() -> void:
	var overlay := CanvasLayer.new()
	add_child(overlay)
	var panel := PanelContainer.new()
	overlay.add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	panel.offset_left = 16
	panel.offset_right = -16
	panel.offset_top = -162
	panel.offset_bottom = -16
	var margin := MarginContainer.new()
	for edge in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + edge, 10)
	panel.add_child(margin)
	var controls := VBoxContainer.new()
	margin.add_child(controls)
	var stage_row := HBoxContainer.new()
	controls.add_child(stage_row)
	for preview in PreviewMaps.PREVIEWS:
		stage_menu.add_item(preview[0])
	stage_menu.item_selected.connect(select_stage)
	stage_row.add_child(stage_menu)
	map_hint.text = "Glisser pour tourner · molette pour zoomer · clic droit pour déplacer la vue"
	stage_row.add_child(map_hint)
	var row := HBoxContainer.new()
	controls.add_child(row)
	var open := Button.new()
	open.text = "Ouvrir un GLB"
	open.pressed.connect(func() -> void: file_dialog.popup_centered_ratio(0.7))
	row.add_child(open)
	var catalogue := Button.new()
	catalogue.text = "Catalogue 3D"
	catalogue.pressed.connect(open_catalogue)
	row.add_child(catalogue)
	delete_button.text = "Supprimer le GLB"
	delete_button.disabled = true
	delete_button.pressed.connect(confirm_model_deletion)
	row.add_child(delete_button)
	clips.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	clips.item_selected.connect(select_clip)
	row.add_child(clips)
	play.text = "Lecture"
	play.pressed.connect(toggle_playback)
	row.add_child(play)
	for value in speeds:
		speed.add_item("×%.2f" % value)
	speed.select(2)
	speed.item_selected.connect(change_speed)
	row.add_child(speed)
	spin.text = "Rotation auto"
	row.add_child(spin)
	var reset := Button.new()
	reset.text = "Recentrer"
	reset.pressed.connect(reset_camera)
	row.add_child(reset)
	timeline.step = 0.001
	timeline.drag_started.connect(func() -> void: scrubbing = true)
	timeline.drag_ended.connect(func(_changed: bool) -> void: scrubbing = false)
	timeline.value_changed.connect(seek_clip)
	controls.add_child(timeline)
	status.text = "Ouvre un GLB. Glisser pour tourner · molette pour zoomer."
	status.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	controls.add_child(status)
	add_child(file_dialog)
	file_dialog.title = "Ouvrir un modèle 3D"
	file_dialog.access = FileDialog.ACCESS_FILESYSTEM
	file_dialog.file_mode = FileDialog.FILE_MODE_OPEN_FILE
	file_dialog.filters = PackedStringArray(["*.glb ; Modèles glTF binaires"])
	file_dialog.file_selected.connect(load_model)
	clear_clips()

func setup_catalogue() -> void:
	add_child(catalogue_dialog)
	catalogue_dialog.title = "Catalogue 3D"
	catalogue_dialog.ok_button_text = "Afficher"
	catalogue_dialog.cancel_button_text = "Fermer"
	catalogue_dialog.confirmed.connect(show_catalogue_model)
	var content := VBoxContainer.new()
	catalogue_dialog.add_child(content)
	catalogue_filter.placeholder_text = "Rechercher un modèle"
	catalogue_filter.text_changed.connect(filter_catalogue)
	content.add_child(catalogue_filter)
	catalogue_list.custom_minimum_size = Vector2(560, 380)
	catalogue_list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	catalogue_list.item_activated.connect(func(_index: int) -> void:
		show_catalogue_model()
		catalogue_dialog.hide())
	content.add_child(catalogue_list)

func open_catalogue() -> void:
	refresh_catalogue()
	catalogue_dialog.popup_centered()
	catalogue_filter.grab_focus()

func refresh_catalogue() -> void:
	var root := PreviewMaps.catalogue_root()
	catalogue_paths.clear()
	for directory in ["actors_3d", "maps_3d"]:
		collect_catalogue_paths(root, directory)
	catalogue_paths.sort()
	filter_catalogue(catalogue_filter.text)

func collect_catalogue_paths(root: String, relative: String) -> void:
	var directory := root.path_join(relative)
	var entry := DirAccess.open(directory)
	if entry == null:
		return
	for file in entry.get_files():
		if file.get_extension().to_lower() == "glb":
			catalogue_paths.append(relative.path_join(file))
	for folder in entry.get_directories():
		if not folder.begins_with(".") and not entry.is_link(folder):
			collect_catalogue_paths(root, relative.path_join(folder))

func filter_catalogue(query: String) -> void:
	catalogue_list.clear()
	var term := query.strip_edges().replace("_", " ")
	var matching := PackedStringArray()
	var counterparts := {}
	for path in catalogue_paths:
		var file := path.get_file()
		if file.begins_with("arcade_tripo_"):
			counterparts[path.get_base_dir().path_join(file.trim_prefix("arcade_tripo_"))] = true
		if term.is_empty() or path.replace("_", " ").containsn(term):
			matching.append(path)
	for path in matching:
		if not counterparts.has(path):
			add_catalogue_entry(path, false)
	for path in matching:
		if counterparts.has(path):
			add_catalogue_entry(path, true)
	if catalogue_list.item_count > 0:
		catalogue_list.select(0)
	catalogue_dialog.get_ok_button().disabled = catalogue_list.item_count == 0
	catalogue_dialog.title = "Catalogue 3D · %d modèles" % catalogue_list.item_count

func add_catalogue_entry(path: String, has_arcade_variant: bool) -> void:
	var file := path.get_file()
	var label := file.get_basename().replace("_", " ")
	var category := path.get_base_dir().get_file()
	if file.begins_with("arcade_tripo_"):
		label = file.trim_prefix("arcade_tripo_").get_basename().replace("_", " ") + "  ·  Arcade Tripo"
	elif has_arcade_variant:
		label += "  ·  Variante historique"
	elif category == "equipment":
		label += "  ·  Équipement"
	elif category == "maps_3d":
		label += "  ·  Décor"
	var row := catalogue_list.add_item(label)
	catalogue_list.set_item_metadata(row, path)
	catalogue_list.set_item_tooltip(row, path)

func show_catalogue_model() -> void:
	var selection := catalogue_list.get_selected_items()
	if not selection.is_empty():
		var relative := str(catalogue_list.get_item_metadata(selection[0]))
		load_model(PreviewMaps.catalogue_root().path_join(relative))

func setup_delete() -> void:
	add_child(delete_dialog)
	delete_dialog.title = "Supprimer le modèle"
	delete_dialog.ok_button_text = "Supprimer définitivement"
	delete_dialog.cancel_button_text = "Annuler"
	delete_dialog.confirmed.connect(delete_current_model)
	delete_dialog.canceled.connect(func() -> void: pending_delete_path = "")

func confirm_model_deletion() -> void:
	if model_path.is_empty():
		return
	pending_delete_path = model_path
	delete_dialog.dialog_text = "Supprimer définitivement ce fichier ?\n%s" % pending_delete_path
	delete_dialog.popup_centered()

func delete_current_model() -> void:
	var path := pending_delete_path
	pending_delete_path = ""
	if path.is_empty() or path != model_path:
		return
	if path.get_extension().to_lower() != "glb" or DirAccess.dir_exists_absolute(path):
		status.text = "La suppression est réservée aux fichiers GLB."
		return
	var result := DirAccess.remove_absolute(path)
	if result != OK:
		status.text = "Suppression impossible : %s (%s)." % [path.get_file(), error_string(result)]
		return
	remove_child(model)
	model.queue_free()
	model = null
	model_path = ""
	model_bounds = AABB()
	players.clear()
	tracks.clear()
	clear_clips()
	delete_button.disabled = true
	refresh_catalogue()
	status.text = "%s supprimé." % path.get_file()

func load_model(path: String) -> bool:
	var candidate := GlbLoader.load_model(path)
	if candidate == null:
		status.text = "Impossible d’ouvrir %s." % path.get_file()
		return false
	var bounds := mesh_bounds(candidate)
	if not bounds.has_surface():
		candidate.free()
		status.text = "Aucun maillage visible dans %s." % path.get_file()
		return false
	if model != null:
		remove_child(model)
		model.queue_free()
	model = candidate
	model_path = ProjectSettings.globalize_path(path)
	delete_button.disabled = model_path.get_extension().to_lower() != "glb"
	add_child(model)
	model_origin = model.position
	model_bounds = bounds
	frame_model()
	collect_clips()
	var description := "aucune animation intégrée" if tracks.is_empty() else "%d animation(s)" % tracks.size()
	status.text = "%s · %s" % [path.get_file(), description]
	return true

func select_stage(index: int) -> bool:
	var candidate: Node3D
	if index > 0:
		candidate = GlbLoader.load_model(PreviewMaps.map_path(index))
		if candidate == null:
			map_hint.text = "Carte indisponible. Vérifiez le catalogue 3D de CyberCity."
			stage_menu.select(0 if stage_map == null else int(stage_map.get_meta("preview_index")))
			return false
		candidate.set_meta("preview_index", index)
	if stage_map != null:
		remove_child(stage_map)
		stage_map.queue_free()
	stage_map = candidate
	stage_menu.select(index)
	if stage_map != null:
		add_child(stage_map)
	map_hint.text = "Glisser pour tourner · molette pour zoomer · clic droit pour déplacer la vue"
	frame_model()
	return true

func frame_model() -> void:
	var anchor: Vector3 = PreviewMaps.PREVIEWS[stage_menu.selected][2]
	var offset := Vector3.ZERO
	if model != null and stage_map != null:
		var center := model_bounds.get_center()
		offset = anchor - Vector3(center.x, model_bounds.position.y, center.z)
	if model != null:
		model.position = model_origin + offset
	focus = model_bounds.get_center() + offset if model != null else anchor + Vector3.UP
	var radius := maxf(model_bounds.size.length() * 0.5, 0.01) if model != null else 1.0
	frame_distance = radius / sin(deg_to_rad(camera.fov * 0.5))
	frame_distance *= 1.25 if stage_map == null else 1.48
	camera.near = maxf(radius / 1000.0, 0.001)
	camera.far = maxf(radius * 40.0, 160.0) if stage_map != null else maxf(radius * 40.0, 20.0)
	reset_camera()

func mesh_bounds(node: Node, parent_transform := Transform3D.IDENTITY) -> AABB:
	var transform_to_world := parent_transform
	if node is Node3D:
		transform_to_world *= node.transform
	var bounds := AABB()
	if node is MeshInstance3D and node.mesh != null:
		bounds = transform_to_world * node.get_aabb()
	for child in node.get_children():
		var child_bounds := mesh_bounds(child, transform_to_world)
		if child_bounds.has_surface():
			bounds = bounds.merge(child_bounds) if bounds.has_surface() else child_bounds
	return bounds

func clear_clips() -> void:
	clips.clear()
	clips.add_item("Aucune animation")
	clips.disabled = true
	play.text = "Lecture"
	play.disabled = true
	speed.disabled = true
	timeline.editable = false
	timeline.set_value_no_signal(0.0)

func collect_clips() -> void:
	players.clear()
	tracks.clear()
	clear_clips()
	for node in model.find_children("*", "AnimationPlayer", true, false):
		var player := node as AnimationPlayer
		player.stop()
		players.append(player)
		for clip in player.get_animation_list():
			if clip != &"RESET":
				tracks.append({"player": player, "clip": clip})
	if tracks.is_empty():
		return
	clips.clear()
	for track in tracks:
		clips.add_item(str(track.clip))
	clips.disabled = false
	play.disabled = false
	speed.disabled = false
	timeline.editable = true
	var initial := 0
	for index in tracks.size():
		if tracks[index].clip == &"Idle":
			initial = index
			break
	clips.select(initial)
	select_clip(initial)

func select_clip(index: int) -> void:
	for player in players:
		player.stop()
	var track := tracks[index]
	update_clip_equipment(track.clip)
	var player: AnimationPlayer = track.player
	player.speed_scale = speeds[speed.selected]
	player.play(track.clip)
	player.advance(0.0)
	player.pause()
	timeline.max_value = player.get_animation(track.clip).length
	timeline.set_value_no_signal(0.0)
	play.text = "Lecture"

func update_clip_equipment(clip: StringName) -> void:
	var fire := clip in [&"Shoot", &"ShootStudy", &"ShootClose", &"Pistol_Attack"]
	var cover := str(clip).begins_with("Cover")
	var drawn := fire or (cover and model.find_child("EquipmentDrawnInCover", true, false) != null)
	var visibility := {
		"EquipmentDrawn_*": drawn,
		"EquipmentThrown_*": fire,
		"EquipmentHolstered_*": not drawn,
		"EquipmentMelee_*": clip in [&"Melee", &"Attack"],
		"EquipmentCarbine_*": clip == &"CarbineFire",
		"EquipmentHeal_*": clip in [&"MedicalAid", &"MedicalAidPrototype"],
		"EquipmentPsi_*": clip == &"PsiCast",
	}
	for pattern in visibility:
		for part: Node3D in model.find_children(pattern, "Node3D", true, false):
			part.visible = visibility[pattern]
	for part: Node3D in model.find_children("EquipmentCarry_*", "Node3D", true, false):
		part.visible = clip in [&"Idle", &"Walk"] or (
			part.name.begins_with("EquipmentCarry_CoverHit_") and (cover or clip == &"Hit"))

func toggle_playback() -> void:
	var track := tracks[clips.selected]
	var player: AnimationPlayer = track.player
	if player.is_playing():
		player.pause()
	else:
		var position := timeline.value
		player.play(track.clip)
		player.seek(0.0 if position >= timeline.max_value else position, true)

func change_speed(index: int) -> void:
	if not tracks.is_empty():
		tracks[clips.selected].player.speed_scale = speeds[index]

func seek_clip(value: float) -> void:
	if tracks.is_empty():
		return
	var track := tracks[clips.selected]
	var player: AnimationPlayer = track.player
	var was_playing := player.is_playing()
	if player.current_animation.is_empty():
		player.play(track.clip)
	player.seek(value, true)
	if not was_playing:
		player.pause()

func _process(delta: float) -> void:
	if spin.button_pressed and model != null:
		yaw += delta * 0.65
		update_camera()
	if not tracks.is_empty():
		var player: AnimationPlayer = tracks[clips.selected].player
		play.text = "Pause" if player.is_playing() else "Lecture"
		if not scrubbing:
			timeline.set_value_no_signal(player.current_animation_position)

func reset_camera() -> void:
	target = focus
	yaw = 0.15 if stage_map == null else 0.55
	pitch = 0.12 if stage_map == null else 0.28
	distance = frame_distance
	update_camera()

func update_camera() -> void:
	var direction := Vector3(sin(yaw) * cos(pitch), sin(pitch), cos(yaw) * cos(pitch))
	camera.position = target + direction * distance
	camera.look_at(target)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_RIGHT:
		var pan_scale := distance * 0.0015
		target += (-camera.basis.x * event.relative.x + camera.basis.y * event.relative.y) * pan_scale
		update_camera()
	elif event is InputEventMouseMotion and event.button_mask & MOUSE_BUTTON_MASK_LEFT:
		yaw -= event.relative.x * 0.008
		pitch = clampf(pitch + event.relative.y * 0.008, -1.45, 1.45)
		update_camera()
	elif event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			distance = maxf(frame_distance * 0.12, distance * 0.88)
			update_camera()
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			distance = minf(frame_distance * 8.0, distance / 0.88)
			update_camera()
