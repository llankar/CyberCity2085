extends SceneTree
const Checkpoint = preload("res://scripts/tactical_checkpoint.gd")
func _initialize() -> void: call_deferred("run")
func run() -> void:
	var args := OS.get_cmdline_user_args()
	var path := ""
	var side := "player"
	var resume_model := ""
	var reject_resume := "--reject-resume" in args
	for i in range(args.size()-1):
		if args[i] == "--handoff": path = args[i+1]
		if args[i] == "--phase": side = args[i+1]
		if args[i] == "--qa-resume-model": resume_model = args[i+1]
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = path
	if "--qa-classic" in args: scene.visual_mode = false
	root.add_child(scene)
	for i in range(10):
		if scene.battle_started: break
		await process_frame
	assert(scene.battle_started)
	if "--qa-isometric" in args:
		var event := InputEventKey.new()
		event.keycode = KEY_F11; event.pressed = true
		scene._gui_input(event)
		assert(not scene._battlefield.top_down)
	var origin: Vector2i = scene._cell_position(scene.player_units[0])
	var moved := false
	for cell: Vector2i in scene._battlefield.reachable_cells(origin, 1):
		if cell == origin or scene._is_cell_occupied(cell, 0, -1): continue
		scene._move_active_unit_to(cell)
		moved = true; break
	assert(moved and scene.player_units[0].ap == 3)
	scene._execute_action("Defend")
	var ap_before_overwatch: int = scene.player_units[0].ap
	scene._execute_action("Overwatch")
	assert(scene.overwatch_indices == [0])
	assert(scene.player_units[0].ap == ap_before_overwatch - 1)
	var spent_strike: bool = scene.heavy_strike_available and side == "player"
	if spent_strike:
		scene.selected_action = "VTOL Heavy Strike"
		scene._apply_missile_salvo(scene._cell_position(scene.player_units[0]))
		assert(scene.heavy_strike_used and scene.player_units[0].ap == ap_before_overwatch - 1)
		assert(scene.selected_action == "MOVE", "A spent strike exits targeting")
	scene.player_units[0].hp = maxi(1, int(scene.player_units[0].hp)-2)
	scene.player_units[0].starver_infected = true
	scene.player_units[0].damage_taken = 2
	scene.player_units[0].status_effects = ["bleed"]
	var marked_cell: Vector2i = scene._cell_position(scene.player_units[0])
	scene.enemy_units[0].precision_lock = [0, marked_cell.x, marked_cell.y]
	scene.enemy_units[0].sludge_aim = [marked_cell.x, marked_cell.y]
	scene.enemy_units[0].sludge_cell = [origin.x, origin.y]
	scene.turn_number = 3
	scene.player_units[0].medical_utility_turn = 3
	scene.objective_progress = 1
	scene.pending_retreat_confirmation = spent_strike
	scene.pending_end_turn_confirmation = not spent_strike
	scene.selected_action = "Pistol Shot"
	scene._camera.position = Vector2(93, 171)
	scene._camera.zoom = Vector2.ONE * 8.0
	scene.turn_side = side
	scene.enemy_turn_timer = 0.8
	for unit: Dictionary in scene.player_units:
		if unit.get("missiles_remaining", 0) > 0:
			unit.missiles_remaining = 0
			unit.available_actions.erase("Missile Salvo")
	scene._sync_display()
	scene.set_process(false)
	await process_frame
	var channel: String = scene.handoff.session.snapshot_path
	assert(FileAccess.file_exists(channel))
	var snapshot: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(channel))
	assert(Checkpoint.validate(snapshot, scene).is_empty())
	assert(snapshot.state.player_units[0].medical_utility_turn == 3)
	var invalid_medical := snapshot.duplicate(true)
	invalid_medical.state.player_units[0].medical_utility_turn = 4
	assert(Checkpoint.validate(invalid_medical, scene) == "Invalid medical utility turn")
	var invalid_lock := snapshot.duplicate(true)
	invalid_lock.state.enemy_units[0].precision_lock = [scene.player_units.size(), marked_cell.x, marked_cell.y]
	assert(Checkpoint.validate(invalid_lock, scene) == "Invalid precision lock")
	var invalid_sludge := snapshot.duplicate(true)
	invalid_sludge.state.enemy_units[0].sludge_cell = [-1, marked_cell.y]
	assert(Checkpoint.validate(invalid_sludge, scene) == "Invalid sludge cell")
	var invalid := snapshot.duplicate(true)
	invalid.state.player_units[0].starver_infected = "true"
	assert(not Checkpoint.validate(invalid, scene).is_empty())
	invalid.state.player_units[0].starver_infected = true
	invalid.state.player_units[0].position = [-1, 0]
	assert(not Checkpoint.validate(invalid, scene).is_empty())
	assert(scene._cell_position(scene.player_units[0]) != origin)
	var handoff: Dictionary = scene.handoff.duplicate(true)
	handoff.resume_snapshot = snapshot.duplicate(true)
	# Legacy or stale cosmetic data must give way to the deployed loadout.
	handoff.resume_snapshot.state.player_units[0].erase("primary_visual")
	handoff.resume_snapshot.state.player_units[0]["sidearm_visual"] = "obsolete_fixture"
	if not resume_model.is_empty():
		assert((scene.visual_mode and scene._battlefield.has_environment_model()) == ("--qa-native-start" in args))
		handoff["resume_model_3d"] = resume_model
		handoff["resume_asset_base_dir"] = handoff.asset_base_dir
		handoff["asset_base_dir"] = path.get_base_dir().path_join("previous-installation")
		if not scene.visual_mode:
			handoff.resume_snapshot.camera.erase("native_map") # A pre-upgrade classic checkpoint.
	handoff.resume_snapshot.state.player_units[0].erase("base_ap")
	if side == "player":
		handoff.resume_snapshot.state.erase("heavy_strike_used")
	if reject_resume: handoff.resume_snapshot.state.player_units[0].max_hp = -1
	preload("res://scripts/session_mailbox.gd").publish(path, handoff)
	scene._audio.stop_playback()
	scene.queue_free()
	await process_frame
	if "--qa-resize" in args: root.size = Vector2i(1600,900)
	var resumed = load("res://scenes/combat_mission_ui.tscn").instantiate()
	resumed.handoff_path = path
	root.add_child(resumed)
	resumed.set_process(false)
	for i in range(10):
		if resumed.battle_started or not resumed._recovery_error.is_empty(): break
		await process_frame
	if reject_resume:
		assert(not resumed._recovery_error.is_empty() and not resumed.battle_started)
		var status: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(str(resumed.handoff.session.status_path)))
		assert(status.event == "error" and not status.ready)
		assert(resumed._unit_tokens.is_empty(), "Never spawn a fresh encounter as a silent fallback")
		print("TACTICAL_CHECKPOINT_REJECT_PASS")
		resumed._audio.stop_playback()
		resumed.queue_free()
		await process_frame
		quit(); return
	assert(resumed._recovery_error.is_empty(), resumed._recovery_error)
	assert(resumed.battle_started)
	if not resume_model.is_empty():
		assert(resumed._battlefield.has_environment_model())
		assert(resumed.project_root == handoff.resume_asset_base_dir)
	resumed.set_process(false)
	var after := Checkpoint.capture(resumed)
	var normalized: Dictionary = JSON.parse_string(JSON.stringify(after))
	assert(normalized.state == snapshot.state, "All tactical state including AP/postures/objective must roundtrip")
	assert(normalized.state.enemy_units[0].precision_lock == snapshot.state.enemy_units[0].precision_lock)
	for field in ["sludge_aim", "sludge_cell"]:
		assert(normalized.state.enemy_units[0][field] == snapshot.state.enemy_units[0][field])
	assert(resumed.player_units[0].hp == snapshot.state.player_units[0].hp, "Loading must not release queued damage")
	assert(resumed.player_units[0].medical_utility_turn == resumed.turn_number)
	assert(resumed.heavy_strike_used == spent_strike)
	if resumed.heavy_strike_available:
		assert(("VTOL Heavy Strike" in resumed.player_units[0].available_actions) != spent_strike)
	assert(resumed.overwatch_indices == [0] and resumed.player_units[0].ap == ap_before_overwatch - 1)
	if "--qa-resize" in args:
		assert(after.camera.viewport == [1600.0,900.0])
		assert(after.camera.zoom >= resumed._ZOOM_MIN and after.camera.zoom <= resumed._AUTO_FRAME_MAX)
	elif normalized.camera.visual_mode != snapshot.camera.visual_mode or normalized.camera.native_map != snapshot.camera.native_map:
		assert(not resume_model.is_empty() and normalized.camera.native_map and not normalized.camera.top_down)
		assert(normalized.camera.position != snapshot.camera.position, "Reframe the squad when switching to native 3D")
	else: assert(normalized.camera == snapshot.camera)
	for key in snapshot.token_facings:
		assert(normalized.token_facings.get(key) == snapshot.token_facings[key])
	assert(resumed._unit_tokens.p0.position == resumed._battlefield.cell_to_world(resumed._cell_position(resumed.player_units[0])))
	if side == "player":
		assert(resumed._hud.status_line.begins_with("Confirm retreat" if spent_strike else "Confirm end turn"))
		assert(resumed._cancel_tactical_confirmation())
		resumed.selected_action = "MOVE"
		resumed._sync_display()
		resumed._camera.force_update_scroll()
		var origin_after: Vector2i = resumed._cell_position(resumed.player_units[0])
		var clicked := false
		for destination: Vector2i in resumed._battlefield.reachable_cells(origin_after, 1):
			if destination == origin_after or resumed._is_cell_occupied(destination, 0, -1) or destination == resumed.objective.cell: continue
			var event := InputEventMouseButton.new()
			event.button_index = MOUSE_BUTTON_LEFT; event.pressed = false
			event.position = root.get_canvas_transform() * resumed._battlefield.cell_to_world(destination)
			var ap_before: int = int(resumed.player_units[0].ap)
			resumed._battlefield._unhandled_input(event)
			assert(resumed._cell_position(resumed.player_units[0]) == destination and resumed.player_units[0].ap == ap_before-1)
			clicked = true; break
		assert(clicked, "No legal destination to verify viewport-to-grid click after restore")
		assert(resumed.overwatch_indices.is_empty(), "moving cancels restored Overwatch")
	if side == "enemy":
		resumed._resolve_enemy_turn()
		# The restored enemy phase can wait for its queued impact presentation.
		resumed.set_process(true)
		var deadline := Time.get_ticks_msec() + 1500
		while resumed.turn_side == "enemy" and Time.get_ticks_msec() < deadline:
			await process_frame
		assert(resumed.turn_number == 4 and resumed.turn_side == "player")
		assert(resumed.overwatch_indices.is_empty(), "restored Overwatch expires after the enemy phase")
	print("TACTICAL_CHECKPOINT_ROUNDTRIP_PASS ", side)
	resumed._audio.stop_playback()
	resumed.queue_free()
	await process_frame
	await create_timer(0.1).timeout
	quit()
