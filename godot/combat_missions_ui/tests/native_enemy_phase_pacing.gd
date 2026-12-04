extends SceneTree

const ACTORS := {
	"heavy": "enemy_giant_robot_13_salvage_warbot",
	"sniper": "enemy_sniper",
	"psi": "enemy_psi",
}
const ANIMAL_SCENARIOS := {
	"--six-leg-wolf": "enemy_mutant_animal_05_six_leg_wolf",
	"--bat-wing-dog": "enemy_mutant_animal_20_bat_wing_dog",
}
const STARVER_SCENARIOS := {
	"--long-claw": "enemy_starver_20_long_claw",
	"--tech-worker": "enemy_starver_14_tech_worker",
	"--corpse-soldier": "enemy_starver_19_corpse_soldier",
}

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and (ANIMAL_SCENARIOS.has(args[2]) or STARVER_SCENARIOS.has(args[2]) or args[2] in ["--reduced-motion", "--move-first", "--lethal", "--reaction-lethal", "--factory", "--squad", "--factory-squad", "--factory-dense", "--longshot", "--first-aid", "--cover-choice", "--rust-mangler", "--four-arm-brawler", "--rust-toxin", "--mixed-threats", "--crawler", "--thrower", "--thrower-reduced", "--bike-scout", "--robot-weapons", "--corporate-snipers", "--human-snipers", "--corporate-psi", "--corporate-psi-reduced", "--human-psi", "--armored-psi-approach", "--armored-snipers", "--novatek"]))
		or (args.size() == 4 and args[2] in ["--factory-dense", "--cover-choice", "--wall-choice", "--squad", "--first-aid", "--longshot", "--composition-rifle", "--composition-support", "--reaction-lethal", "--human-psi"] and args[3].is_valid_identifier()),
		"Expected catalogue, evidence directory and optional scenario")
	var reduced_motion := "--reduced-motion" in args or "--thrower-reduced" in args or "--corporate-psi-reduced" in args
	var catalogue := args[0]
	var output := args[1]
	root.size = Vector2i(1920, 1080)
	var dense := "--factory-dense" in args
	var cover_choice := "--cover-choice" in args
	var wall_choice := "--wall-choice" in args
	var armored_snipers := "--armored-snipers" in args
	var novatek := "--novatek" in args
	var composition_support := "--composition-support" in args
	var composition := composition_support or "--composition-rifle" in args
	var composition_hp_path := OS.get_environment("CYBERCITY_TEST_COMPOSITION_HP") if composition else ""
	var deployment_hp: Array = []
	if not composition_hp_path.is_empty():
		deployment_hp = JSON.parse_string(FileAccess.get_file_as_string(composition_hp_path))
		assert(deployment_hp.size() == 5 and deployment_hp.all(func(hp): return int(hp) > 1))
	var factory := "--factory" in args or "--factory-squad" in args or dense or armored_snipers
	var full_squad := "--squad" in args or "--factory-squad" in args or "--longshot" in args or "--first-aid" in args or "--reaction-lethal" in args or dense or cover_choice or wall_choice or novatek or composition
	var squad: Array[Dictionary] = []
	if full_squad:
		squad = [
			{"name": "Rook", "role": "samurai", "visual_asset": "agent_samurai"},
			{"name": "Longshot", "role": "sniper", "visual_asset": "agent_diverse_04_trench_sniper",
				"available_actions": ["Move", "Defend", "Precision Shot", "Pistol Shot"]},
			{"name": "Oracle", "role": "psi", "visual_asset": "agent_psi"},
			{"name": "Null", "role": "psi", "visual_asset": "agent_diverse_24_hooded_psion"},
		]
		for agent in squad:
			agent.merge({"hp": 200, "max_hp": 200})
	if "--longshot" in args and OS.has_environment("CYBERCITY_TEST_RAIL_SNIPER"):
		squad[1].merge({"name": "Rail Sniper", "visual_asset": "agent_diverse_11_rail_sniper"}, true)
	if cover_choice or wall_choice:
		squad[2].merge({"aim": 5, "psi": 5, "available_actions": ["Move", "Defend", "Rifle Burst", "Mind Spike", "Psi Focus"]}, true)
	if "--first-aid" in args:
		squad[0].merge({"name": "Street Medic", "visual_asset": "agent_diverse_06_street_medic",
			"available_actions": ["Move", "Defend", "First Aid"]}, true)
	if composition:
		squad[0]["available_actions"] = ["Move", "Defend", "First Aid" if composition_support else "Rifle Burst"]
		if composition_support:
			squad[0].merge({"name": "Street Medic", "visual_asset": "agent_diverse_06_street_medic"}, true)
		if not deployment_hp.is_empty():
			for index in squad.size():
				squad[index].merge({"hp": int(deployment_hp[index]), "max_hp": int(deployment_hp[index])}, true)
	var map_id := "city_industrial_factory_floor" if factory else "wasteland_outdoor_11_convoy_crossing"
	var alternate_map := args.size() == 4
	if alternate_map:
		map_id = args[3]
	if cover_choice and not alternate_map:
		map_id = "city_district_civic_center"
	var map_model := OS.get_environment("CYBERCITY_TEST_MAP_MODEL")
	if map_model.is_empty():
		var index_path := catalogue.path_join("maps_3d.json")
		var index: Variant = JSON.parse_string(FileAccess.get_file_as_string(index_path)) \
			if FileAccess.file_exists(index_path) else {}
		var relative_model := str(index.get(map_id, "maps_3d/%s.glb" % map_id)) \
			if index is Dictionary else "maps_3d/%s.glb" % map_id
		map_model = catalogue.path_join(relative_model)
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": reduced_motion},
		"map": {"path": "assets/maps/%s.png" % map_id, "environment": "wasteland" if map_id.begins_with("wasteland_") else "city",
			"model_3d": map_model},
		"mission": {"title": "Mixed enemy phase", "starting_enemy_count": 3, "risk_level": 3,
			"tactical_profile": {"command_radius_cells": 6} if cover_choice else {}},
		"squad": squad,
		"support_assets": [{"id": "phantom", "name": "Phantom", "asset_type": "support_robot",
			"hp": 200 if deployment_hp.is_empty() else int(deployment_hp[4]),
			"max_hp": 200 if deployment_hp.is_empty() else int(deployment_hp[4]), "visual_asset": "robot_support"}],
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
	var origin: Vector2i = scene.player_units[0].position
	var occupied: Array[Vector2i] = []
	occupied.assign(scene.player_units.map(func(unit: Dictionary): return unit.position))
	if wall_choice:
		board.sync_environment_actors({}, "")
		quit(0 if await verify_wall_choice(scene, occupied, output) else 1)
		return
	if cover_choice:
		board.sync_environment_actors({}, "")
		quit(0 if await verify_cover_choice(scene, occupied, output) else 1)
		return
	if "--first-aid" in args:
		await verify_first_aid_target(scene, origin, occupied, output)
		quit()
		return
	if "--longshot" in args:
		await verify_longshot(scene, occupied, output)
		quit()
		return
	if "--reaction-lethal" in args:
		await verify_reaction_lethal(scene, origin, output)
		quit()
		return
	if args.size() == 3 and (ANIMAL_SCENARIOS.has(args[2]) or STARVER_SCENARIOS.has(args[2]) or args[2] in ["--rust-mangler", "--four-arm-brawler", "--rust-toxin", "--mixed-threats", "--crawler", "--thrower", "--thrower-reduced", "--bike-scout"]):
		quit(0 if await verify_enemy_variant(scene, origin, output, args[2]) else 1)
		return
	var enemies: Array[Dictionary] = []
	var robot_weapons := "--robot-weapons" in args
	var corporate_snipers := "--corporate-snipers" in args or armored_snipers
	var human_snipers := "--human-snipers" in args
	var armored_psi_approach := "--armored-psi-approach" in args
	var human_psi := "--human-psi" in args
	var corporate_psi := "--corporate-psi" in args or "--corporate-psi-reduced" in args or armored_psi_approach or human_psi
	var specialist_role := "psi" if corporate_psi else "sniper"
	var specialist_themes := ["corp_37_power_armor", "corp_samurai_power_armor"] if armored_snipers else ["corp_37_robot", "corp_samurai_robot"]
	if human_psi or human_snipers:
		specialist_themes = ["corp_37", "corp_samurai"]
	elif armored_psi_approach:
		specialist_themes = ["corp_37_power_armor", "corp_samurai_power_armor"]
	elif corporate_psi:
		specialist_themes.append_array(["corp_37_power_armor", "corp_samurai_power_armor"])
	var specialists := corporate_snipers or corporate_psi or human_snipers
	var actors := ACTORS if not robot_weapons else {
		"heavy": "enemy_giant_robot_03_missile_artillery",
		"sniper": "enemy_giant_robot_05_railgun_sniper",
	}
	if novatek:
		actors = {}
		for role: String in ["grunt", "heavy", "sniper", "elite", "psi", "commander"]:
			actors[role] = "enemy_novatek_hybrid_" + role
	var roles := actors.keys()
	var enemy_count := specialist_themes.size() if specialists else 9 if dense else roles.size()
	# The clinic's deployment corridor has fewer than three free sightlines
	# within four cells. Keep all three roles and use the longer hallway.
	var medbay := full_squad and map_id == "wasteland_inner_11_emergency_medbay"
	var clinic := full_squad and map_id in ["wasteland_inner_03_ruined_clinic", "wasteland_inner_08_ruined_clinic"]
	var max_distance := 9 if dense or novatek or clinic else 4
	var enemy_cells := visible_enemy_cells(board, origin, occupied, max_distance)
	if medbay and enemy_cells.size() < enemy_count:
		# Stage the isolated engagement in the entry corridor, on a legal
		# cell that Rook can reach without going through another unit.
		var deployment := origin
		for cell: Vector2i in board.reachable_cells(deployment, 9, occupied):
			var sightlines := visible_enemy_cells(board, cell, occupied, 9)
			if sightlines.size() >= enemy_count:
				origin = cell
				enemy_cells = sightlines
				scene.player_units[0]["position"] = origin
				occupied[0] = origin
				print("MEDBAY_ENGAGEMENT_CELL ", deployment, " -> ", origin)
				break
	for cell: Vector2i in enemy_cells:
		var role: String = roles[enemies.size() % roles.size()]
		var unit: Dictionary = scene.enemy_units[0].duplicate(true)
		if specialists:
			unit.merge({"position": cell, "enemy_subtype": specialist_role, "enemy_theme": specialist_themes[enemies.size()], "visual_asset": ""}, true)
		else:
			unit.merge({"position": cell, "enemy_subtype": role, "enemy_theme": "novatek_hybrid" if novatek else "", "visual_asset": actors[role]}, true)
			if novatek:
				unit["name"] = "Novatek " + role.capitalize()
		enemies.append(unit)
		if enemies.size() == enemy_count:
			break
	if enemies.size() != enemy_count:
		push_error("%s: placed %d of %d enemies with a line of sight from %s" % [map_id, enemies.size(), enemy_count, origin])
		quit(1)
		return
	scene.enemy_units.assign(enemies)
	if specialists:
		# A regular mission preloads one faction; this fixture stages two.
		for theme in specialist_themes:
			scene.unit_textures["enemy_%s_%s" % [theme, specialist_role]] = scene.unit_textures["enemy_" + specialist_role]
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	if full_squad:
		for agent: Dictionary in squad:
			assert(board._actor_scenes.get("individual/" + str(agent.visual_asset)) != null)
		assert(board._actor_scenes.get("individual/robot_support") != null)
	if specialists:
		for index in specialist_themes.size():
			var model: Node3D = board._actor_models["e%d" % index].model
			assert(model.get_meta("catalogue_model_key") == "individual/enemy_%s_%s" % [specialist_themes[index], specialist_role])
	else:
		for index in roles.size():
			assert(board._actor_scenes.get("individual/" + actors[roles[index]]) != null)
	if novatek or specialists:
		var previous_position: Vector2 = scene._camera.position
		var previous_zoom: Vector2 = scene._camera.zoom
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		for index in scene.enemy_units.size():
			var enemy: Dictionary = scene.enemy_units[index]
			var model: Node3D = board._actor_models["e%d" % index].model
			var art := str(enemy.visual_asset) if novatek else "enemy_%s_%s" % [specialist_themes[index], specialist_role]
			assert(model.visible and model.get_meta("catalogue_model_key") == "individual/" + art)
			scene._camera.position = board.cell_to_world(enemy.position) - Vector2(0, 60)
			scene._camera.force_update_scroll()
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(output.path_join((str(enemy.enemy_subtype) if novatek else art) + "-tactical.png")) == OK)
		scene._camera.position = previous_position
		scene._camera.zoom = previous_zoom
		scene._camera.force_update_scroll()
	var drone: Node3D = board._actor_models.p0.model
	var recipient = scene._unit_tokens.p0
	if armored_psi_approach:
		await verify_armored_psi_approach(scene, output)
		quit()
		return
	if corporate_psi and not reduced_motion:
		var travel: float = scene._visual_attack("e0", "p0", "PSI", "", Vector2.INF, false)
		var effect: Dictionary = scene._visual_fx.effects.back()
		assert(travel > 0.0 and effect.kind == "psi_fizzle")
		var target_center: Vector2 = board.actor_body_center("p0")
		assert(effect.to.is_equal_approx(effect.from.lerp(target_center, 0.72)))
		scene._visual_fx.effects.clear()
	assert(board._actor_scenes.get("individual/robot_support") != null)
	if "--lethal" in args:
		await verify_lethal(scene, output)
		quit()
		return
	if "--move-first" in args:
		await verify_move_first(scene, output)
		quit()
		return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if dense and not alternate_map:
		await verify_squad_approach(scene, output)
		measure_native_pointer_picks(scene)
	var native_viewport: SubViewport = board._environment_view
	var native_viewport_rid := native_viewport.get_viewport_rid()
	var audio_events: Array[String] = []
	var audio_listener := func(event: String): audio_events.append(event)
	if robot_weapons or corporate_snipers or human_snipers:
		scene.get_node("/root/CombatSignals").audio_event.connect(audio_listener)
	var capture_timing := OS.get_environment("CYBERCITY_TEST_PACE_CAPTURE") != "0"
	if composition:
		await compare_composition_action(scene, origin, occupied, composition_support, output)
		recipient = scene._unit_tokens.p0
		if not deployment_hp.is_empty():
			quit(0 if await finish_composition_encounter(scene, output, true) else 1)
			return
	var phase_report: Array[Dictionary] = []
	var medbay_cutaway: Array[Node3D] = []
	if medbay:
		for key: String in scene._unit_tokens:
			var token = scene._unit_tokens[key]
			var model: Node3D = board._actor_models.get(key, {}).get("model")
			assert(is_instance_valid(model) and not token.model_body_visible,
				"Expected a native mesh for %s" % key)
			assert(model.get_meta("catalogue_model_key", "") == "individual/" + str(token.unit_data.visual_asset))
			print("MEDBAY_NATIVE_ACTOR ", key, " ", model.get_meta("catalogue_model_key"))
		for entry: Dictionary in board._occluders:
			if not entry.group.visible:
				medbay_cutaway.append(entry.group)
		assert(not medbay_cutaway.is_empty(), "Expected an entrance wall cut away for the squad")
	var settle_ms := clampi(OS.get_environment("CYBERCITY_TEST_PACE_SETTLE_MS").to_int(), 0, 1000)
	if settle_ms > 0:
		await create_timer(settle_ms / 1000.0).timeout
		await RenderingServer.frame_post_draw
	for sample in 3:
		audio_events.clear()
		seed(1)
		var frames: Array[float] = []
		var captures: Array[Dictionary] = []
		var start := Time.get_ticks_usec()
		var last := start
		var dispatch := 0
		var intro_peak_ms := 0.0
		var first_frame_ms := 0.0
		var dispatch_frame_ms := 0.0
		var action_peak_ms := 0.0
		var observed_pending_hp := false
		var observed_cutaway_shot := false
		var observed_cutaway_impact := false
		var native_draw_calls := 0
		var native_primitives := 0
		var shadow_draw_calls := 0
		var robot_effects := {}
		var active_casts := {}
		var turn: int = scene.turn_number
		var phase_hp: Array = scene.player_units.map(func(unit: Dictionary): return unit.hp)
		var phase_visibility: Dictionary = scene._player_visible_cells.duplicate()
		scene._end_player_turn()
		var end_turn_cpu_ms := (Time.get_ticks_usec() - start) / 1000.0
		assert(scene._player_visible_cells == phase_visibility)
		assert(is_equal_approx(scene.enemy_turn_timer, 0.45))
		while scene.turn_number == turn and Time.get_ticks_usec() - start < 5000000:
			await RenderingServer.frame_post_draw
			if medbay and scene.turn_side == "enemy" and frames.size() == 2:
				var wall_reappeared := medbay_cutaway.any(func(wall: Node3D): return wall.visible)
				if sample == 0:
					captures.append(save_timed_capture(output.path_join("enemy-phase-cutaway.png")))
				if wall_reappeared:
					push_error("A foreground Medbay wall reappeared during the enemy phase")
					quit(1)
					return
			var now := Time.get_ticks_usec()
			var interval_ms := (now - last) / 1000.0
			if frames.is_empty():
				first_frame_ms = interval_ms
			frames.append(interval_ms)
			last = now
			native_draw_calls += RenderingServer.viewport_get_render_info(native_viewport_rid,
				RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
			native_primitives += RenderingServer.viewport_get_render_info(native_viewport_rid,
				RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME)
			shadow_draw_calls += RenderingServer.viewport_get_render_info(native_viewport_rid,
				RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
			if dispatch > 0:
				action_peak_ms = maxf(action_peak_ms, interval_ms)
			elif scene.enemy_turn_timer <= 0.0:
				dispatch = now
				dispatch_frame_ms = interval_ms
			else:
				intro_peak_ms = maxf(intro_peak_ms, interval_ms)
			if robot_weapons:
				for effect: Dictionary in scene._visual_fx.effects:
					if effect.kind == "impact_metal" and ("hit_metal" not in audio_events or effect.age < 0.04):
						continue
					if effect.kind in ["rail", "rocket", "impact_metal"] and not robot_effects.has(effect.kind):
						var bounds: AABB = drone.get_meta("actor_bounds")
						var expected: Vector2 = board.to_global(board._environment_point_to_world(
							drone.to_global(bounds.get_center())))
						assert(effect.to.is_equal_approx(expected), "The shot and impact meet on the native drone body")
						robot_effects[effect.kind] = true
						if sample == 0 and capture_timing:
							captures.append(save_timed_capture(output.path_join(effect.kind + "-shot.png")))
			if corporate_snipers:
				for effect: Dictionary in scene._visual_fx.effects:
					if effect.kind not in ["rail", "precision"] or robot_effects.has(effect.kind):
						continue
					var key := "e0" if effect.kind == "rail" else "e1"
					var muzzle: Vector2 = board.weapon_muzzle_position(key, scene._unit_tokens)
					assert(muzzle.is_finite() and muzzle.is_equal_approx(effect.from))
					assert(effect.to.is_equal_approx(board.actor_body_center("p0")))
					robot_effects[effect.kind] = true
					if sample == 0 and capture_timing:
						captures.append(save_timed_capture(output.path_join(effect.kind + "-shot.png")))
			if human_snipers:
				for effect: Dictionary in scene._visual_fx.effects:
					if effect.kind != "fire":
						continue
					for index in specialist_themes.size():
						var key := "e%d" % index
						if robot_effects.has(key):
							continue
						var muzzle: Vector2 = board.weapon_muzzle_position(key, scene._unit_tokens)
						if muzzle.is_finite() and muzzle.is_equal_approx(effect.from):
							assert(effect.to.is_equal_approx(board.actor_body_center("p0")))
							robot_effects[key] = true
							if sample == 0 and capture_timing:
								captures.append(save_timed_capture(output.path_join(key + "-human-sniper-shot.png")))
			if corporate_psi:
				for index in specialist_themes.size():
					var key := "e%d" % index
					var animation: AnimationPlayer = board.actor_animation_player(key)
					if animation.current_animation == "PsiCast":
						active_casts[key] = true
				if capture_timing and sample == 0 and active_casts.size() == specialist_themes.size() and not robot_effects.has("psi"):
					robot_effects["psi"] = true
					captures.append(save_timed_capture(output.path_join("psi-casts.png")))
			if recipient.pending_impact_damage > 0:
				if corporate_psi:
					assert(scene._visual_fx.effects.any(func(effect: Dictionary):
						return effect.kind == "psi_strike" and effect.to.is_equal_approx(board.actor_body_center("p0"))))
				var tactical_hp := int(scene.player_units[0].hp)
				var displayed_hp: int = scene._hud._displayed_player_hp(0)
				assert(displayed_hp == tactical_hp + recipient.pending_impact_damage)
				assert(displayed_hp == recipient.displayed_hp())
				observed_pending_hp = true
			if medbay and scene.turn_side == "enemy" and not observed_cutaway_impact:
				for effect: Dictionary in scene._visual_fx.effects:
					if not observed_cutaway_shot and effect.kind in preload("res://scripts/combat_visual_fx.gd").BALLISTIC_KINDS:
						assert(not medbay_cutaway.any(func(wall: Node3D): return wall.visible))
						observed_cutaway_shot = true
						if sample == 0 and capture_timing:
							captures.append(save_timed_capture(output.path_join("enemy-cutaway-shot.png")))
					if not observed_cutaway_impact and effect.kind in ["impact_metal", "impact_organic"]:
						assert(not medbay_cutaway.any(func(wall: Node3D): return wall.visible))
						observed_cutaway_impact = true
						if sample == 0 and capture_timing:
							captures.append(save_timed_capture(output.path_join("enemy-cutaway-impact.png")))
		assert(dispatch > start and scene.turn_number == turn + 1)
		if medbay and sample == 0:
			if not observed_cutaway_shot or not observed_cutaway_impact:
				push_error("Expected a visible shot and impact during the Medbay cutaway")
				quit(1)
				return
			print("NATIVE_MEDBAY_SHOT_CUTAWAY_PASS")
		if not full_squad:
			assert(scene.player_units[0].hp < 200)
			assert(observed_pending_hp == (not reduced_motion))
		for index in scene.player_units.size():
			var token = scene._unit_tokens["p%d" % index]
			assert(token.pending_impact_damage == 0)
			assert(token.displayed_hp() == scene.player_units[index].hp)
		assert(scene.player_units.map(func(unit: Dictionary): return unit.hp) != phase_hp)
		assert(scene._hud._displayed_player_hp(0) == scene.player_units[0].hp)
		if robot_weapons:
			assert(robot_effects.has("rail") and robot_effects.has("rocket") and robot_effects.has("impact_metal"),
				str(robot_effects))
			assert(audio_events.count("fire_laser") == 1 and audio_events.count("explosion_small") == 1,
				str(audio_events))
			assert("fire" not in audio_events and "fire_sniper" not in audio_events, str(audio_events))
			assert(audio_events.count("hit_metal") == 2 and "hit_organic" not in audio_events, str(audio_events))
		if corporate_snipers:
			assert(robot_effects.has("rail") and robot_effects.has("precision"), str(robot_effects))
			assert(audio_events.count("fire_laser") == 1 and audio_events.count("fire_sniper") == 1, str(audio_events))
		if human_snipers:
			if robot_effects.size() != specialist_themes.size() or audio_events.count("fire_sniper") != specialist_themes.size():
				push_error("Missing native human sniper muzzle or shot sound: %s %s" % [robot_effects, audio_events])
				quit(1)
				return
			print("HUMAN_SNIPER_PHASE ", sample, " rifle_origins=", robot_effects.keys())
		if corporate_psi:
			assert(active_casts.size() == specialist_themes.size(), str(active_casts))
		if human_psi:
			print("HUMAN_PSI_PHASE ", sample, " casters=", active_casts.keys(),
				" HP=", phase_hp[0], " -> ", scene.player_units[0].hp)
		frames.sort()
		phase_report.append({
			"phase_ms": (last-start)/1000.0, "dispatch_ms": (dispatch-start)/1000.0,
			"p95_frame_ms": frames[ceili(frames.size()*.95)-1],
			"p99_frame_ms": frames[ceili(frames.size()*.99)-1],
			"max_frame_ms": frames.back(), "frames": frames.size(),
			"capture_during_measurement": not captures.is_empty(), "captures": captures,
		})
		print("PHASE ", sample, " duration_ms=", (last-start)/1000.0,
			" dispatch_ms=", (dispatch-start)/1000.0,
			" presentation_ms=", (last-dispatch)/1000.0,
			" p95_frame_ms=", frames[ceili(frames.size()*.95)-1],
			" max_frame_ms=", frames.back(), " HP=", scene.player_units[0].hp)
		print("NATIVE_WORKLOAD frames=", frames.size(),
			" mean_visible_draw_calls=", float(native_draw_calls) / frames.size(),
			" mean_visible_primitives=", float(native_primitives) / frames.size(),
			" mean_shadow_draw_calls=", float(shadow_draw_calls) / frames.size())
		print("PHASE_FRAME_PEAKS end_turn_cpu_ms=", end_turn_cpu_ms, " first_frame_ms=", first_frame_ms,
			" intro_ms=", intro_peak_ms, " dispatch_ms=", dispatch_frame_ms, " actions_ms=", action_peak_ms)
	if robot_weapons or corporate_snipers or human_snipers:
		scene.get_node("/root/CombatSignals").audio_event.disconnect(audio_listener)
	if robot_weapons:
		print("NATIVE_ROBOT_WEAPONS_PASS")
	if full_squad:
		assert(root.get_texture().get_image().save_png(output.path_join("squad-after-phase.png")) == OK)
	if dense:
		if not await check_dense_feedback(scene, output):
			quit(1)
			return
	if composition:
		if not await finish_composition_encounter(scene, output):
			quit(1)
			return
	if novatek:
		for key: String in actors.values():
			assert(scene._load_tex("assets/units/%s_512.png" % key) != null)
			assert(scene._load_tex("assets/ui/portraits/%s_portrait.png" % key) != null)
		scene.active_player_index = 0
		scene._on_action_pressed("Rifle Burst")
		var target := -1
		for index in scene.enemy_units.size():
			if scene._is_enemy_visible_to_player(index):
				target = index
				break
		assert(target >= 0)
		scene.selected_target_index = target
		scene._sync_display()
		var visual_id: String = scene.enemy_units[target].visual_asset
		assert(scene._hud.target_info.get("portrait") == scene._load_tex("assets/ui/portraits/%s_portrait.png" % visual_id))
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("target-portrait.png")) == OK)
	var report := FileAccess.open(output.path_join("phase-report.json"), FileAccess.WRITE)
	report.store_string(JSON.stringify({"map": map_id, "allies": scene.player_units.size(),
		"enemies": enemy_count, "adapter": RenderingServer.get_video_adapter_name(),
		"renderer": RenderingServer.get_current_rendering_method(), "settle_ms": settle_ms,
		"samples": phase_report}, "  "))
	report.close()
	print("NATIVE_ENEMY_PHASE_PACING_PASS ", map_id, " with ", scene.player_units.size(),
		" allies and ", enemy_count, " enemies")
	quit()


