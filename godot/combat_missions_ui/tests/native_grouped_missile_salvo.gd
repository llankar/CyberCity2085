extends SceneTree
## Exercise area falloff and missile stock against four stationary targets.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() in [2, 3, 5, 6], "Expected handoff, capture path, optional action, seed/HP and layout")
	var comparison := args[2] if args.size() >= 3 else ""
	var sample_seed := int(args[3]) if args.size() >= 5 else 0
	var target_hp := int(args[4]) if args.size() >= 5 else 50
	var dispersed := args.size() == 6 and args[5] == "--dispersed"
	assert(args.size() < 6 or dispersed)
	assert(target_hp >= 8)
	assert(comparison in ["", "Missile Salvo", "Grenade", "Rifle Burst", "Shock Burst"])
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
	for cell: Vector2i in board.reachable_cells(origin, 12 if dispersed else 8):
		if cell != origin and board.has_los(origin, cell, []):
			cells.append(cell)
	var targets: Array[Vector2i] = []
	for center in cells:
		if absi(center.x - origin.x) + absi(center.y - origin.y) < 3:
			continue
		if dispersed:
			targets.assign([center])
			for cell in cells:
				if targets.all(func(other: Vector2i): return absi(cell.x - other.x) + absi(cell.y - other.y) > 4):
					targets.append(cell)
				if targets.size() == 4:
					break
			if targets.size() == 4:
				break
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
		hostile.merge({"position": targets[index], "hp": target_hp, "max_hp": target_hp}, true)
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

	if not comparison.is_empty():
		await compare_opening(scene, actor, targets[0], comparison, args[1], sample_seed, target_hp, dispersed)
		quit()
		return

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

func compare_opening(scene, actor: Dictionary, target: Vector2i, attack: String,
		capture: String, sample_seed: int, target_hp: int, dispersed: bool) -> void:
	# Give the same chassis access to a grenade only for this comparison.
	if attack == "Grenade" and attack not in actor.available_actions:
		actor.available_actions.append(attack)
	assert(attack in actor.available_actions and actor.ap == 2)
	var initial_hp: int = actor.hp
	seed(sample_seed)
	if attack in ["Rifle Burst", "Shock Burst"]:
		scene._attack_enemy(0, attack)
		assert(actor.ap == 1, scene.status_line)
		while scene._pending_player_impacts > 0:
			await process_frame
		scene._attack_enemy(0, attack)
	else:
		scene._execute_action(attack)
		scene._visual_cell_hovered(target)
		if attack == "Missile Salvo" and target_hp == 9:
			var expected_kos := 1 if dispersed else 2
			assert(scene._battlefield.blast_preview_label.ends_with("KOs: %d" % expected_kos))
			if capture != "-":
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(capture.get_basename() + "-preview.png") == OK)
		scene._on_cell_clicked(target, true)
	assert(actor.ap == 0, scene.status_line)
	var damage: Array[int] = []
	for hostile: Dictionary in scene.enemy_units:
		damage.append(target_hp - int(hostile.hp))
	match attack:
		"Missile Salvo":
			var expected := [mini(10, target_hp), 0, 0, 0] if dispersed else [mini(10, target_hp), mini(9, target_hp), 8, 0]
			assert(damage == expected and actor.missiles_remaining == 1)
		"Grenade":
			assert(damage == ([8, 0, 0, 0] if dispersed else [8, 7, 6, 0]) and actor.missiles_remaining == 2)
		"Rifle Burst", "Shock Burst":
			assert(damage.slice(1) == [0, 0, 0] and actor.missiles_remaining == 2)
	if capture != "-":
		await create_timer(.48).timeout
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(capture) == OK)
	var deadline := Time.get_ticks_msec() + 20000
	while scene.turn_number < 2 and not scene.battle_ended and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(scene.turn_number == 2 or scene.battle_ended, "Enemy response timed out")
	var enemy_positions: Array[Vector2i] = []
	for hostile: Dictionary in scene.enemy_units:
		enemy_positions.append(hostile.position)
	print("GROUPED_OPENING_PASS action=", attack, " damage=", damage,
		" seed=", sample_seed, " dispersed=", dispersed, " kills=", damage.count(target_hp),
		" hp_lost=", initial_hp - int(actor.hp), " turn=", scene.turn_number,
		" enemy_positions=", enemy_positions)
