extends SceneTree
## Exercise area falloff and missile stock against four stationary targets.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected handoff and capture path")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.enemy_units.size() == 1)
	var actor: Dictionary = scene.player_units[0]
	assert(actor.missiles_remaining == 2 and "Missile Salvo" in actor.available_actions)
	var origin: Vector2i = actor.position
	var cells: Array[Vector2i] = []
	for cell: Vector2i in board.reachable_cells(origin, 8):
		if cell != origin and board.has_los(origin, cell, []):
			cells.append(cell)
	var targets: Array[Vector2i] = []
	for center in cells:
		if absi(center.x - origin.x) + absi(center.y - origin.y) < 3:
			continue
		var rings := {0: center}
		for cell in cells:
			var distance := absi(cell.x - center.x) + absi(cell.y - center.y)
			if distance in [1, 2, 3] and not rings.has(distance):
				rings[distance] = cell
		if rings.size() == 4:
			for distance in range(4):
				targets.append(rings[distance])
			break
	assert(targets.size() == 4, "No visible blast footprint for the fixture")
	var template: Dictionary = scene.enemy_units[0].duplicate(true)
	scene.enemy_units.clear()
	for index in range(targets.size()):
		var hostile := template.duplicate(true)
		hostile.merge({"position": targets[index], "hp": 50, "max_hp": 50}, true)
		scene.enemy_units.append(hostile)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	assert(board._actor_models.size() >= 5)
	for index in range(targets.size()):
		assert(scene._is_enemy_visible_to_player(index))
	scene._camera.position = board.cell_to_world(targets[0])
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()

	# Reserve AP after both salvos so the auto-advance cannot move the targets.
	actor.ap = 6
	for salvo in range(2):
		scene._execute_action("Missile Salvo")
		scene._on_cell_clicked(targets[0], true)
		assert(actor.ap == 4 - 2 * salvo and actor.missiles_remaining == 1 - salvo, scene.status_line)
		for index in range(4):
			var damage := 10 - index if index < 3 else 0
			assert(scene.enemy_units[index].hp == 50 - damage * (salvo + 1), scene.status_line)
		if salvo == 0:
			await create_timer(.18).timeout
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(args[1]) == OK)
		while scene._pending_player_impacts > 0:
			await process_frame
	assert("Missile Salvo" not in actor.available_actions)
	scene.selected_action = "Missile Salvo"
	scene._apply_missile_salvo(targets[0])
	assert(actor.ap == 2 and scene.enemy_units[0].hp == 30)
	assert(scene.status_line == "No missiles remaining.")
	print("GROUPED_MISSILE_SALVO_PASS cells=", targets, " damage_per_salvo=[10, 9, 8, 0] stock=0")
	quit()