func visible_enemy_cells(board, origin: Vector2i, occupied: Array, max_distance: int) -> Array[Vector2i]:
	var result: Array[Vector2i] = []
	for cell: Vector2i in board.reachable_cells(origin, max_distance + 2):
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		if distance >= 2 and distance <= max_distance and cell not in occupied and board.has_los(origin, cell, []):
			result.append(cell)
	return result


func check_dense_feedback(scene, output: String) -> bool:
	await create_timer(1.15).timeout
	var view := root.get_visible_rect()
	var bars: Array[Rect2] = []
	var recipients: Array[Node2D] = []
	for token in scene._unit_tokens.values():
		if not token.is_visible_in_tree() or token.unit_id >= 1000 or token.displayed_hp() <= 0:
			continue
		var bar: Rect2 = token.get_global_transform_with_canvas() * token._health_bar_rect()
		if view.encloses(bar):
			bars.append(bar)
			if token.is_enemy:
				recipients.append(token)
	if recipients.size() < 6:
		push_error("Dense feedback requires six visible hostile units")
		return false
	var labels: Array[Label] = []
	for token in recipients.slice(0, 6):
		var unit = token
		labels.append(unit._create_float_text("-6 / MISS ×2" if labels.size() % 2 == 0 else "-11", Color.SALMON))
	await RenderingServer.frame_post_draw
	if root.get_texture().get_image().save_png(output.path_join("dense-feedback.png")) != OK:
		push_error("Could not save the dense feedback capture")
		return false
	var label_bounds: Array[Rect2] = []
	var leaders: Array[Line2D] = []
	for label in labels:
		var bounds := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.get_combined_minimum_size())
		if not view.encloses(bounds) or bars.any(func(bar: Rect2): return bar.intersects(bounds)) \
				or label_bounds.any(func(rect: Rect2): return rect.intersects(bounds)):
			push_error("Impact text overlaps a bar, another label or the viewport edge: " + label.text)
			return false
		label_bounds.append(bounds)
		var leader := label.get_node_or_null("TargetLeader") as Line2D
		if leader != null:
			leaders.append(leader)
	if leaders.is_empty():
		push_error("Dense feedback did not exercise displaced impact markers")
		return false
	if not leaders.all(impact_leader_reaches_recipient):
		push_error("Impact marker does not reach the recipient's health bar")
		return false
	var angle: int = scene._battlefield.environment_quarter_turns
	var rotate := InputEventKey.new()
	rotate.pressed = true
	rotate.keycode = KEY_E
	scene._gui_input(rotate)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	var rotated: bool = scene._battlefield.environment_quarter_turns == posmod(angle + 1, 4)
	if not rotated or not leaders.all(impact_leader_reaches_recipient):
		push_error("Displaced impact markers lost their targets during camera rotation")
		return false
	bars.clear()
	for token in scene._unit_tokens.values():
		if token.is_visible_in_tree() and token.unit_id < 1000 and token.displayed_hp() > 0:
			bars.append(token.get_global_transform_with_canvas() * token._health_bar_rect())
	label_bounds.clear()
	for label in labels:
		var token = label.get_parent()
		var extent := label.get_combined_minimum_size() * label.scale
		if token._impact_needs_leader(label.position, extent, token._health_bar_rect(), label.scale.y):
			var leader := label.get_node_or_null("TargetLeader") as Line2D
			if not impact_leader_reaches_recipient(leader):
				push_error("A label displaced by rotation has no marker to its target: " + label.text)
				return false
		var bounds := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.get_combined_minimum_size())
		if not view.encloses(bounds) or bars.any(func(bar: Rect2): return bar.intersects(bounds)) or label_bounds.any(func(rect: Rect2): return rect.intersects(bounds)):
			push_error("Impact text overlaps after camera rotation: " + label.text)
			return false
		label_bounds.append(bounds)
	if root.get_texture().get_image().save_png(output.path_join("dense-feedback-rotated.png")) != OK:
		return false
	print("DENSE_IMPACT_TEXT_PASS ", labels.size(), " labels across ", bars.size(),
		" visible health bars, displaced labels with markers after rotation: ", leaders.size())
	return true

