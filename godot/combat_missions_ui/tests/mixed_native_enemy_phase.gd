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
	assert(args.size() >= 2 and args.size() <= 7,
		"Expected catalogue, evidence directory, optional defender ID, enemy PSI ID, faction, mission ID and map ID")
	var catalogue := args[0]
	var output := args[1]
	var defender_id := args[2] if args.size() >= 3 else ""
	var actors := ACTORS.duplicate()
	if args.size() >= 4:
		actors["psi"] = args[3]
	var solo_psi := args.size() >= 5 and args[4] == "--solo-psi"
	var solo_scavenger := args.size() >= 5 and args[4] == "--solo-scavenger"
	var solo_heavy := solo_scavenger or (args.size() >= 5 and args[4] == "--solo-heavy")
	var solo := solo_psi or solo_heavy
	var generated := args.size() >= 5 and not solo
	if solo_psi:
		actors = {"psi": actors.psi}
	elif solo_heavy:
		actors = {"heavy": "enemy_mutant_16_gasmask_scavenger" if solo_scavenger else "enemy_raider_heavy"}
	var legacy_mutants := generated and args[4] == "mutant" and OS.has_environment("CYBERCITY_TEST_LEGACY_MUTANTS")
	if generated and args[4] == "raider":
		actors.erase("heavy")
		actors["elite"] = "enemy_raider_13_nailgunner"
		actors["commander"] = "enemy_raider_16_harpoon_gunner"
	var mission := {"title": "Mixed enemy phase", "starting_enemy_count": 3, "risk_level": 3}
	if generated:
		var mission_id := args[5] if args.size() >= 6 else "native_psi_%s" % args[4]
		mission.merge({"id": mission_id, "enemy_theme": args[4],
			"risk_level": 7, "starting_enemy_count": 6}, true)
	root.size = Vector2i(1920, 1080)
	var map_id := args[6] if args.size() == 7 else ("city_interior_server_room" if solo
		else "wasteland_outdoor_11_convoy_crossing")
	var robot_names := {"robot_k9_breacher": "K-9 Breacher", "robot_titan_combat": "Titan Combat Robot"}
	var robot_actions := {
		"robot_k9_breacher": ["Move", "Defend", "Shock Burst", "Grenade", "Missile Salvo"],
		"robot_titan_combat": ["Move", "Defend", "Rail Shot", "Fire Spray", "Missile Salvo"],
	}
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": false},
		"map": {"path": "assets/maps/%s.png" % map_id, "environment": "wasteland",
			"model_3d": catalogue.path_join("maps_3d/%s.glb" % map_id)},
		"mission": mission,
		"squad": [{"name": robot_names.get(defender_id, "Rook"),
			"role": "robot" if defender_id.begins_with("robot_") else "samurai",
			"available_actions": robot_actions.get(defender_id, []),
			"hp": 200, "max_hp": 200, "visual_asset": defender_id}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	if generated:
		seed(42)
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	var strict_3d := OS.has_environment("CYBERCITY_TEST_REQUIRE_FULL_3D")
	if strict_3d and not board.has_environment_model():
		push_error("Expected a native 3D map for %s" % map_id)
		quit(1)
		return
	assert(board.has_environment_model())
	assert(board._actor_root == catalogue.path_join("actors_3d"))
	if strict_3d and not verify_native_actors(scene, board):
		return
	if generated:
		board.sync_environment_actors(scene._unit_tokens, "p0")
		var hidden_count := 0
		for index in scene.enemy_units.size():
			if not scene._is_enemy_visible_to_player(index):
				var entry: Dictionary = board._actor_models.get("e%d" % index, {})
				var hidden_model := entry.get("model") as Node3D
				assert(hidden_model != null and not hidden_model.visible)
				hidden_count += 1
		assert(hidden_count > 0, "The fixture must exercise the hidden-enemy path")
		print("NATIVE_HIDDEN_ACTORS_PASS ", hidden_count)
	var origin: Vector2i = scene.player_units[0].position
	var enemies: Array[Dictionary] = []
	var roles := actors.keys()
	var uses_default_map := map_id == "wasteland_outdoor_11_convoy_crossing"
	var spread := uses_default_map and OS.has_environment("CYBERCITY_TEST_SPREAD_CONVOY")
	var staging_cells: Array[Vector2i] = board.reachable_cells(origin, 6)
	if not uses_default_map:
		# Find a room with four clear lanes at equal range before placing the actors.
		for room: Vector2i in board.reachable_cells(origin, 12):
			var room_cells: Array[Vector2i] = board.reachable_cells(room, 4)
			var lanes := room_cells.filter(func(cell: Vector2i) -> bool:
				var offset := cell - room
				return absi(offset.x) + absi(offset.y) == 3 and board.has_los(room, cell, []))
			if lanes.size() >= roles.size():
				origin = room
				scene.player_units[0].position = room
				staging_cells = lanes
				break
	var generated_by_role := {}
	if generated:
		for unit: Dictionary in scene.enemy_units:
			if unit.enemy_subtype in roles:
				generated_by_role[unit.enemy_subtype] = unit
		assert(generated_by_role.has_all(roles))
		assert(generated_by_role.psi.get("visual_asset", "") == actors.psi, str(generated_by_role.psi))
		print("GENERATED_FACTION_PSI ", args[4], " ", generated_by_role.psi.visual_asset)
		if args[4] == "mutant":
			assert(generated_by_role.sniper.get("visual_asset", "") == "enemy_mutant_16_gasmask_scavenger")
		if args[4] == "raider":
			assert(generated_by_role.elite.get("visual_asset", "") == actors.elite)
	for cell: Vector2i in staging_cells:
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		if distance < 2 or distance > 4 or not board.has_los(origin, cell, []):
			continue
		if spread and enemies.any(func(enemy: Dictionary) -> bool:
			var offset: Vector2i = cell - enemy.position
			return absi(offset.x) + absi(offset.y) < 3):
			continue
		var role: String = roles[enemies.size()]
		var unit: Dictionary = generated_by_role[role].duplicate(true) if generated else scene.enemy_units[0].duplicate(true)
		unit.position = cell
		if legacy_mutants and role in ["sniper", "psi"]:
			unit.erase("visual_asset")
		if not generated:
			unit.merge({"enemy_subtype": role, "enemy_theme": "", "visual_asset": actors[role]}, true)
		enemies.append(unit)
		if enemies.size() == roles.size():
			break
	assert(enemies.size() == roles.size())
	if spread:
		print("CONVOY_SPREAD ", origin, " ", enemies.map(func(enemy: Dictionary): return enemy.position))
	scene.enemy_units.assign(enemies)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	if strict_3d and not verify_native_actors(scene, board):
		return
	for index in roles.size():
		var key := "e%d" % index
		var model: Node3D = board._actor_models[key].model
		var id := str(model.get_meta("catalogue_model_key")).trim_prefix("individual/")
		assert(not id.is_empty() and board._actor_scenes.get("individual/" + id) != null)
		var declared_id := str(enemies[index].get("visual_asset", ""))
		if strict_3d and not declared_id.is_empty() and id != declared_id:
			push_error("Expected %s for %s, loaded %s" % [declared_id, key, id])
			quit(1)
			return
		if solo_psi:
			assert(id == actors.psi, "Expected the exact PSI model")
		assert(not scene._unit_tokens[key].model_body_visible)
		if legacy_mutants and roles[index] in ["sniper", "psi"]:
			var expected: String = actors.psi if roles[index] == "psi" else "enemy_mutant_16_gasmask_scavenger"
			assert(id == expected, "Legacy mutant must load its specialist native model")
			print("NATIVE_LEGACY_MUTANT ", roles[index], " ", id)
		if roles[index] == "commander":
			assert(id == actors.commander, "Raider commander must load its faction model")
	if not defender_id.is_empty() and not solo:
		if strict_3d and board._actor_models.p0.model.get_meta("catalogue_model_key") != "individual/" + defender_id:
			push_error("Expected the requested defender model: " + defender_id)
			quit(1)
			return
		if not await verify_defend(scene, board, defender_id, output):
			quit(1)
			return
	if solo:
		scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(enemies[0].position), .5)
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		scene._camera.force_update_scroll()
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(str(roles[0]) + "-idle.png")) == OK)
	if generated:
		scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(enemies[1].position), 0.5)
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		scene._camera.force_update_scroll()
	seed(1)
	var turn: int = scene.turn_number
	scene._end_player_turn()
	var observed := {}
	while scene.turn_number == turn and scene.elapsed_time < 10:
		await process_frame
		for index in roles.size():
			var animation: AnimationPlayer = board._actor_models["e%d" % index].model.get_meta("animation_player")
			var expected := "PsiCast" if roles[index] == "psi" else "Shoot"
			if animation.current_animation == expected and not observed.has(roles[index]):
				if solo_heavy and OS.has_environment("CYBERCITY_TEST_RAIDER_RIFLE_MOUNT"):
					var model: Node3D = board._actor_models.e0.model
					var rifle_name := "EquipmentDrawn_ScavengerRifle" if solo_scavenger else "EquipmentDrawn_RaiderRifle"
					var rifle := model.find_child(rifle_name, true, false) as Node3D
					assert(rifle != null and rifle.is_visible_in_tree())
					var muzzle: Vector2 = board.weapon_muzzle_position("e0", scene._unit_tokens)
					assert(muzzle.is_finite() and scene._visual_fx.effects.any(func(effect: Dictionary):
						return effect.kind == "fire" and muzzle.distance_to(effect.from) < 0.5))
					var support := model.find_child("RifleSupportWrist", true, false) as Node3D
					if support != null:
						while animation.current_animation == "Shoot" and animation.current_animation_position < 0.22:
							await process_frame
						assert(animation.current_animation == "Shoot")
						var skeleton := model.find_children("*", "Skeleton3D", true, false)[0] as Skeleton3D
						var left := skeleton.find_bone("hand_l")
						assert(left >= 0)
						var wrist := skeleton.get_bone_global_pose(left).origin
						var gap := wrist.distance_to(skeleton.to_local(support.global_position))
						assert(gap < 0.03, "The left wrist must reach the rifle support at contact")
						print("RIFLE_SUPPORT_GAP ", gap)
				if generated and args[4] == "raider" and roles[index] in ["sniper", "elite", "commander"]:
					var key := "e%d" % index
					var muzzle: Vector2 = board.weapon_muzzle_position(key, scene._unit_tokens)
					assert(muzzle.is_finite(), "%s must expose an animated muzzle" % roles[index])
					var effect_kind := "harpoon" if roles[index] == "commander" else "fire"
					var fire_effects: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == effect_kind)
					assert(fire_effects.any(func(effect: Dictionary): return muzzle.distance_to(effect.from) < 0.5),
						"%s fire must start at its animated muzzle" % roles[index])
				if roles[index] == "psi":
					var expected_effects := ["hive_strike", "hive_fizzle"] if actors.psi == "enemy_mutant_19_hive_scarred" else ["psi_strike", "psi_fizzle"]
					var origins: Array = scene._visual_fx.effects.filter(
						func(effect: Dictionary): return effect.kind in expected_effects)
					assert(not origins.is_empty())
					var model: Node3D = board._actor_models["e%d" % index].model
					var bounds: AABB = model.get_meta("actor_bounds")
					var body_center: Vector2 = board.to_global(board._environment_point_to_world(
						model.to_global(bounds.get_center())))
					assert(origins.back().from.is_equal_approx(body_center))
				observed[roles[index]] = expected
				if solo:
					await create_timer(.11).timeout
				if uses_default_map and generated and args[4] == "raider" and roles[index] in ["sniper", "commander"]:
					await create_timer(0.10).timeout
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join(roles[index] + ".png")) == OK)
	var required := roles
	if generated and (args[4] != "raider" or not uses_default_map):
		required = ["psi", "sniper"]
		if args[4] == "raider":
			required.append("commander")
	assert(scene.turn_number == turn + 1 and observed.has_all(required),
		str(observed))
	if solo_heavy:
		assert(scene.player_units[0].hp < 200, "The Raider Heavy shot must resolve before returning control")
	if strict_3d and not verify_native_actors(scene, board):
		return
	print("MIXED_NATIVE_PHASE_PASS ", map_id, " ", observed, " HP=", scene.player_units[0].hp)
	quit(0)

