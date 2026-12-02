extends SceneTree

const TRIALS := [
	["Katana Slash", 1, 1],
	["Precision Shot", 14, 2],
	["Mind Spike", 10, 1],
	["Plasma Burst", 14, 2],
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] == "authored-cover"),
		"Expected bridge handoff, evidence directory and optional authored-cover mode")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == TRIALS.size())
	var enemy: Dictionary = scene.enemy_units[0]
	if args.size() == 3:
		var passed := await check_low_cover(scene, enemy, args[1], true)
		if passed:
			print("NATIVE_AUTHORED_COVER_PASS")
		quit(0 if passed else 1)
		return
	check_health_bar_overlap(scene)
	for index in TRIALS.size():
		var trial: Array = TRIALS[index]
		var action: String = trial[0]
		var attacker: Dictionary = scene.player_units[index]
		var origin: Vector2i = attacker.position
		var candidate := Vector2i(-1, -1)
		for cell: Vector2i in board.reachable_cells(origin, trial[1]):
			var offset := cell - origin
			if absi(offset.x) + absi(offset.y) == trial[1] and board.has_los(origin, cell, []):
				if not scene.player_units.any(func(unit: Dictionary): return unit.position == cell):
					candidate = cell
					break
		assert(candidate.x >= 0, "Expected a legal target for " + action)
		enemy.merge({"position": candidate, "hp": 100, "max_hp": 100}, true)
		scene._spawn_all_tokens()
		scene._update_player_visibility()
		scene._on_unit_clicked(index, false)
		scene._frame_squad()
		scene._camera.force_update_scroll()
		board.sync_environment_actors(scene._unit_tokens, "p%d" % index)
		var token = scene._unit_tokens["p%d" % index]
		var visual_id := str(attacker.get("visual_asset", ""))
		if visual_id.is_empty():
			visual_id = str(token.visual_key)
		assert(not token.model_body_visible)
		assert(board._actor_scenes.get("individual/" + visual_id) != null)
		var model: Node3D = board._actor_models["p%d" % index].model
		assert(has_mipmapped_albedo(model), visual_id)
		assert(token.native_health_top < 0.0, visual_id)
		assert(token._health_bar_rect().end.y < token.native_health_top, visual_id)
		assert(action in scene._hud._visible_actions)
		if action == "Precision Shot":
			var overwatch := scene._hud._action_btns["Overwatch"] as Button
			assert(overwatch.tooltip_text.begins_with("1 AP. Fire Precision Shot once"))
			assert(overwatch.tooltip_text.ends_with("within 15 tiles."))
		var hp: int = enemy.hp
		var ap: int = attacker.ap
		scene._execute_action(action)
		assert(scene.selected_action == action)
		var chance: float = scene._player_hit_chance(attacker, enemy, scene._action_type(action), action)
		var roll_seed := 1
		seed(roll_seed)
		while roll_seed < 100 and randf() * 100.0 >= chance:
			roll_seed += 1
			seed(roll_seed)
		seed(roll_seed)
		scene._on_unit_clicked(0, true)
		assert(attacker.ap == ap - trial[2] and enemy.hp < hp, action)
		await create_timer(0.28).timeout
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join("%s.png" % attacker.role)) == OK)
		print("STARTER_ACTION ", attacker.name, " ", action, " distance=", trial[1],
			" AP=", ap - attacker.ap, " damage=", hp - enemy.hp, " hit_chance=", chance)
	await check_spotter(scene, enemy, args[1])
	if not await check_low_cover(scene, enemy, args[1]):
		quit(1)
		return
	if not await check_lethal_overwatch(scene, enemy, args[1]):
		quit(1)
		return
	print("NATIVE_STARTER_LOADOUTS_PASS")
	quit()


func has_mipmapped_albedo(model: Node3D) -> bool:
	var found := false
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.get_surface_override_material_count():
			var material := mesh.get_active_material(surface) as BaseMaterial3D
			if material == null or material.albedo_texture == null:
				continue
			var image := material.albedo_texture.get_image()
			if image == null or not image.has_mipmaps():
				return false
			found = true
	return found


func check_health_bar_overlap(scene) -> void:
	var board = scene._battlefield
	board.sync_environment_actors(scene._unit_tokens, "p0")
	var first = scene._unit_tokens.p0
	var second = scene._unit_tokens.p1
	var saved: Vector2 = second.position
	second.position = first.position
	second.native_health_top = first.native_health_top
	var first_base: Rect2 = first.get_global_transform_with_canvas() * first._health_bar_rect(false)
	var second_base: Rect2 = second.get_global_transform_with_canvas() * second._health_bar_rect(false)
	assert(first_base.intersects(second_base))
	board._layout_native_health_bars()
	var first_bar: Rect2 = first.get_global_transform_with_canvas() * first._health_bar_rect()
	var second_bar: Rect2 = second.get_global_transform_with_canvas() * second._health_bar_rect()
	assert(not first_bar.intersects(second_bar))
	second.position = saved
	board.sync_environment_actors(scene._unit_tokens, "p0")