func impact_leader_reaches_recipient(leader: Line2D) -> bool:
	if not is_instance_valid(leader):
		return false
	var label := leader.get_parent() as Label
	var token = label.get_parent()
	var bar: Rect2 = token._health_bar_rect()
	var anchor := label.position + leader.points[1] * label.scale
	var pixel: Vector2 = token._screen_pixel()
	return absf(anchor.x - bar.get_center().x) < pixel.x * 0.1 and (
		minf(absf(anchor.y - bar.position.y), absf(anchor.y - bar.end.y)) < pixel.y * 0.1)


func compare_composition_action(scene, origin: Vector2i, occupied: Array, support: bool, output: String) -> void:
	var board = scene._battlefield
	var patient: Dictionary = scene.player_units[1]
	var wounded_hp := int(patient.max_hp) - 1
	var cell: Vector2i = patient.position
	for neighbor: Vector2i in board.reachable_cells(origin, 1):
		if neighbor != origin and neighbor not in occupied:
			cell = neighbor
			break
	assert(cell != patient.position, "Expected a legal adjacent position for the wounded ally")
	patient.merge({"position": cell, "hp": wounded_hp, "status_effects": ["bleeding"]}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._on_unit_clicked(0, false)
	var ap: int = scene.player_units[0].ap
	var target: Dictionary = scene.enemy_units[0]
	var enemy_hp: int = target.hp
	var action := "First Aid" if support else "Rifle Burst"
	scene._on_action_pressed(action)
	assert(scene.selected_action == action)
	seed(1)
	if support:
		assert(scene._hud.action_tooltips["First Aid"] == "1 AP · Longshot: +1 HP, stop bleeding")
		scene._on_cell_clicked(cell)
		assert(patient.hp == patient.max_hp and not "bleeding" in patient.status_effects and target.hp == enemy_hp)
		assert(scene._hud.action_tooltips["First Aid"].begins_with("No injured or bleeding ally"))
	else:
		scene._on_unit_clicked(0, true)
		assert(target.hp < enemy_hp and patient.hp == wounded_hp and "bleeding" in patient.status_effects)
	assert(scene.player_units[0].ap == ap - 1)
	await create_timer(0.35).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("composition-action.png")) == OK)
	print("NATIVE_COMPOSITION_ACTION_PASS ", action, " healed=", patient.hp - wounded_hp,
		" bleeding=", "bleeding" in patient.status_effects, " enemy_damage=", enemy_hp - target.hp)


