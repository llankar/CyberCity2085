extends SceneTree
## Compare how a sniper responds to an exposed or guarding frontline ally.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert((args.size() == 3 and args[2] in ["guard", "exposed"])
		or (args.size() == 4 and args[2] in ["cadence", "mixed-cadence"]))
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var board = scene._battlefield
	if args[2] in ["cadence", "mixed-cadence"]:
		await measure_cadence(scene, board, int(args[3]), args[1], args[2] == "mixed-cadence")
		quit()
		return
	assert(board.has_environment_model() and scene.player_units.size() == 2 and scene.enemy_units.size() == 1)
	var rook: Dictionary = scene.player_units[0]
	var robot: Dictionary = scene.player_units[1]
	var sniper: Dictionary = scene.enemy_units[0]
	var origin: Vector2i = rook.position
	var cells: Array[Vector2i] = board.reachable_cells(origin, 6)
	var staged := false
	for contact in cells:
		if distance(origin, contact) != 3 or not board.has_los(origin, contact, []):
			continue
		for flank in cells:
			if distance(contact, flank) == 4 and distance(origin, flank) <= 3 and board.has_los(contact, flank, []):
				sniper.position = contact
				robot.position = flank
				staged = true
				break
		if staged:
			break
	assert(staged)
	sniper.merge({"enemy_subtype": "sniper", "visual_asset": "enemy_sniper", "hp": 50, "max_hp": 50}, true)
	rook.defense = robot.defense
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for key in ["p0", "p1", "e0"]:
		assert(board._actor_models.has(key) and not scene._unit_tokens[key].model_body_visible)
	scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(sniper.position), .5)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()

	var guard := args[2] == "guard"
	var defense: int = rook.defense
	var ap: int = rook.ap
	var hp := [int(rook.hp), int(robot.hp)]
	var odds_before: float = scene._enemy_hit_chance(0, 0, "FIRE", 65.0)
	if guard:
		scene._execute_action("Defend")
		assert(rook.ap == ap - 1 and rook.defense == defense + 3 and 0 in scene.defend_indices)
		assert(is_equal_approx(scene._enemy_hit_chance(0, 0, "FIRE", 65.0), odds_before - 21.0))
	await create_timer(.35).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1]) == OK)
	var target: int = scene._select_visible_player_target(sniper, "sniper", 36)
	assert(target == (1 if guard else 0), "Expected guard to change the preferred target")
	seed(1)
	var started := Time.get_ticks_msec()
	scene._end_player_turn()
	while scene.turn_number < 2 and not scene.battle_ended and Time.get_ticks_msec() - started < 15000:
		await process_frame
	assert(scene.turn_number == 2 and scene.turn_side == "player")
	assert(scene.defend_indices.is_empty() and rook.defense == defense and rook.ap == ap)
	var losses := [hp[0] - int(rook.hp), hp[1] - int(robot.hp)]
	assert(losses[target] > 0 and losses[1 - target] == 0, "The sniper must hit the preferred target")
	print("MIXED_GUARD_PASS mode=", args[2], " target=", target,
		" damage=", losses, " enemy_phase_ms=", Time.get_ticks_msec() - started)
	quit()

func distance(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)