func check_spotter(scene, enemy: Dictionary, output: String) -> void:
	var board = scene._battlefield
	var sniper: Dictionary = scene.player_units[1]
	var spotter: Dictionary = scene.player_units[0]
	var origin: Vector2i = sniper.position
	var distance: int = scene._vision_range(sniper) + 1
	assert(distance <= scene._action_range("Precision Shot"))
	var destination := Vector2i(-1, -1)
	var spot := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, distance):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) != distance or not board.has_los(origin, cell, []):
			continue
		var adjacent: Array[Vector2i] = board.reachable_cells(cell, 1)
		if not adjacent.is_empty():
			destination = cell
			spot = adjacent[0]
			break
	assert(destination.x >= 0)
	for index in [0, 2, 3]:
		scene.player_units[index].hp = 0
	enemy.merge({"position": destination, "hp": 100}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._on_unit_clicked(1, false)
	sniper.ap = 4
	assert(not scene._is_enemy_visible_to_player(0))
	scene._attack_enemy(0, "Precision Shot")
	assert(sniper.ap == 4 and enemy.hp == 100)

	spotter.hp = spotter.max_hp
	spotter.position = spot
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	assert(scene._is_enemy_visible_to_player(0))
	scene._execute_action("Precision Shot")
	seed(1)
	scene._on_unit_clicked(0, true)
	assert(sniper.ap == 2 and enemy.hp == 89, "A spotted hostile within weapon range permits the shot")
	await create_timer(0.28).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("spotter.png")) == OK)
	print("STARTER_SPOTTER distance=", distance, " AP=2, damage=", 100 - enemy.hp)


func check_low_cover(scene, enemy: Dictionary, output: String, authored := false) -> bool:
	var board = scene._battlefield
	var sniper: Dictionary = scene.player_units[1]
	var shooter: Vector2i = sniper.position
	var target := Vector2i(-1, -1)
	var cover := Vector2i(-1, -1)
	if authored:
		shooter = Vector2i(19, 5)
		cover = Vector2i(19, 8)
		target = Vector2i(19, 9)
		assert(board.cover_nodes.any(func(node: Dictionary): return node.wall_id == "north_bollards" and node.cell == cover))
		assert(not board.is_wall(shooter) and not board.is_wall(target))
		assert(board.has_los(shooter, target, []) and board.has_low_cover_toward(target, shooter))
	else:
		for direction: Vector2i in [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]:
			var end := shooter + direction * 5
			var candidate := end - direction
			if board.find_path(shooter, end).is_empty() or not board.has_los(shooter, end, []):
				continue
			if candidate not in board._blocked and not board.has_low_cover_toward(end, shooter):
				target = end
				cover = candidate
				break
		assert(target.x >= 0, "Expected an open lane for the controlled cover fixture")
		board._blocked.append(cover)
	sniper.position = shooter
	sniper.ap = 4
	enemy.merge({"position": target, "hp": 100, "max_hp": 100}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._on_unit_clicked(1, false)
	scene._frame_squad()
	scene._camera.force_update_scroll()
	scene._execute_action("Precision Shot")
	scene.selected_target_index = 0
	scene._sync_display()
	var chance: float = scene._player_hit_chance(sniper, enemy, "FIRE", "Precision Shot")
	assert(scene._hud.target_info.chance_label == "SHOT: %d %% / LOW COVER" % int(chance))
	var roll_seed := 1
	seed(roll_seed)
	var roll := randf() * 100.0
	while roll_seed < 100 and (roll < chance or roll >= chance + 15.0):
		roll_seed += 1
		seed(roll_seed)
		roll = randf() * 100.0
	assert(roll >= chance and roll < chance + 15.0)
	seed(roll_seed)
	scene._on_unit_clicked(0, true)
	assert(sniper.ap == 2 and enemy.hp == 100)
	await create_timer(0.28).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("low-cover.png")) == OK)
	board._blocked.erase(cover)
	var open_chance: float = scene._player_hit_chance(sniper, enemy, "FIRE", "Precision Shot")
	assert(open_chance == chance + 15.0)
	sniper.ap = 4
	scene._execute_action("Precision Shot")
	seed(roll_seed)
	scene._on_unit_clicked(0, true)
	assert(sniper.ap == 2 and enemy.hp == 89)
	print("STARTER_LOW_COVER covered=", chance, " open=", open_chance, " roll=", roll,
		" AP=2, covered_damage=0, open_damage=11")
	await create_timer(0.28).timeout
	return true


func check_lethal_overwatch(scene, enemy: Dictionary, output: String) -> bool:
	var board = scene._battlefield
	var sniper: Dictionary = scene.player_units[1]
	var trigger: Vector2i = enemy.position
	var approach: Array[Vector2i] = board.reachable_cells(trigger, 1)
	approach.erase(sniper.position)
	assert(not approach.is_empty())
	enemy.merge({"position": approach[0], "hp": 1, "visual_asset": "enemy_grunt"}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._on_unit_clicked(1, false)
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p1")
	var token = scene._unit_tokens.e0
	var model: Node3D = board._actor_models.e0.model
	var animation := model.get_meta("animation_player") as AnimationPlayer
	assert(board._actor_scenes.get("individual/enemy_grunt") != null)
	scene._execute_action("Overwatch")
	assert(1 in scene.overwatch_indices)
	enemy.position = trigger
	var route: Array[Vector2i] = [approach[0], trigger]
	scene._visual_move_token("e0", route, enemy)
	var endpoint: Vector2 = board.cell_to_world(trigger)
	assert(token.is_moving() and not token.position.is_equal_approx(endpoint))
	seed(1)
	scene._trigger_overwatch(0)
	assert(enemy.hp == 0 and not token.is_moving() and token.position.is_equal_approx(endpoint))
	assert(scene.overwatch_indices.is_empty())
	board.sync_environment_actors(scene._unit_tokens, "p1")
	var position_at_death := model.position
	assert("death" in animation.current_animation.to_lower())
	await create_timer(0.35).timeout
	await RenderingServer.frame_post_draw
	assert(model.position.is_equal_approx(position_at_death))
	assert(root.get_texture().get_image().save_png(output.path_join("overwatch-death.png")) == OK)
	print("NATIVE_LETHAL_OVERWATCH_PASS cell=", trigger, " clip=", animation.current_animation)
	return true