func finish_composition_encounter(scene, output: String, allow_defeat := false) -> bool:
	var board = scene._battlefield
	var actions := ["Rifle Burst", "Precision Shot", "Mind Spike", "Mind Spike"]
	var start_turn: int = scene.turn_number
	var configured_seed := OS.get_environment("CYBERCITY_TEST_COMPOSITION_SEED")
	if not configured_seed.is_empty() and not configured_seed.is_valid_int():
		push_error("CYBERCITY_TEST_COMPOSITION_SEED must be an integer")
		return false
	var combat_seed := 23 if configured_seed.is_empty() else int(configured_seed)
	seed(combat_seed)
	for _round_index in 12:
		for index in actions.size():
			if scene.turn_side != "player" or scene.objective_completed:
				break
			var unit: Dictionary = scene.player_units[index]
			var action: String = actions[index]
			if unit.hp <= 0:
				continue
			if action not in unit.available_actions:
				if "First Aid" in unit.available_actions:
					for patient: Dictionary in scene.player_units:
						if patient == unit or patient.hp <= 0 or patient.hp >= patient.max_hp:
							continue
						var distance: Vector2i = patient.position - unit.position
						if absi(distance.x) + absi(distance.y) != 1:
							continue
						scene._on_unit_clicked(index, false)
						scene._on_action_pressed("First Aid")
						scene._on_cell_clicked(patient.position)
						await create_timer(0.35).timeout
						break
				continue
			var attacked := false
			for enemy_index in scene.enemy_units.size():
				var enemy: Dictionary = scene.enemy_units[enemy_index]
				if enemy.hp <= 0 or not scene._is_enemy_visible_to_player(enemy_index):
					continue
				if not board.has_los(unit.position, enemy.position, []):
					continue
				scene._on_unit_clicked(index, false)
				scene._on_action_pressed(action)
				var before: int = unit.ap
				scene._on_unit_clicked(enemy_index, true)
				if unit.ap < before:
					attacked = true
					await create_timer(0.55).timeout
					break
			if not attacked:
				await advance_composition_unit(scene, index, unit)
		if scene.turn_side == "ended" or scene.objective_completed:
			break
		if scene.turn_side == "player":
			scene._end_player_turn()
		var deadline := Time.get_ticks_msec() + 5000
		while scene.turn_side == "enemy" and Time.get_ticks_msec() < deadline:
			await process_frame
		if scene.turn_side == "enemy":
			push_error("Enemy phase did not finish during composition comparison")
			return false
		print("COMPOSITION_ROUND ", scene.turn_number, " allies=", scene.player_units.map(func(unit): return [unit.position, unit.hp]),
			" enemies=", scene.enemy_units.map(func(unit): return [unit.position, unit.hp]))
	# The final impact and death beat precede the result panel.
	var result_deadline := Time.get_ticks_msec() + 2000
	while (scene.turn_side == "ended" and not scene.objective_completed
			and scene._enemy_alive_count() == 0 and Time.get_ticks_msec() < result_deadline):
		await process_frame
	var victory: bool = scene.objective_completed and scene._enemy_alive_count() == 0
	var defeat: bool = scene.turn_side == "ended" and scene._player_alive_count() == 0
	if not victory and not (allow_defeat and defeat):
		push_error("Composition comparison did not eliminate the enemy squad")
		return false
	await create_timer(0.35).timeout
	await RenderingServer.frame_post_draw
	var outcome := "victory" if victory else "defeat"
	assert(root.get_texture().get_image().save_png(output.path_join("composition-" + outcome + ".png")) == OK)
	var squad: Array = scene.player_units.map(func(unit: Dictionary): return {
		"name": unit.name, "hp": unit.hp, "damage": unit.get("damage_dealt", 0), "healed": unit.get("ally_hp_restored", 0)})
	var result := {"seed": combat_seed, "turn": scene.turn_number, "comparison_start_turn": start_turn,
		"squad": squad, "outcome": outcome}
	var report := FileAccess.open(output.path_join("composition-result.json"), FileAccess.WRITE)
	report.store_string(JSON.stringify(result, "  "))
	report.close()
	print("NATIVE_COMPOSITION_VICTORY_PASS " if victory else "NATIVE_COMPOSITION_DEFEAT_PASS ", JSON.stringify(result))
	return true


func advance_composition_unit(scene, index: int, unit: Dictionary) -> void:
	var board = scene._battlefield
	var origin: Vector2i = unit.position
	var destination := origin
	var best := INF
	var threats: Array[Vector2i] = []
	for enemy_index in scene.enemy_units.size():
		var enemy: Dictionary = scene.enemy_units[enemy_index]
		if enemy.hp > 0:
			threats.append(enemy.position)
	for cell: Vector2i in board.reachable_cells(origin, mini(2, unit.ap), scene._player_known_occupied_cells()):
		for threat in threats:
			var score: float = Vector2(cell - threat).length() + (0.0 if board.has_los(cell, threat, []) else 20.0)
			if score < best:
				best = score
				destination = cell
	if destination != origin:
		scene._on_unit_clicked(index, false)
		scene._on_action_pressed("Move")
		scene._on_cell_clicked(destination, true)
		var deadline := Time.get_ticks_msec() + 2000
		while scene._unit_tokens["p%d" % index].is_moving() and Time.get_ticks_msec() < deadline:
			await process_frame


func save_timed_capture(path: String) -> Dictionary:
	var start := Time.get_ticks_usec()
	var image := root.get_texture().get_image()
	var readback := Time.get_ticks_usec()
	assert(image.save_png(path) == OK)
	var report := {"name": path.get_file(), "readback_ms": (readback - start) / 1000.0,
		"png_ms": (Time.get_ticks_usec() - readback) / 1000.0}
	print("PHASE_CAPTURE ", report)
	return report


func verify_wall_choice(scene, occupied: Array, output: String) -> bool:
	var board = scene._battlefield
	var oracle: Dictionary = scene.player_units[2]
	var allies: Array[Vector2i] = []
	allies.assign(occupied)
	allies.erase(oracle.position)
	var start := Vector2i(-1, -1)
	var target_cell := start
	var flank := start
	var flank_cost := 0
	for cell: Vector2i in board.reachable_cells(oracle.position, 25):
		if cell in allies:
			continue
		for end: Vector2i in board.reachable_cells(cell, 2, allies):
			if end == cell:
				continue
			for target: Vector2i in board.reachable_cells(end, 5, allies):
				if target in [end, cell] or board.has_los(cell, target, []) or not board.has_los(end, target, []):
					continue
				var blocked := allies.duplicate()
				blocked.append(target)
				var path: Array[Vector2i] = board.find_path(cell, end, blocked)
				if path.size() not in [2, 3]:
					continue
				start = cell
				target_cell = target
				flank = end
				flank_cost = path.size() - 1
				break
			if flank_cost > 0:
				break
		if flank_cost > 0:
			break
	if flank_cost == 0:
		push_error("Expected a wall-obstructed line of sight with a reachable flank")
		return false
	oracle.merge({"position": start, "ap": 4, "stress": 20}, true)
	scene.enemy_units.resize(1)
	var target: Dictionary = scene.enemy_units[0]
	target.merge({"position": target_cell, "hp": 100, "max_hp": 100, "visual_asset": "enemy_grunt"}, true)
	scene._spawn_all_tokens()
	scene._sync_display()
	scene._on_unit_clicked(2, false)
	for action in ["Rifle Burst", "Mind Spike"]:
		scene._attack_enemy(0, action)
		if oracle.ap != 4 or target.hp != 100:
			return false
	scene._on_action_pressed("Psi Focus")
	if oracle.ap != 3 or oracle.stress != 0:
		return false
	scene._on_action_pressed("Move")
	scene._camera.position = board.cell_to_world(flank)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	scene._visual_cell_hovered(flank)
	assert(board.path_cells.size() == flank_cost + 1)
	assert(board.path_cover_label.is_empty(), "An opaque wall does not count as low cover")
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("wall-flank-preview.png")) == OK)
	scene._on_cell_clicked(flank, true)
	if oracle.position != flank or oracle.ap != 3 - flank_cost or not scene._is_enemy_visible_to_player(0):
		return false
	await create_timer(.55).timeout
	await RenderingServer.frame_post_draw
	var actor: Node3D = board._actor_models.get("p2", {}).get("model")
	assert(is_instance_valid(actor) and actor.get_meta("catalogue_model_key") == "individual/agent_psi")
	scene._on_action_pressed("Mind Spike")
	scene._visual_unit_hovered(0, true)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("wall-flank.png")) == OK)
	scene._on_unit_clicked(0, true)
	if oracle.ap != 2 - flank_cost:
		return false
	print("NATIVE_WALL_CHOICE_PASS start=", start, " target=", target_cell, " flank=", flank, " move_ap=", flank_cost)
	return true


func verify_cover_choice(scene, occupied: Array, output: String) -> bool:
	var board = scene._battlefield
	var oracle: Dictionary = scene.player_units[2]
	var origin: Vector2i = oracle.position
	var target_cell := origin
	var flank_cell := origin
	var flank_cost := 0
	for firing_cell: Vector2i in board.reachable_cells(origin, 25):
		if firing_cell != origin and firing_cell in occupied:
			continue
		for cell: Vector2i in board.reachable_cells(firing_cell, 12):
			var offset := cell - firing_cell
			if cell not in occupied and absi(offset.x) + absi(offset.y) >= 2 \
					and board.has_low_cover_toward(cell, firing_cell) and board.has_los(firing_cell, cell, []):
				var blocked: Array[Vector2i] = []
				blocked.assign(occupied)
				blocked.append(cell)
				for flank: Vector2i in board.reachable_cells(firing_cell, 3, blocked):
					if flank == firing_cell or board.has_low_cover_toward(cell, flank) \
							or not board.has_los(flank, cell, []):
						continue
					var route: Array[Vector2i] = board.find_path(firing_cell, flank, blocked)
					if route.size() in [2, 3, 4]:
						oracle.position = firing_cell
						target_cell = cell
						flank_cell = flank
						flank_cost = route.size() - 1
						break
				if flank_cost > 0:
					break
		if target_cell != origin:
			break
	if target_cell == origin:
		push_error("Expected surveyed low cover and a legal flanking route")
		return false
	scene.enemy_units.resize(1)
	var target: Dictionary = scene.enemy_units[0]
	target.merge({"position": target_cell, "hp": 100, "max_hp": 100, "defense": 5,
		"visual_asset": "enemy_grunt"}, true)
	scene._spawn_all_tokens()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p2")
	for key: String in ["p2", "e0"]:
		var model: Node3D = board._actor_models[key].model
		assert(model.get_meta("catalogue_model_key") == "individual/" + scene._unit_tokens[key].visual_key)
	var roll_seed := 0
	while true:
		seed(roll_seed)
		var roll := randf()
		if roll > 0.35 and roll < 0.50:
			break
		roll_seed += 1
	for action in ["Rifle Burst", "Mind Spike", "Psi Focus"]:
		# Compare three actions from the same one-AP starting budget.
		oracle.ap = 1
		oracle.stress = 20
		scene._on_action_pressed("Move")
		scene._on_unit_clicked(2, false)
		seed(roll_seed)
		if action == "Psi Focus":
			scene._on_action_pressed(action)
			assert(oracle.ap == 0 and oracle.stress == 0 and target.hp == 93)
		else:
			scene._on_action_pressed(action)
			scene._visual_unit_hovered(0, true)
			await RenderingServer.frame_post_draw
			var chance := "SHOT: 35 % · COVER −15" if action == "Rifle Burst" else "PSI: 50 %"
			assert(scene._hud.target_info.chance_label == chance)
			assert(root.get_texture().get_image().save_png(output.path_join(action.to_snake_case() + ".png")) == OK)
			scene._on_unit_clicked(0, true)
			assert(oracle.ap == 0 and target.hp == (100 if action == "Rifle Burst" else 93))
		await create_timer(1.40).timeout
	print("NATIVE_COVER_CHOICE_PASS actor=", oracle.position, " target=", target_cell)
	var covered_origin: Vector2i = oracle.position
	oracle.ap = 4
	scene._on_action_pressed("Move")
	scene._on_unit_clicked(2, false)
	scene._on_cell_clicked(flank_cell, true)
	assert(oracle.position == flank_cell and oracle.ap == 4 - flank_cost)
	var deadline := Time.get_ticks_msec() + 2000
	while scene._unit_tokens.p2.is_moving() and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(not scene._unit_tokens.p2.is_moving())
	scene._on_action_pressed("Rifle Burst")
	scene._visual_unit_hovered(0, true)
	await RenderingServer.frame_post_draw
	assert(scene._hud.target_info.chance_label == "SHOT: 50 %")
	assert(root.get_texture().get_image().save_png(output.path_join("flanked-target.png")) == OK)
	seed(roll_seed)
	scene._on_unit_clicked(0, true)
	assert(oracle.ap == 3 - flank_cost and target.hp == 86)
	await create_timer(0.35).timeout
	print("NATIVE_COVER_FLANK_PASS route=", covered_origin, " -> ", flank_cell, " move_ap=", flank_cost)
	oracle.position = covered_origin
	if not await verify_guard_choice(scene, target, oracle, output):
		return false
	var neighbors: Array[Vector2i] = board.reachable_cells(target_cell, 1)
	var approach := target_cell
	for neighbor in neighbors:
		if (neighbor != target_cell and neighbor != covered_origin and neighbor not in occupied
				and board.has_los(neighbor, covered_origin, [])):
			approach = neighbor
			break
	assert(approach != target_cell)
	scene.enemy_units.assign([target])
	target.position = covered_origin
	oracle.position = approach
	oracle.ap = 4
	scene.turn_side = "player"
	scene.active_player_index = 2
	scene.selected_action = "MOVE"
	scene.status_line = ""
	scene._banner.hide()
	scene._spawn_all_tokens()
	scene._sync_display()
	scene._camera.position = board.cell_to_world(target_cell)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	scene._visual_cell_hovered(target_cell)
	assert(board.path_cover_label == "LOW COVER 1/1", board.path_cover_label)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("destination-cover.png")) == OK)
	print("NATIVE_DESTINATION_COVER_PASS")
	return true


