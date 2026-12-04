extends SceneTree

const ACTORS := {
	"heavy": "enemy_giant_robot_13_salvage_warbot",
	"sniper": "enemy_sniper",
	"psi": "enemy_psi",
}

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() >= 3 and args.size() <= 4
		and args[2] in ["--reduced-motion", "--long-range", "--mixed-lethal", "--final", "--last-ap", "--natural-handoff"]),
		"Expected catalogue, evidence directory and optional scenario")
	var robot := args[3] if args.size() == 4 else "robot_combat"
	var robot_names := {"robot_combat": "Combat Robot", "robot_k9_breacher": "K-9 Breacher",
		"robot_titan_combat": "Titan Combat Robot",
		"robot_recruit_assault": "Bastion", "robot_recruit_sentinel": "Sentinel"}
	assert(robot_names.has(robot))
	var reduced_motion := "--reduced-motion" in args
	var natural_handoff := "--natural-handoff" in args
	var last_ap := "--last-ap" in args or natural_handoff
	var long_range := "--long-range" in args or last_ap
	var mixed_lethal := "--mixed-lethal" in args
	var final := "--final" in args
	var catalogue := args[0]
	var output := args[1]
	root.size = Vector2i(1920, 1080)
	const MAP := "wasteland_outdoor_11_convoy_crossing"
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": reduced_motion},
		"map": {"path": "assets/maps/%s.png" % MAP, "environment": "wasteland",
			"model_3d": catalogue.path_join("maps_3d/%s.glb" % MAP)},
		"mission": {"title": "Multi-target impact", "starting_enemy_count": 3, "risk_level": 3,
			"objective_type": "eliminate"},
		"support_assets": [{"id": robot, "name": robot_names[robot], "asset_type": "combat_robot", "hp": 200, "max_hp": 200, "action_points": 4, "visual_asset": robot}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model())
	board._actor_root = catalogue.path_join("actors_3d")
	board._actor_scenes.clear()
	var candidate_root := OS.get_environment("CYBERCITY_TEST_SALVO_ROOT")
	if not candidate_root.is_empty():
		board._actor_root = candidate_root
		assert(board._load_actor_scene("individual/" + robot) != null)
		board._actor_root = catalogue.path_join("actors_3d")
	var origin: Vector2i = scene.player_units[0].position
	var enemies: Array[Dictionary] = []
	var roles := ACTORS.keys()
	var search: Array = board.reachable_cells(origin, 24 if long_range else 6)
	for cell: Vector2i in search:
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		var valid_distance := distance >= 11 and distance <= 15 if long_range else distance >= 2 and distance <= 4
		if natural_handoff:
			valid_distance = distance >= 14 and distance <= 15
		if not valid_distance or not board.has_los(origin, cell, []):
			continue
		if long_range and not enemies.is_empty():
			var first: Vector2i = enemies[0].position
			if absi(first.x - cell.x) + absi(first.y - cell.y) > 2:
				continue
		var role: String = roles[enemies.size()]
		var unit: Dictionary = scene.enemy_units[0].duplicate(true)
		unit.merge({"position": cell, "enemy_subtype": role, "enemy_theme": "", "visual_asset": ACTORS[role]}, true)
		if final or (mixed_lethal and enemies.size() == 1):
			unit.hp = 1
		enemies.append(unit)
		if enemies.size() == roles.size():
			break
	assert(enemies.size() == roles.size())
	scene.enemy_units.assign(enemies)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	for index in roles.size():
		assert(board._actor_scenes.get("individual/" + ACTORS[roles[index]]) != null)
	var target := Vector2i(-1, -1)
	for cell: Vector2i in search:
		if long_range and absi(cell.x - origin.x) + absi(cell.y - origin.y) < (14 if natural_handoff else 10):
			continue
		if mixed_lethal and enemies.any(func(unit: Dictionary): return unit.position == cell):
			continue
		if scene._player_visible_cells.has(cell) and enemies.all(func(unit: Dictionary):
			return absi(cell.x - unit.position.x) + absi(cell.y - unit.position.y) <= 2):
			target = cell
			break
	assert(target.x >= 0)
	if long_range:
		scene._camera.position = (board.cell_to_world(origin) + board.cell_to_world(target)) * 0.5
		scene._camera.force_update_scroll()
	var hp_before: Array = enemies.map(func(unit: Dictionary): return unit.hp)
	if last_ap:
		scene.player_units[0].ap = scene._action_ap_cost("Missile Salvo")
	var ap_before: int = scene.player_units[0].ap
	scene._on_action_pressed("Missile Salvo")
	scene._visual_unit_hovered(0, true)
	if mixed_lethal:
		var pointer := InputEventMouseMotion.new()
		var picked_enemy := false
		await process_frame
		for index in enemies.size():
			var token: Node2D = scene._unit_tokens["e%d" % index]
			var feet := token.get_global_transform_with_canvas().origin
			for offset in range(0, 900):
				var point := feet + Vector2((offset % 30 - 15) * 2, -(offset / 30) * 3)
				var world := root.get_canvas_transform().affine_inverse() * point
				if board.world_to_cell(world) != enemies[index].position and scene._pick_map_unit(point) == token:
					pointer.position = point
					scene._input(pointer)
					assert(board.blast_preview_center == enemies[index].position)
					picked_enemy = true
					break
			if picked_enemy:
				break
		assert(picked_enemy, "The fixture must exercise a model silhouette over a different ground tile")
		pointer.position = Vector2(500, 1040)
		scene._input(pointer)
		assert(board.blast_preview_label.is_empty(), "The HUD clears the pointer forecast")
	var preview_loss := 0
	for unit in enemies:
		var offset: Vector2i = unit.position - target
		preview_loss += mini(unit.hp, scene._action_damage("Missile Salvo") - absi(offset.x) - absi(offset.y))
	scene._visual_cell_hovered(target)
	assert(board.blast_visible_targets.size() == enemies.size())
	var preview := "%d AP  /  3 VISIBLE  /  −%d HP" % [scene._action_ap_cost("Missile Salvo"), preview_loss]
	if final or mixed_lethal:
		preview += "  /  KOs: %d" % (3 if final else 1)
	assert(board.blast_preview_label == preview)
	scene.player_units[0].ap = 0
	scene._sync_display()
	scene._visual_cell_hovered(target)
	assert(board.blast_preview_cells.is_empty() and board.blast_visible_targets.is_empty())
	assert(board.blast_preview_label == "NEEDS 2 AP")
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("salvo-blocked.png")) == OK)
	scene.player_units[0].ap = ap_before
	scene._sync_display()
	scene._visual_cell_hovered(target)
	assert(board.blast_preview_label == preview)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("salvo-preview.png")) == OK)
	scene._visual_cell_hovered(Vector2i(-1, -1))
	assert(board.blast_preview_label.is_empty())
	scene._visual_cell_hovered(target)
	if mixed_lethal:
		scene.objective.merge({"cell": target, "needs_marker": true, "interactive": true,
			"progress_needed": 2, "interact_range": (target - origin).abs().x + (target - origin).abs().y}, true)
		var before_progress: int = scene.objective_progress
		scene._on_cell_clicked(target)
		assert(scene.objective_progress == before_progress)
	else:
		scene._apply_missile_salvo(target)
	assert(board.blast_preview_label.is_empty())
	assert(not scene.battle_ended and (scene.turn_side == "ended") == final)
	if last_ap:
		assert(scene.turn_side == "enemy")
	if last_ap and not natural_handoff:
		# Expire the phase timer while the projectile is still in flight.
		scene.enemy_turn_timer = 0.0
		scene._process(0.0)
		assert(not scene._enemy_handoff_pending and scene.turn_number == 1)
		# Leave the frame sampler time to verify the impact before allowing AI.
		scene.enemy_turn_timer = 10.0
	assert(scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "salvo_rocket") == not reduced_motion)
	assert(scene._visual_fx.effects.any(func(effect: Dictionary):
		return effect.kind == "explosion" and (effect.age < 0) == not reduced_motion))
	var actual_hp_loss := 0
	for index in enemies.size():
		assert(enemies[index].hp < hp_before[index])
		actual_hp_loss += int(hp_before[index]) - int(enemies[index].hp)
		var token = scene._unit_tokens["e%d" % index]
		assert(not is_instance_valid(token._feedback_label))
		assert(token._pending_hits == (1 if reduced_motion else 0))
		assert(token.displayed_hp() == (enemies[index].hp if reduced_motion else hp_before[index]))
		assert(not token._death and token.visible)
	assert(actual_hp_loss == preview_loss)
	if not final and not last_ap:
		assert(scene._hud._displayed_target_hp() == (enemies[0].hp if reduced_motion else hp_before[0]))
	var flight_time := 0.0
	var launcher: Node3D = board._actor_models.p0.model
	var muzzle_socket := launcher.find_child("WeaponMuzzle", true, false) as Node3D
	if not candidate_root.is_empty():
		assert(muzzle_socket != null, "Candidate launcher must export the measured muzzle")
	for effect: Dictionary in scene._visual_fx.effects:
		if effect.kind == "salvo_rocket":
			flight_time = effect.life
			if muzzle_socket != null:
				var launch: Vector2 = board.weapon_muzzle_position("p0", scene._unit_tokens, 0.0)
				assert(launch.is_finite() and launch.distance_to(effect.from) < 0.5)
				print("SALVO_MUZZLE ", launch)
	assert(flight_time >= 0.35 if long_range else is_equal_approx(flight_time, 0.0 if reduced_motion else 0.24))
	if natural_handoff:
		assert(flight_time > scene.enemy_turn_duration)
		var started := Time.get_ticks_msec()
		var waited_after_timer := false
		while scene.turn_number == 1 and not scene._enemy_handoff_pending and not scene.battle_ended:
			waited_after_timer = waited_after_timer or (
				scene.enemy_turn_timer <= 0.0 and scene._pending_player_impacts > 0)
			if Time.get_ticks_msec() - started > 3000:
				push_error("Enemy turn did not resume after the last player impact")
				quit(1)
				return
			await process_frame
		assert(waited_after_timer and scene._pending_player_impacts == 0)
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("enemy-resumed.png")) == OK)
		print("NATIVE_SALVO_HANDOFF_PASS flight=", flight_time)
		quit()
		return
	var player: AnimationPlayer = launcher.get_meta("animation_player")
	assert(launcher.get_meta("catalogue_model_key") == "individual/" + robot)
	if robot in ["robot_k9_breacher", "robot_titan_combat"]:
		assert(player.has_animation("MissileSalvo"))
	var expected_clip := "MissileSalvo" if player.has_animation("MissileSalvo") else "Shoot"
	if not reduced_motion:
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("launch.png")) == OK)
		await create_timer(flight_time * 0.5).timeout
		await RenderingServer.frame_post_draw
		assert(player.current_animation == expected_clip)
		assert(root.get_texture().get_image().save_png(output.path_join("flight.png")) == OK)
		if long_range:
			var camera: Camera2D = scene._camera
			var overview_position := camera.position
			var overview_zoom := camera.zoom
			camera.position = board.cell_to_world(origin) - Vector2(0, 30)
			camera.zoom = Vector2.ONE * scene._close_zoom()
			camera.force_update_scroll()
			await RenderingServer.frame_post_draw
			assert(player.current_animation == expected_clip)
			assert(root.get_texture().get_image().save_png(output.path_join("launcher-close.png")) == OK)
			camera.zoom = overview_zoom
			camera.position = overview_position
			camera.force_update_scroll()
		await create_timer(flight_time * 0.5 + 0.04).timeout
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	if reduced_motion:
		assert(player.current_animation == expected_clip)
	assert(board._actor_scenes.get("individual/" + robot) != null)
	var bounds: Array[Rect2] = []
	for i in enemies.size():
		var lethal := final or (mixed_lethal and i == 1)
		assert(enemies[i].hp < hp_before[i] and (enemies[i].hp == 0) == lethal)
		var token = scene._unit_tokens["e%d" % i]
		var label: Label = token._feedback_label
		assert(token.displayed_hp() == enemies[i].hp and token._death == lethal)
		assert(is_instance_valid(label) and label.is_visible_in_tree())
		assert(label.text == "-%d" % (hp_before[i] - enemies[i].hp))
		var rect := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.get_combined_minimum_size())
		assert(not bounds.any(func(other: Rect2): return other.intersects(rect)))
		bounds.append(rect)
	assert(scene.player_units[0].ap == ap_before - scene._action_ap_cost("Missile Salvo"))
	if not final and not last_ap:
		assert(scene._hud._displayed_target_hp() == enemies[0].hp)
	if last_ap:
		assert(scene._pending_player_impacts == 0)
	assert(root.get_texture().get_image().save_png(output.path_join("salvo.png")) == OK)
	if final:
		await create_timer(0.35).timeout
		await process_frame
		assert(scene.battle_ended and scene._results.visible)
	print("NATIVE_ROBOT_SALVO_PASS flight=", flight_time, " ", bounds)
	quit()