func measure_cadence(scene, board, hostile_count: int, capture: String, mixed: bool) -> void:
	assert(board.has_environment_model() and scene.player_units.size() == 5)
	var origin: Vector2i = scene.player_units[0].position
	var occupied := {}
	for unit: Dictionary in scene.player_units:
		occupied[unit.position] = true
	var template: Dictionary = scene.enemy_units[0].duplicate(true)
	scene.enemy_units.clear()
	occupied.erase(origin)
	var starts := stage_cadence(board, origin, occupied, hostile_count, mixed)
	assert(not starts.is_empty(), "No lane fits the requested formation")
	scene.player_units[0].position = starts.pop_front()
	for index in starts.size():
		var cell := starts[index]
		var melee := mixed and index < 2
		var hostile := template.duplicate(true)
		hostile.merge({"name": "Pacing hostile %d" % scene.enemy_units.size(), "position": cell,
			"enemy_subtype": "grunt" if melee else "sniper", "enemy_theme": "starver" if melee else "",
			"visual_asset": "enemy_starver_20_long_claw" if melee else "enemy_sniper",
			"hp": 50, "max_hp": 50}, true)
		scene.enemy_units.append(hostile)
	assert(scene.enemy_units.size() == hostile_count)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	assert(board._actor_models.size() >= 5 + hostile_count)
	scene._frame_squad()
	scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(capture) == OK)
	seed(1)
	var frame_times := PackedFloat64Array()
	var last_draw := [Time.get_ticks_usec()]
	var slow_frames: Array[Dictionary] = []
	var record_draw := func() -> void:
		var now := Time.get_ticks_usec()
		var interval_ms: float = (now - last_draw[0]) / 1000.0
		if interval_ms >= 20.0:
			var pending := 0
			for queue: Array in scene._enemy_impact_queues.values():
				pending += queue.size()
			slow_frames.append({"frame": frame_times.size(), "ms": interval_ms,
				"side": scene.turn_side, "pending_impacts": pending, "effects": scene._visual_fx.effects.size(),
				"last_log": scene.combat_log.back() if not scene.combat_log.is_empty() else ""})
		frame_times.append(interval_ms)
		last_draw[0] = now
	RenderingServer.frame_post_draw.connect(record_draw)
	for frame in range(120):
		await RenderingServer.frame_post_draw
	print_render_timing("MIXED_IDLE_RENDER_TIMING", frame_times)
	frame_times.clear()
	slow_frames.clear()
	last_draw[0] = Time.get_ticks_usec()
	var phase_start := Time.get_ticks_msec()
	var phase_elapsed: float = scene.elapsed_time
	scene._end_player_turn()
	var peak_pending := 0
	var action_image: Image
	var saw_action := false
	var capture_action := not OS.has_environment("CYBERCITY_TEST_TIMING_WITHOUT_CAPTURE")
	var saw_ordered_bullet := false
	while scene.turn_number < 2 and not scene.battle_ended and Time.get_ticks_msec() - phase_start < 20000:
		await process_frame
		for queue: Array in scene._enemy_impact_queues.values():
			peak_pending = maxi(peak_pending, queue.size())
		for effect: Dictionary in scene._visual_fx.effects:
			if effect.kind in ["fire", "precision"] and is_equal_approx(float(effect.flight_time), .17):
				saw_ordered_bullet = true
		if not saw_action and not scene._visual_fx.effects.is_empty():
			saw_action = true
			if capture_action:
				await RenderingServer.frame_post_draw
				action_image = root.get_texture().get_image()
	var wall_ms := Time.get_ticks_msec() - phase_start
	RenderingServer.frame_post_draw.disconnect(record_draw)
	assert(scene.turn_number == 2 and scene.turn_side == "player" and scene._enemy_impact_queues.is_empty())
	var attacks := 0
	for line: String in scene.combat_log:
		if line.begins_with("Pacing hostile "):
			attacks += 1
	var moved := 0
	for index in starts.size():
		moved += int(scene.enemy_units[index].position != starts[index])
	assert(attacks >= hostile_count and saw_action, "All staged hostiles must participate")
	if capture_action:
		assert(action_image != null and action_image.save_png(capture.get_basename() + "-action.png") == OK)
	assert(not mixed or (moved > 0 and peak_pending > 0),
		"Expected movement and queued impacts, moved=%d queued=%d" % [moved, peak_pending])
	assert(saw_ordered_bullet == mixed, "Only mixed ordered fire uses the shorter bullet travel")
	print("MIXED_CADENCE_PASS allies=5 enemies=", hostile_count, " attack_logs=", attacks, " moved=", moved,
		" peak_target_queue=", peak_pending, " wall_ms=", wall_ms,
		" game_ms=", roundi((scene.elapsed_time - phase_elapsed) * 1000))
	print_render_timing("MIXED_RENDER_TIMING", frame_times)
	for sample in slow_frames:
		if sample.frame > 0:
			print("MIXED_SLOW_FRAME ", JSON.stringify(sample))

func print_render_timing(label: String, frame_times: PackedFloat64Array) -> void:
	assert(frame_times.size() > 2)
	# Discard the first partial interval before the next completed frame.
	frame_times.remove_at(0)
	frame_times.sort()
	print(label, " frames=", frame_times.size(),
		" p95_ms=", frame_times[ceili(frame_times.size() * .95) - 1],
		" max_ms=", frame_times[-1])

func stage_cadence(board, initial: Vector2i, occupied: Dictionary, count: int, mixed: bool) -> Array[Vector2i]:
	var origins: Array[Vector2i] = [initial]
	origins.append_array(board.reachable_cells(initial, 10))
	for origin in origins:
		if occupied.has(origin):
			continue
		var contact: Array[Vector2i] = []
		var ranged: Array[Vector2i] = []
		for cell: Vector2i in board.reachable_cells(origin, 9):
			if occupied.has(cell) or not board.has_los(origin, cell, []):
				continue
			var gap := distance(origin, cell)
			if mixed and gap == 2:
				contact.append(cell)
			elif gap >= 3:
				ranged.append(cell)
		var contact_count := 2 if mixed else 0
		if contact.size() >= contact_count and ranged.size() >= count - contact_count:
			var formation: Array[Vector2i] = [origin]
			formation.append_array(contact.slice(0, contact_count))
			formation.append_array(ranged.slice(0, count - contact_count))
			return formation
	return []