func verify_guard_choice(scene, enemy: Dictionary, oracle: Dictionary, output: String) -> bool:
	var board = scene._battlefield
	var origin: Vector2i = oracle.position
	var occupied: Array = scene.player_units.map(func(unit: Dictionary): return unit.position)
	enemy.merge({"enemy_subtype": "grunt", "enemy_theme": ""}, true)
	var enemy_cell := origin
	for cell: Vector2i in board.reachable_cells(origin, 1):
		if cell in occupied or not board.has_los(cell, origin, []):
			continue
		enemy.position = cell
		if scene._enemy_engagement_target(0, "grunt", 7) == 2:
			enemy_cell = cell
			break
	assert(enemy_cell != origin)
	scene._spawn_all_tokens()
	oracle.ap = 1
	scene._on_action_pressed("Move")
	scene._on_unit_clicked(2, false)
	var defense := int(oracle.defense)
	var hp := int(oracle.hp)
	var exposed: float = scene._enemy_hit_chance(0, 2, "FIRE", 60.0)
	scene._on_action_pressed("Defend")
	var guarded: float = scene._enemy_hit_chance(0, 2, "FIRE", 60.0)
	assert(oracle.ap == 0 and oracle.defense == defense + 3 and is_equal_approx(exposed - guarded, 21.0))
	await RenderingServer.frame_post_draw
	assert(scene._hud._action_btns["Defend"].tooltip_text == "Drop guard without spending AP.")
	assert(root.get_texture().get_image().save_png(output.path_join("guard.png")) == OK)
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.05:
			break
		roll_seed += 1
	seed(roll_seed)
	var turn: int = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1 and oracle.hp == hp - 3 and oracle.defense == defense)
	assert(not 2 in scene.defend_indices)
	print("NATIVE_GUARD_CHOICE_PASS exposed=", exposed, " guarded=", guarded, " damage=", hp - int(oracle.hp))
	return await verify_suppression_choice(scene, enemy, oracle, output)


func verify_suppression_choice(scene, enemy: Dictionary, oracle: Dictionary, output: String) -> bool:
	var board = scene._battlefield
	var origin: Vector2i = oracle.position
	var occupied: Array = scene.player_units.map(func(unit: Dictionary): return unit.position)
	enemy.merge({"enemy_subtype": "heavy", "enemy_theme": "corp_37", "initiative": 99,
		"visual_asset": "enemy_corp_37_heavy"}, true)
	var heavy_cell := origin
	for cell: Vector2i in board.reachable_cells(origin, 3):
		var offset := cell - origin
		if cell in occupied or absi(offset.x) + absi(offset.y) < 2 or not board.has_los(cell, origin, []):
			continue
		enemy.position = cell
		if scene._enemy_engagement_target(0, "heavy", 7) == 2:
			heavy_cell = cell
			break
	assert(heavy_cell != origin)
	var commander := enemy.duplicate(true)
	var commander_cell := heavy_cell
	for cell: Vector2i in board.reachable_cells(heavy_cell, 2):
		if cell not in occupied and cell != heavy_cell:
			commander_cell = cell
			break
	assert(commander_cell != heavy_cell)
	commander.merge({"position": commander_cell, "enemy_subtype": "commander", "initiative": 1,
		"visual_asset": "enemy_corp_37_commander"}, true)
	scene.enemy_units.append(commander)
	assert(scene._linked_enemy_commander(0) == 1)
	assert(scene._enemy_engagement_target(0, "heavy", 7) == 2)
	scene._spawn_all_tokens()
	scene._sync_display()
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.05 and randf() > 0.95:
			break
		roll_seed += 1
	seed(roll_seed)
	var turn: int = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1 and "suppressed" in oracle.status_effects)
	assert(oracle.ap == 4 and scene._player_move_budget(oracle) == 2)
	scene._on_unit_clicked(0, false)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("suppressed-roster.png")) == OK)
	scene._on_unit_clicked(2, false)
	assert(scene._hud.action_tooltips["Move"].contains("until this turn ends"))
	scene._end_player_turn()
	assert(not "suppressed" in oracle.status_effects)
	print("NATIVE_SUPPRESSION_CHOICE_PASS")
	return true


func require_native_support_roster(scene) -> void:
	for key: String in scene._unit_tokens:
		var token = scene._unit_tokens[key]
		assert(scene._battlefield._actor_models.has(key) and not token.model_body_visible,
			"Support scenario fell back to a sprite for %s (%s)" % [token.unit_data.get("name", key), key])


func verify_first_aid_target(scene, origin: Vector2i, occupied: Array, output: String) -> void:
	var board = scene._battlefield
	var destination := origin
	for cell: Vector2i in board.reachable_cells(origin, 1):
		if cell != origin and cell not in occupied:
			destination = cell
			break
	assert(destination != origin)
	var patient: Dictionary = scene.player_units[1]
	patient.merge({"position": destination, "hp": 199, "status_effects": ["bleeding"]}, true)
	scene._spawn_all_tokens()
	scene._sync_display()
	scene._on_action_pressed("First Aid")
	board.sync_environment_actors(scene._unit_tokens, "p0")
	require_native_support_roster(scene)
	assert(board._actor_scenes.get("individual/agent_diverse_06_street_medic") != null)
	await RenderingServer.frame_post_draw
	assert(scene._unit_tokens.p1.is_targeted)
	assert(not scene._unit_tokens.p0.is_targeted and not scene._unit_tokens.p2.is_targeted)
	assert(root.get_texture().get_image().save_png(output.path_join("first-aid-target.png")) == OK)
	scene.objective.merge({"cell": destination, "needs_marker": true, "interactive": true, "interact_range": 1}, true)
	var progress: int = scene.objective_progress
	var ap: int = scene.player_units[0].ap
	scene._on_cell_clicked(destination)
	assert(patient.hp == int(patient.max_hp) and not "bleeding" in patient.status_effects,
		"Expected capped treatment: %s (%d/%d HP)" % [scene.status_line, patient.hp, patient.max_hp])
	assert(scene.player_units[0].ap == ap - 1 and scene.objective_progress == progress)
	assert(not scene._unit_tokens.p1.is_targeted)
	var treatment: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == "heal")
	assert(not treatment.is_empty())
	assert(treatment.back().from.is_equal_approx(board.actor_body_center("p0")))
	assert(treatment.back().to.is_equal_approx(board.actor_body_center("p1")))
	await create_timer(0.14).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("first-aid-pulse.png")) == OK)
	print("NATIVE_FIRST_AID_TARGET_PASS")
	var oracle: Dictionary = scene.player_units[2]
	var distant: Dictionary = scene.player_units[3]
	oracle.stress = 12
	distant.stress = 32
	var distance: Vector2i = oracle.position - distant.position
	if absi(distance.x) + absi(distance.y) <= 1:
		var squad_cells: Array[Vector2i] = []
		squad_cells.assign(scene.player_units.map(func(unit: Dictionary): return unit.position))
		for cell: Vector2i in board.reachable_cells(distant.position, 4):
			var offset: Vector2i = oracle.position - cell
			if cell not in squad_cells and absi(offset.x) + absi(offset.y) > 1:
				distant.position = cell
				distance = offset
				scene._spawn_all_tokens()
				scene._sync_display()
				board.sync_environment_actors(scene._unit_tokens, "p2")
				require_native_support_roster(scene)
				break
	assert(absi(distance.x) + absi(distance.y) > 1)
	scene._on_action_pressed("Move")
	scene._on_unit_clicked(2, false)
	await RenderingServer.frame_post_draw
	assert(scene.active_player_index == 2 and scene._hud._action_btns.has("Psi Focus"),
		"Expected Oracle's Psi Focus, got active=%d actions=%s" % [scene.active_player_index, str(oracle.available_actions)])
	assert(scene._hud._action_btns["Psi Focus"].tooltip_text == "1 AP · Relieve 37 total stress · Recipients anywhere on the map: 2.")
	var focus_ap := int(oracle.ap)
	scene._on_action_pressed("Psi Focus")
	assert(oracle.ap == focus_ap - 1 and oracle.stress == 0 and distant.stress == 7)
	await create_timer(0.20).timeout
	await RenderingServer.frame_post_draw
	assert(scene._hud._action_btns["Psi Focus"].tooltip_text == "1 AP · Relieve 7 total stress · Recipients anywhere on the map: 1.")
	assert(root.get_texture().get_image().save_png(output.path_join("psi-focus.png")) == OK)
	print("NATIVE_PSI_FOCUS_PREVIEW_PASS")
	distant.stress = 70
	scene.enemy_units.resize(1)
	var enemy: Dictionary = scene.enemy_units[0]
	enemy.merge({"enemy_subtype": "psi", "enemy_theme": "", "visual_asset": "enemy_psi"}, true)
	var distant_cell: Vector2i = distant.position
	var enemy_cell := distant_cell
	var current_occupied: Array = scene.player_units.map(func(unit: Dictionary): return unit.position)
	for cell: Vector2i in board.reachable_cells(distant_cell, 2):
		if cell in current_occupied or not board.has_los(cell, distant_cell, []):
			continue
		enemy.position = cell
		if scene._enemy_engagement_target(0, "psi", 4) == 3:
			enemy_cell = cell
			break
	assert(enemy_cell != distant_cell)
	scene._spawn_all_tokens()
	board.sync_environment_actors(scene._unit_tokens, "p2")
	require_native_support_roster(scene)
	scene._sync_display()
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	var turn: int = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1 and distant.stress == 92 and distant.ap == 2)
	scene._on_unit_clicked(2, false)
	await RenderingServer.frame_post_draw
	assert(scene._hud._action_btns["Psi Focus"].tooltip_text.contains("Squad AP next turn: +2"))
	scene._on_action_pressed("Psi Focus")
	assert(distant.stress == 67 and distant.ap == 2 and scene._player_turn_ap(distant) == 4)
	assert(scene.status_line.ends_with("Up to +2 AP next turn."))
	await create_timer(0.20).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("psi-recovery.png")) == OK)
	roll_seed = 0
	while true:
		seed(roll_seed)
		if randf() > 0.95:
			break
		roll_seed += 1
	seed(roll_seed)
	turn = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1 and distant.stress == 67 and distant.ap == 4)
	print("NATIVE_PSI_FOCUS_UNDER_PRESSURE_PASS")
	distant.stress = 92
	distant.ap = 2
	scene._on_unit_clicked(2, false)
	scene._on_action_pressed("Psi Focus")
	assert(distant.stress == 67 and scene.status_line.ends_with("Up to +2 AP next turn."))
	roll_seed = 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	var saw_stress := false
	var earlier_labels := get_nodes_in_group("combat_impact_labels")
	turn = scene.turn_number
	scene._camera.position = board.cell_to_world(distant.position)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if not saw_stress and get_nodes_in_group("combat_impact_labels").any(
			func(label: Label): return label.text == "+22 STRESS" and not earlier_labels.has(label)):
			saw_stress = true
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(output.path_join("psi-renewed-pressure.png")) == OK)
		if scene.turn_number > turn:
			break
	assert(saw_stress and scene.turn_number == turn + 1 and distant.stress == 89 and distant.ap == 2)
	print("NATIVE_PSI_FOCUS_RENEWED_PRESSURE_PASS")
	# Three agents are near the break point, with different available turn budgets.
	var expected_recovery := 0
	for index in [0, 1, 3]:
		var ally: Dictionary = scene.player_units[index]
		ally.stress = 92
		ally.ap = 2
		ally.base_ap = 3 if index == 1 else 4
		expected_recovery += int(ally.base_ap) - 2
	scene._on_unit_clicked(2, false)
	var before_ap: int = oracle.ap
	var tooltip: String = scene._hud._action_btns["Psi Focus"].tooltip_text
	assert("Squad AP next turn: +%d" % expected_recovery in tooltip)
	for index in [0, 1, 3]:
		var ally: Dictionary = scene.player_units[index]
		assert("%s +%d" % [ally.name, int(ally.base_ap) - 2] in tooltip)
	scene._on_action_pressed("Psi Focus")
	assert(oracle.ap == before_ap - 1)
	for index in [0, 1, 3]:
		var ally: Dictionary = scene.player_units[index]
		assert(ally.stress == 67 and ally.ap == 2 and scene._player_turn_ap(ally) == ally.base_ap)
	await create_timer(.20).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("psi-group-forecast.png")) == OK)
	roll_seed = 0
	while true:
		seed(roll_seed)
		if randf() > 0.95:
			break
		roll_seed += 1
	seed(roll_seed)
	turn = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1)
	for index in [0, 1, 3]:
		var ally: Dictionary = scene.player_units[index]
		assert(ally.stress == 67 and ally.ap == ally.base_ap)
	print("NATIVE_PSI_FOCUS_GROUP_FORECAST_PASS +", expected_recovery)