func verify_native_actors(scene, board) -> bool:
	for key in scene._unit_tokens:
		var token = scene._unit_tokens[key]
		var entry: Dictionary = board._actor_models.get(key, {})
		if not is_instance_valid(entry.get("model")) or entry.get("token") != token or token.model_body_visible:
			push_error("Expected a native 3D actor for %s (%s)" % [key, token.unit_data.get("name", "")])
			quit(1)
			return false
	print("FULL_NATIVE_ACTORS_PASS ", scene._unit_tokens.size())
	return true

func verify_defend(scene, board, id: String, output: String) -> bool:
	assert(board._actor_scenes.get("individual/" + id) != null)
	var unit: Dictionary = scene.player_units[0]
	var animation: AnimationPlayer = board._actor_models.p0.model.get_meta("animation_player")
	if id.begins_with("robot_"):
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		scene._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("defend-idle.png")) == OK)
	var ap := int(unit.ap)
	var defense := int(unit.defense)
	scene._execute_action("Defend")
	await create_timer(0.35).timeout
	assert(int(unit.ap) == ap - 1 and int(unit.defense) == defense + 3)
	assert(animation.assigned_animation == "CoverStudy")
	var hp := int(unit.hp)
	# Use the actual attack resolver with a fixed roll below even the hit floor.
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	scene._enemy_attack(0, 0, "heavy")
	var impact_deadline := Time.get_ticks_msec() + 600
	while (int(unit.hp) == hp or animation.assigned_animation != "Hit") and Time.get_ticks_msec() < impact_deadline:
		await process_frame
	assert(int(unit.hp) < hp and animation.assigned_animation == "Hit")
	var impact: Array = []
	if id.begins_with("robot_"):
		while impact.is_empty() and Time.get_ticks_msec() < impact_deadline:
			impact = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == "impact_metal")
			if impact.is_empty():
				await process_frame
		assert(not impact.is_empty(), "Robot damage must produce a visible metallic impact")
		var center: Vector2 = board.actor_body_center("p0")
		assert(center.is_finite() and impact.back().to.distance_to(center) < 1.0,
			"Metallic hit must land on the rendered robot body")
	if not impact.is_empty():
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("defend-impact.png")) == OK)
	var deadline := Time.get_ticks_msec() + int(animation.get_animation("Hit").length * 1000.0) + 500
	while animation.assigned_animation != "CoverStudy" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(animation.assigned_animation == "CoverStudy" and 0 in scene.defend_indices)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("defend-resumed.png")) == OK)
	scene._execute_action("Defend")
	await process_frame
	await process_frame
	assert(animation.assigned_animation == "Idle" and int(unit.defense) == defense)
	assert(int(unit.ap) == ap - 1)
	print("NATIVE_DEFEND_CYCLE_PASS ", id)
	return true