func verify_longshot(scene, occupied: Array, output: String) -> void:
	var board = scene._battlefield
	var shooter: Dictionary = scene.player_units[1]
	var deployment: Vector2i = shooter.position
	var origin := deployment
	var target_cell := Vector2i(-1, -1)
	var firing_cells: Array[Vector2i] = [deployment]
	firing_cells.append_array(board.reachable_cells(deployment, 12))
	for firing_cell in firing_cells:
		if firing_cell != deployment and firing_cell in occupied:
			continue
		for cell: Vector2i in board.reachable_cells(firing_cell, 36):
			var distance := absi(cell.x - firing_cell.x) + absi(cell.y - firing_cell.y)
			if distance < 18 or distance > 22 or cell in occupied or not board.has_los(firing_cell, cell, []):
				continue
			if scene.player_units.any(func(unit): return unit != shooter and scene._unit_can_see(unit, {"position": cell, "hp": 1})):
				continue
			if not board.reachable_cells(firing_cell, 6).any(func(side): return side not in occupied and not board.has_los(side, cell, [])):
				continue
			origin = firing_cell
			target_cell = cell
			break
		if target_cell.x >= 0:
			break
	assert(target_cell.x >= 0, "Expected an unspotted target in a long firing lane near deployment")
	shooter.position = origin
	scene.enemy_units.resize(1)
	var target: Dictionary = scene.enemy_units[0]
	target.merge({"position": target_cell, "hp": 100, "max_hp": 100, "visual_asset": "enemy_grunt"}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._on_unit_clicked(1, false)
	scene._on_action_pressed("Precision Shot")
	var audio: Array[String] = []
	scene.get_node("/root/CombatSignals").audio_event.connect(func(event: String): audio.append(event))
	assert(scene._attack_audio_event(shooter, "Pistol Shot", "FIRE") == "fire_pistol")
	assert(scene._attack_audio_event(shooter, "Plasma Shot", "FIRE") == "fire_laser")
	var ap := int(shooter.ap)
	assert(not scene._is_enemy_visible_to_player(0))
	scene._on_unit_clicked(0, true)
	assert(shooter.ap == ap and target.hp == 100 and audio.is_empty())
	assert(scene.status_line.begins_with("No visible hostile"))
	var spotter_cell := target_cell
	for cell: Vector2i in board.reachable_cells(target_cell, 3):
		if cell != target_cell and cell not in occupied and board.has_los(cell, target_cell, []):
			spotter_cell = cell
			break
	assert(spotter_cell != target_cell)
	scene.player_units[0].position = spotter_cell
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	assert(scene._unit_can_see(scene.player_units[0], target))
	assert(not scene._unit_can_see(shooter, target) and scene._is_enemy_visible_to_player(0))
	var blocked_origin := origin
	for cell: Vector2i in board.reachable_cells(origin, 6):
		if cell not in occupied and cell != spotter_cell and not board.has_los(cell, target_cell, []):
			blocked_origin = cell
			break
	assert(blocked_origin != origin, "Expected a real obstacle near the shooter's firing position")
	shooter.position = blocked_origin
	scene._spawn_all_tokens()
	scene._sync_display()
	scene._on_unit_clicked(0, true)
	assert(scene.status_line.begins_with("Shot blocked"))
	assert(scene._hud.target_info.chance_label == "LINE OF FIRE BLOCKED")
	assert(scene._hud.target_info.detail.begins_with("ALLY SPOTTED"))
	assert(shooter.ap == ap and target.hp == 100 and audio.is_empty())
	assert(scene._visual_fx.effects.is_empty())
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("spotter-obstructed.png")) == OK)
	shooter.position = origin
	scene._spawn_all_tokens()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p1")
	assert(not scene._unit_tokens.p1.model_body_visible)
	var model: Node3D = board._actor_models.p1.model
	assert(model.get_meta("catalogue_model_key") == "individual/" + shooter.visual_asset)
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	scene._on_unit_clicked(0, true)
	assert(shooter.ap == ap - 2 and target.hp == 89)
	assert(audio == ["fire_sniper"])
	var fx: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == "precision")
	assert(fx.size() == 1 and scene._unit_tokens.e0.displayed_hp() == 100)
	var muzzle: Vector2 = board.weapon_muzzle_position("p1", scene._unit_tokens)
	print("LONGSHOT_NATIVE_MUZZLE ", muzzle, " tracer_origin=", fx[0].from,
		" clip=", board.actor_animation_player("p1").assigned_animation)
	assert(muzzle.is_finite() and muzzle.distance_to(fx[0].from) < 0.5,
		"Precision Shot must originate at Longshot's rifle muzzle")
	assert(scene._hud.target_info.detail.begins_with("ALLY SPOTTED"))
	await create_timer(0.13).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("precision-tracer.png")) == OK)
	var camera: Camera2D = scene._camera
	camera.zoom = Vector2.ONE * scene._close_zoom()
	camera.position = board.actor_body_center("p1")
	camera.force_update_scroll()
	var player: AnimationPlayer = board.actor_animation_player("p1")
	var contact_deadline := Time.get_ticks_msec() + 500
	while player.current_animation == "Shoot" and player.current_animation_position < 0.22 and Time.get_ticks_msec() < contact_deadline:
		await process_frame
	assert(player.current_animation == "Shoot", "Longshot must remain in the firing pose at contact")
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("precision-close.png")) == OK)
	await create_timer(0.22).timeout
	assert(scene._unit_tokens.e0.displayed_hp() == 89)
	assert(audio.has("hit_organic"))
	print("NATIVE_LONGSHOT_PASS distance=", absi(target_cell.x - origin.x) + absi(target_cell.y - origin.y))


func verify_squad_approach(scene, output: String) -> void:
	var board = scene._battlefield
	var token = scene._unit_tokens.p0
	var actor: Node3D = board._actor_models.p0.model
	var animation: AnimationPlayer = actor.get_meta("animation_player")
	var origin: Vector2i = scene.player_units[0].position
	var destination := origin
	for cell: Vector2i in board.move_range_cells:
		if (cell - origin).length_squared() == 1:
			destination = cell
			break
	assert(destination != origin)
	var ap: int = scene.player_units[0].ap
	scene._on_cell_clicked(destination)
	assert(scene.player_units[0].position == destination and scene.player_units[0].ap == ap - 1)
	var saw_walk := false
	for frame in range(120):
		await RenderingServer.frame_post_draw
		if animation.current_animation == "Walk" and not saw_walk:
			assert(root.get_texture().get_image().save_png(output.path_join("approach.png")) == OK)
			saw_walk = true
		if saw_walk and not token.is_moving():
			break
	assert(saw_walk and token.position.is_equal_approx(board.cell_to_world(destination)))
	print("NATIVE_SQUAD_APPROACH_PASS ", origin, " -> ", destination)
	scene._on_action_pressed("Rifle Burst")
	var target_index := -1
	for index in scene.enemy_units.size():
		if scene._is_enemy_visible_to_player(index) and board.has_los(destination, scene.enemy_units[index].position, []):
			target_index = index
			break
	assert(target_index >= 0)
	var target: Dictionary = scene.enemy_units[target_index]
	var hp := int(target.hp)
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	scene._on_unit_clicked(target_index, true)
	assert(scene.player_units[0].ap == ap - 2 and int(target.hp) < hp and int(target.hp) > 0)
	await create_timer(0.12).timeout
	await RenderingServer.frame_post_draw
	assert(animation.current_animation == "Shoot")
	assert_target_anchor(scene, target_index)
	assert(scene._hud.target_info.portrait == scene._load_tex("assets/units/%s_512.png" % target.visual_asset))
	assert(root.get_texture().get_image().save_png(output.path_join("approach-shot.png")) == OK)
	await create_timer(0.50).timeout
	assert(scene._unit_tokens["e%d" % target_index].displayed_hp() == int(target.hp))
	var orientation: int = board.environment_quarter_turns
	var camera_input := InputEventKey.new()
	camera_input.pressed = true
	camera_input.keycode = KEY_E
	scene._gui_input(camera_input)
	await RenderingServer.frame_post_draw
	await RenderingServer.frame_post_draw
	assert(board.environment_quarter_turns == posmod(orientation + 1, 4))
	assert_target_anchor(scene, target_index)
	assert(root.get_texture().get_image().save_png(output.path_join("target-rotated.png")) == OK)
	camera_input.keycode = KEY_Q
	scene._gui_input(camera_input)
	await RenderingServer.frame_post_draw
	assert(board.environment_quarter_turns == orientation)
	print("NATIVE_SQUAD_APPROACH_SHOT_PASS damage=", hp - int(target.hp))


func assert_target_anchor(scene, target_index: int) -> void:
	var board = scene._battlefield
	var target_key := "e%d" % target_index
	var target_token = scene._unit_tokens[target_key]
	var target_model: Node3D = board._actor_models[target_key].model
	var target_bounds: AABB = target_model.get_meta("actor_bounds")
	var point: Vector2 = board._environment_point_to_world(target_model.to_global(target_bounds.get_center()))
	var screen: Vector2 = board.get_global_transform_with_canvas() * point
	var expected: Vector2 = scene._hud.get_global_transform_with_canvas().affine_inverse() * screen
	assert(scene._hud.target_anchor_node == target_token and target_token.native_target_local.is_finite())
	assert(scene._hud._target_anchor.distance_to(expected) < 1.0)


func verify_enemy_variant(scene, origin: Vector2i, output: String, scenario: String) -> bool:
	var brawler := scenario == "--four-arm-brawler"
	var starver := STARVER_SCENARIOS.has(scenario)
	var animal := ANIMAL_SCENARIOS.has(scenario)
	var melee := starver or animal
	var crawler := scenario == "--crawler"
	var thrower := scenario in ["--thrower", "--thrower-reduced"]
	var biker := scenario == "--bike-scout"
	var reduced_throw := scenario == "--thrower-reduced"
	var visual := "enemy_mutant_14_crawler" if crawler else "enemy_mutant_20_rust_mangler"
	if thrower:
		visual = "enemy_raider_12_explosive_thrower"
	elif biker:
		visual = "enemy_raider_05_bike_scout"
	elif brawler:
		visual = "enemy_mutant_04_four_arm_brawler"
	elif starver:
		visual = STARVER_SCENARIOS[scenario]
	elif animal:
		visual = ANIMAL_SCENARIOS[scenario]
	var subtype := "grunt" if crawler or thrower or biker or melee else "heavy"
	var theme := "mutant_animal" if animal else "starver" if starver else ("raider" if thrower or biker else "mutant")
	var toxin := scenario in ["--rust-toxin", "--mixed-threats"]
	var board = scene._battlefield
	var root_variable := "CYBERCITY_TEST_BIKE_ROOT" if biker else "CYBERCITY_TEST_THROWER_ROOT"
	var test_root := OS.get_environment(root_variable)
	if (thrower or biker) and not test_root.is_empty():
		var active_root: String = board._actor_root
		board._actor_root = test_root
		assert(board._load_actor_scene("individual/" + visual) != null)
		board._actor_root = active_root
	var enemy: Dictionary = scene.enemy_units[0]
	var attack_range: int = scene._subtype_attack_range(subtype, theme)
	var start := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, attack_range + 1):
		var offset := cell - origin
		var distance := absi(offset.x) + absi(offset.y)
		if distance == (3 if toxin else attack_range + 1) and board.has_los(origin, cell, []):
			start = cell
			break
	assert(start.x >= 0)
	var enemy_name := "Explosive Thrower" if thrower else ("Crawler" if crawler else "Rust Mangler")
	if biker:
		enemy_name = "Bike Scout"
	elif brawler:
		enemy_name = "Four Arm Brawler"
	elif melee:
		enemy_name = scenario.trim_prefix("--").replace("-", " ").capitalize()
	enemy.merge({"name": enemy_name, "position": start, "enemy_theme": theme,
		"enemy_subtype": subtype, "visual_asset": visual, "aim": 100}, true)
	for index in range(1, scene.enemy_units.size()):
		scene.enemy_units[index].hp = 0
	if scenario == "--mixed-threats":
		var shooter: Dictionary = scene.enemy_units[1]
		for cell: Vector2i in board.reachable_cells(origin, 3):
			var offset := cell - origin
			if cell != start and absi(offset.x) + absi(offset.y) == 3 and board.has_los(origin, cell, []):
				shooter.merge({"position": cell, "enemy_theme": "corp_37_robot", "enemy_subtype": "elite",
					"visual_asset": "enemy_corp_37_robot_elite", "hp": 20}, true)
				break
		assert(shooter.hp > 0)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	assert(board._actor_scenes.get("individual/" + visual) != null)
	var model: Node3D = board._actor_models.e0.model
	assert(model.get_meta("catalogue_model_key") == "individual/" + visual)
	var animation := model.get_meta("animation_player") as AnimationPlayer
	var token = scene._unit_tokens.e0
	var throw_equipment: Array = model.get_meta("throw_equipment", [])
	if thrower and not test_root.is_empty():
		assert(throw_equipment.size() == 1 and not throw_equipment[0].visible)
		var skeleton: Skeleton3D = model.get_meta("weapon_muzzle_skeleton")
		assert(skeleton.get_bone_name(model.get_meta("weapon_muzzle_bone")) == "ThrowReleaseSocket")
	scene._camera.position = (token.position + board.cell_to_world(origin)) * 0.5 if toxin else token.position
	if melee:
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	if scenario == "--mixed-threats":
		return await verify_mixed_threats(scene, origin, output)
	if toxin:
		return await verify_toxin(scene, enemy, origin, output)
	var before: int = scene.player_units[0].hp
	var turn: int = scene.turn_number
	var clips := {}
	var audio_events: Array[String] = []
	var audio_listener := func(event: String): audio_events.append(event)
	scene.get_node("/root/CombatSignals").audio_event.connect(audio_listener)
	var in_flight := false
	var mounted_launch := false
	var front_wheel := model.find_child("VehicleWheel_Front", true, false) as Node3D
	var wheel_start := front_wheel.quaternion if front_wheel != null else Quaternion.IDENTITY
	var wheel_rolled := false
	var explosion_captured := false
	var prop_held := false
	var prop_released := false
	seed(2 if reduced_throw else 1)
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		var clip := animation.current_animation
		if biker and front_wheel != null and not front_wheel.quaternion.is_equal_approx(wheel_start):
			wheel_rolled = true
		if biker and clip == "Shoot" and not mounted_launch:
			var weapon := model.find_child("BikeScoutFairingWeapon", true, false) as MeshInstance3D
			assert(weapon != null and weapon.is_visible_in_tree() and model.has_meta("weapon_muzzle_socket"))
			var muzzle: Vector2 = board.weapon_muzzle_position("e0", scene._unit_tokens)
			for effect: Dictionary in scene._visual_fx.effects:
				if effect.kind == "fire" and muzzle.distance_to(effect.from) < 0.5:
					mounted_launch = true
					break
		if not throw_equipment.is_empty() and clip == "Shoot":
			if animation.current_animation_position < 0.30 and animation.current_animation_position > 0.20 and not prop_held:
				assert(throw_equipment[0].visible)
				prop_held = true
				assert(root.get_texture().get_image().save_png(output.path_join("throw-held.png")) == OK)
			elif animation.current_animation_position > 0.43 and not prop_released:
				assert(not throw_equipment[0].visible)
				prop_released = true
				assert(root.get_texture().get_image().save_png(output.path_join("throw-released.png")) == OK)
		if thrower:
			for effect: Dictionary in scene._visual_fx.effects:
				if effect.kind == "throw" and effect.age >= 0.0 and effect.age < 0.2:
					assert("explosion_small" not in audio_events)
					if not in_flight and not throw_equipment.is_empty():
						var muzzle: Vector2 = board.weapon_muzzle_position("e0", scene._unit_tokens, 0.39)
						assert(muzzle.is_finite() and muzzle.distance_to(effect.from) < 0.5)
					in_flight = true
				elif effect.kind == "explosion" and effect.age >= 0.05 and not explosion_captured:
					explosion_captured = true
					assert(root.get_texture().get_image().save_png(output.path_join("throw-impact.png")) == OK)
		if clip in ["Walk", "Wheel_Roll", "Shoot", "Melee"] and not clips.has(clip):
			clips[clip] = true
			assert(root.get_texture().get_image().save_png(output.path_join(clip.to_lower() + ".png")) == OK)
		if scene.turn_number > turn and (not reduced_throw or explosion_captured):
			break
	assert(scene.turn_number == turn + 1 and enemy.position != start)
	if reduced_throw:
		assert(not clips.has("Shoot"))
	else:
		assert((wheel_rolled if biker else clips.has("Walk")) and clips.has("Melee" if melee else "Shoot"), str(clips))
	scene.get_node("/root/CombatSignals").audio_event.disconnect(audio_listener)
	if biker:
		assert(mounted_launch)
		print("NATIVE_BIKE_SCOUT_WEAPON_PASS")
		return true
	if thrower:
		if not throw_equipment.is_empty() and not reduced_throw:
			assert(prop_held and prop_released)
		assert(in_flight == not reduced_throw and explosion_captured and audio_events.count("explosion_small") == 1 and "fire_pistol" not in audio_events,
			str(audio_events))
		print("NATIVE_EXPLOSIVE_THROWER_PASS reduced_motion=", reduced_throw, " damage=", before - scene.player_units[0].hp)
		return true
	if not crawler and not melee:
		assert(scene.player_units[0].hp < before)
	print("NATIVE_ENEMY_VARIANT_PASS ", scenario, " model=", visual, " damage=", before - scene.player_units[0].hp)
	return true

func verify_mixed_threats(scene, origin: Vector2i, output: String) -> bool:
	var board = scene._battlefield
	var turn: int = scene.turn_number
	var hp: int = scene.player_units[0].hp
	var saw_lock := false
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if not saw_lock:
			for effect: Dictionary in scene._visual_fx.effects:
				if effect.kind == "precision_warning" and effect.age > 0.05:
					assert(effect.to.is_equal_approx(board.cell_to_world(origin)))
					assert(effect.from.distance_to(board.actor_body_center("e1")) < 1.0,
						"Precision warning must connect the native sniper to the marked tile")
					assert(root.get_texture().get_image().save_png(output.path_join("precision-acquired.png")) == OK)
					saw_lock = true
					break
		if scene.turn_number > turn:
			break
	assert(saw_lock and scene.turn_number == turn + 1 and scene.player_units[0].hp == hp)
	assert(board.precision_lock_cells.has(origin) and board.toxin_markers.has(origin))
	assert(not board.toxin_markers[origin])
	assert(root.get_texture().get_image().save_png(output.path_join("mixed-warning.png")) == OK)
	scene._execute_action("MOVE")
	for cell: Vector2i in board.move_range_cells:
		if (cell - origin).length_squared() == 1:
			scene._move_active_unit_to(cell)
			break
	assert(scene.player_units[0].position != origin and board.precision_lock_cells.is_empty())
	assert(board.toxin_markers.has(origin))
	await create_timer(0.25).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("mixed-evasion.png")) == OK)
	turn = scene.turn_number
	scene._end_player_turn()
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.turn_number > turn:
			break
	assert(scene.turn_number == turn + 1 and board.precision_lock_cells.is_empty())
	assert(board.toxin_markers.has(origin) and board.toxin_markers[origin])
	assert(scene.combat_log.any(func(line: String): return "lost its precision lock." in line))
	assert(not scene.combat_log.any(func(line: String): return "SLUDGE -1 HP" in line))
	assert(root.get_texture().get_image().save_png(output.path_join("mixed-resolved.png")) == OK)
	print("NATIVE_MIXED_THREATS_PASS after_evasion_hp=", scene.player_units[0].hp)
	return true

func verify_toxin(scene, enemy: Dictionary, origin: Vector2i, output: String) -> bool:
	var hp: int = scene.player_units[0].hp
	var board = scene._battlefield
	var saw_release := false
	for active in [false, true]:
		var turn: int = scene.turn_number
		scene._end_player_turn()
		for frame in range(240):
			await RenderingServer.frame_post_draw
			if active and not saw_release:
				for effect: Dictionary in scene._visual_fx.effects:
					if effect.kind == "toxin" and effect.age > 0.08 and effect.age < 0.20:
						assert(effect.to.is_equal_approx(board.cell_to_world(origin)))
						assert(effect.from.distance_to(board.actor_body_center("e0")) < 1.0,
							"Rust Mangler effect must originate on the native model")
						var model: Node3D = board._actor_models.e0.model
						var clip: AnimationPlayer = model.get_meta("animation_player")
						assert(clip.current_animation == "Shoot")
						assert(root.get_texture().get_image().save_png(output.path_join("toxin-flight.png")) == OK)
						saw_release = true
						break
			if scene.turn_number > turn:
				break
		assert(scene.turn_number == turn + 1)
		assert(board.toxin_markers.has(origin) and board.toxin_markers[origin] == active)
		assert(enemy.get("sludge_cell" if active else "sludge_aim", []) == [origin.x, origin.y])
		assert(scene.player_units[0].hp == hp - int(active))
		assert(root.get_texture().get_image().save_png(output.path_join("sludge.png" if active else "warning.png")) == OK)
	assert(saw_release)
	print("NATIVE_RUST_TOXIN_PASS")
	return true


func verify_armored_psi_approach(scene, output: String) -> void:
	scene._start_combat("armored PSI regression")
	var board = scene._battlefield
	var recipient = scene._unit_tokens.p0
	var target: Vector2i = scene.player_units[0].position
	scene.turn_side = "enemy"
	scene.enemy_turn_timer = 60.0
	for index in scene.enemy_units.size():
		var key := "e%d" % index
		var token = scene._unit_tokens[key]
		var enemy: Dictionary = scene.enemy_units[index]
		var origin: Vector2i = enemy.position
		var destination := origin
		for cell: Vector2i in board.reachable_cells(origin, 1):
			if cell != origin and not scene._is_cell_occupied(cell, -1, index) and board.has_los(cell, target, []):
				destination = cell
				break
		assert(destination != origin)
		scene._camera.position = board.cell_to_world(target).lerp(board.cell_to_world(destination), 0.5)
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		scene._camera.force_update_scroll()
		for frame in range(12):
			await RenderingServer.frame_post_draw
		var route: Array[Vector2i] = [origin, destination]
		enemy.position = destination
		scene._visual_move_token(key, route, enemy)
		var hp: int = scene.player_units[0].hp
		seed(1)
		scene._enemy_attack(index, 0, "psi")
		scene._sync_display()
		assert(token.is_moving() and recipient.displayed_hp() == hp)
		var player: AnimationPlayer = board.actor_animation_player(key)
		var observed := {}
		var saw_walk := false
		var saw_cast := false
		var deadline := Time.get_ticks_msec() + 1800
		while Time.get_ticks_msec() < deadline and not saw_cast:
			await RenderingServer.frame_post_draw
			observed["%s/%s/%s" % [token.model_action, player.assigned_animation, token.is_moving()]] = true
			if not saw_walk and player.assigned_animation == "Walk" and token.is_moving():
				saw_walk = true
				assert(root.get_texture().get_image().save_png(output.path_join(key + "-walk.png")) == OK)
			if player.current_animation == "PsiCast":
				assert(not token.is_moving(), "The cast must start after the approach ends")
				saw_cast = true
				assert(root.get_texture().get_image().save_png(output.path_join(key + "-cast.png")) == OK)
		assert(saw_walk and saw_cast, "%s clips=%s" % [observed, player.get_animation_list()])
		await create_timer(0.65).timeout
		assert(recipient.pending_impact_damage == 0 and recipient.displayed_hp() == scene.player_units[0].hp)
		print("ARMORED_PSI_APPROACH_PASS ", enemy.enemy_theme)


func verify_move_first(scene, output: String) -> void:
	var board = scene._battlefield
	var enemy: Dictionary = scene.enemy_units[0]
	var shooter = scene._unit_tokens.e0
	var recipient = scene._unit_tokens.p0
	var start: Vector2i = enemy.position
	var destination := Vector2i(-1, -1)
	var origin: Vector2i = scene.player_units[0].position
	for cell: Vector2i in board.reachable_cells(start, 1):
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		if cell != start and distance >= 2 and board.has_los(origin, cell, []):
			destination = cell
			break
	assert(destination.x >= 0)
	scene.turn_side = "enemy"
	scene.enemy_turn_timer = 60.0
	for cancelled in [false, true]:
		var before := int(scene.player_units[0].hp)
		var route: Array[Vector2i] = [start, destination]
		enemy.position = destination
		scene._visual_move_token("e0", route, enemy)
		var roll_seed := 0
		while true:
			seed(roll_seed)
			if randf() < 0.1:
				break
			roll_seed += 1
		seed(roll_seed)
		scene._enemy_attack(0, 0, "heavy")
		scene._sync_display()
		var damaged := int(scene.player_units[0].hp)
		assert(shooter.is_moving() and damaged < before and recipient.displayed_hp() == before)
		assert(scene._hud._displayed_player_hp(0) == before)
		if cancelled:
			shooter.stop_at(board.cell_to_world(destination))
			assert(recipient.pending_impact_damage == 0 and recipient.displayed_hp() == damaged)
		else:
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(output.path_join("approach.png")) == OK)
			await create_timer(0.55).timeout
			assert(not shooter.is_moving() and recipient.pending_impact_damage == 0)
			assert(recipient.displayed_hp() == damaged and scene._hud._displayed_player_hp(0) == damaged)
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(output.path_join("impact.png")) == OK)
		shooter.position = board.cell_to_world(start)
	print("ENEMY_MOVE_FIRST_HP_PASS")


func verify_lethal(scene, output: String) -> void:
	# Keep one heavy so the final hit has a known ballistic presentation.
	for index in range(1, scene.enemy_units.size()):
		scene.enemy_units[index].hp = 0
	scene.player_units[0].hp = 3
	scene._sync_display()
	await process_frame
	var recipient = scene._unit_tokens.p0
	var drone: Node3D = scene._battlefield._actor_models.p0.model
	var animation := drone.get_meta("animation_player") as AnimationPlayer
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	scene._end_player_turn()
	var saw_flight := false
	var saw_death := false
	for frame in range(260):
		await RenderingServer.frame_post_draw
		if scene.battle_ended:
			break
		if scene.player_units[0].hp == 0 and not recipient._death:
			assert(recipient.displayed_hp() == 3 and scene._hud._displayed_player_hp(0) == 3)
			assert(recipient.visible and drone.visible)
			saw_flight = true
		if animation.current_animation == "Death":
			assert(recipient.displayed_hp() == 0 and drone.visible and not scene._results.visible)
			if not saw_death:
				assert(root.get_texture().get_image().save_png(output.path_join("death-before-debrief.png")) == OK)
				saw_death = true
	assert(saw_flight and saw_death and scene.battle_ended and scene._results.visible)
	print("ENEMY_LETHAL_IMPACT_PASS")

func verify_reaction_lethal(scene, origin: Vector2i, output: String) -> void:
	var board = scene._battlefield
	var destination := origin
	for cell: Vector2i in board.reachable_cells(origin, 1):
		if cell != origin:
			destination = cell
			break
	assert(destination != origin)
	var shooters: Array[Vector2i] = []
	for cell: Vector2i in board.reachable_cells(destination, 4):
		if cell not in [origin, destination] and board.has_los(destination, cell, []):
			shooters.append(cell)
			if shooters.size() == 2:
				break
	assert(shooters.size() == 2)
	scene.player_units.resize(1)
	scene.player_units[0].hp = 5
	scene.player_units[0].ap = 4
	scene.enemy_units.resize(2)
	for index in range(2):
		scene.enemy_units[index].merge({"position": shooters[index], "enemy_subtype": "grunt",
			"enemy_theme": "", "raider_overwatch": true}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	await RenderingServer.frame_post_draw
	var recipient = scene._unit_tokens.p0
	var actor: Node3D = board._actor_models.get("p0", {}).get("model")
	assert(is_instance_valid(actor) and not recipient.model_body_visible)
	assert(actor.get_meta("catalogue_model_key", "") == "individual/" + str(scene.player_units[0].visual_asset))
	var roll_seed := 0
	while true:
		seed(roll_seed)
		if randf() < 0.1 and randf() < 0.1:
			break
		roll_seed += 1
	seed(roll_seed)
	scene._move_active_unit_to(destination)
	assert(scene.player_units[0].hp == 0 and recipient.displayed_hp() == 5)
	assert(not recipient._death and not scene.battle_ended)
	assert(recipient.position.is_equal_approx(board.cell_to_world(destination)))
	var saw_death := false
	var saw_first_impact := false
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if scene.battle_ended:
			break
		if recipient.displayed_hp() == 1 and not recipient._death and not saw_first_impact:
			assert(root.get_texture().get_image().save_png(output.path_join("reaction-first-impact.png")) == OK)
			saw_first_impact = true
		if recipient._death and not saw_death:
			assert(recipient.displayed_hp() == 0 and not scene._results.visible)
			assert(root.get_texture().get_image().save_png(output.path_join("reaction-death.png")) == OK)
			saw_death = true
	assert(saw_first_impact and saw_death and scene.battle_ended and scene._results.visible)
	print("ENEMY_REACTION_LETHAL_PASS")

func measure_native_pointer_picks(scene) -> void:
	var board = scene._battlefield
	var points := PackedVector2Array()
	for entry: Dictionary in board._actor_models.values():
		var feet: Vector2 = entry.token.get_global_transform_with_canvas().origin
		for offset in [Vector2.ZERO, Vector2(0, -20), Vector2(16, -32), Vector2(-16, -32)]:
			points.append(feet + offset)
	var samples: Array[int] = []
	var hits := 0
	for batch in range(6):
		var start := Time.get_ticks_usec()
		var batch_hits := 0
		for repeat in range(30):
			for point in points:
				if board.pick_native_combatant(point) != null:
					batch_hits += 1
		if batch > 0:
			samples.append(Time.get_ticks_usec() - start)
		hits = batch_hits
	assert(hits > 0 and hits < points.size() * 30)
	samples.sort()
	print("NATIVE_POINTER_PICK actors=", board._actor_models.size(), " points=", points.size(),
		" hits=", hits, " median_usec_per_pick=", float(samples[2]) / (points.size() * 30))
