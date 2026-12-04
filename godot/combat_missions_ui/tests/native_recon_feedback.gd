extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := Array(OS.get_cmdline_user_args())
	var low_quality := args.has("--low-quality")
	args.erase("--low-quality")
	var expect_hit := not args.has("--miss")
	args.erase("--miss")
	var shield_final := args.has("--shield-final")
	args.erase("--shield-final")
	var reduced := args.has("--reduced-motion")
	args.erase("--reduced-motion")
	var model_id := "robot_support"
	if args.has("--breacher"): model_id = "robot_k9_breacher"
	elif args.has("--titan"): model_id = "robot_titan_combat"
	elif args.has("--aegis"): model_id = "power_armor_aegis"
	args = args.filter(func(arg: String): return arg not in ["--breacher", "--titan", "--aegis"])
	assert(args.size() in [2, 3], "Expected catalogue, evidence directory and optional map ID")
	var catalogue: String = args[0]
	var output: String = args[1]
	var map_id: String = args[2] if args.size() == 3 else "wasteland_outdoor_11_convoy_crossing"
	var actions: Array = {
		"robot_k9_breacher": ["Shock Burst", "Grenade"],
		"robot_titan_combat": ["Rail Shot", "Fire Spray"],
		"power_armor_aegis": ["Plasma Shot", "Shield Bash"],
		"robot_support": ["EMP Pulse", "Sensor Lock"],
	}[model_id]
	if shield_final or reduced:
		assert(model_id == "power_armor_aegis" and expect_hit)
		actions = ["Shield Bash"]
	for action: String in actions:
		if not await check_pulse(catalogue, output, map_id, action, model_id, low_quality, expect_hit, shield_final, reduced):
			quit(1)
			return
	print("NATIVE_RECON_FEEDBACK_PASS")
	quit()

func check_pulse(catalogue: String, output: String, map_id: String, action: String, model_id: String,
		low_quality: bool, expect_hit: bool, shield_final: bool, reduced: bool) -> bool:
	root.size = Vector2i(1920, 1080)
	var actor_name: String = {"robot_k9_breacher": "K-9 Breacher", "robot_titan_combat": "Titan", "robot_support": "Phantom", "power_armor_aegis": "Aegis"}[model_id]
	var asset_type: String = {"robot_support": "support_robot", "power_armor_aegis": "power_armor"}.get(model_id, "combat_robot")
	var asset := {"id": model_id, "name": actor_name, "asset_type": asset_type, "hp": 40,
		"aim": 100, "action_points": 4, "visual_asset": model_id}
	if model_id != "robot_support":
		asset["actions"] = ["Move", action]
	var handoff := output.path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"accessibility": {"reduced_motion": reduced},
		"map": {"path": "assets/maps/%s.png" % map_id, "environment": "city" if map_id.begins_with("city_") else "wasteland",
			"model_3d": catalogue.path_join("maps_3d/%s.glb" % map_id)},
		"mission": {"title": actor_name + " combat feedback", "objective_type": "eliminate", "starting_enemy_count": 1, "risk_level": 3},
		"support_assets": [asset],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	root.add_child(scene)
	await create_timer(0.25).timeout
	if low_quality:
		scene._set_visual_quality(0)
		assert(scene._visual_fx.quality == 0)
	if model_id == "robot_support":
		var available: Array = scene.player_units[0].available_actions
		assert("EMP Pulse" in available and "Sensor Lock" in available and "Missile Salvo" not in available)
		var emp_glyph: TextureRect = scene._hud._action_btns["EMP Pulse"].get_node("Glyph")
		var lock_glyph: TextureRect = scene._hud._action_btns["Sensor Lock"].get_node("Glyph")
		assert(emp_glyph.texture.get_image().get_data() != lock_glyph.texture.get_image().get_data())
	var expected_icon: String = {"Grenade": "missile", "Shield Bash": "shield_bash"}.get(action, "")
	if not expected_icon.is_empty():
		var reference := Image.new()
		assert(reference.load_svg_from_string(FileAccess.get_file_as_string("res://icons/%s.svg" % expected_icon), 2.0) == OK)
		var glyph: TextureRect = scene._hud._action_btns[action].get_node("Glyph")
		assert(glyph.texture.get_image().get_data() == reference.get_data(), action)
	var board = scene._battlefield
	assert(board.has_environment_model())
	board._actor_root = catalogue.path_join("actors_3d")
	board._actor_scenes.clear()

	var attacker: Dictionary = scene.player_units[0]
	var origin: Vector2i = attacker.position
	var enemy: Dictionary = scene.enemy_units[0]
	var cells: Array[Vector2i] = []
	var melee := action == "Shield Bash"
	var distance := 1 if melee else 4
	for cell in board.reachable_cells(origin, 6):
		if absi(cell.x - origin.x) + absi(cell.y - origin.y) == distance and board.has_los(origin, cell, []):
			cells.append(cell)
	assert(not cells.is_empty(), "Expected an open attack cell at range four")
	var initial_hp := 3 if shield_final else 100
	enemy.merge({"position": cells[0], "hp": initial_hp, "max_hp": initial_hp, "visual_asset": "enemy_grunt"}, true)
	if shield_final:
		scene.enemy_units.assign([enemy])
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._frame_squad()
	scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(cells[0]), 0.5)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	var model: Node3D = board._actor_models.p0.model
	var animation: AnimationPlayer = model.get_meta("animation_player")
	assert(board._actor_scenes.get("individual/" + model_id) != null)
	if model_id == "power_armor_aegis":
		assert(model.find_child("AegisShield", true, false) != null)
		assert(model.has_meta("weapon_muzzle_socket") or model.has_meta("weapon_muzzle_bone"))
	var ap: int = attacker.ap
	# Reproduce the requested outcome without changing the combat odds.
	var chance: float = scene._player_hit_chance(attacker, enemy, "MELEE" if melee else "FIRE", action)
	var roll_seed := 1
	seed(roll_seed)
	while roll_seed < 100 and (randf() * 100.0 < chance) != expect_hit:
		roll_seed += 1
		seed(roll_seed)
	seed(roll_seed)
	var area_attack := action == "Grenade"
	var audio_events: Array[String] = []
	var audio_signal: Signal = root.get_node("CombatSignals").audio_event
	var record_audio := func(event: String): audio_events.append(event)
	audio_signal.connect(record_audio)
	if area_attack:
		scene.selected_action = action
		scene._apply_missile_salvo(cells[0])
	else:
		scene._attack_enemy(0, action)
	audio_signal.disconnect(record_audio)
	if action in ["Rail Shot", "Shock Burst"]:
		assert(audio_events.count("fire_laser") == 1 and "fire" not in audio_events, str(audio_events))
	await process_frame
	board.sync_environment_actors(scene._unit_tokens, "p0")
	var expected_clip := "Melee" if melee else "Shoot"
	if (animation.current_animation == expected_clip) == reduced:
		push_error("%s played %s: %s" % [action, animation.current_animation, scene.status_line])
		return false
	var expected_cost := 2 if action in ["Grenade", "Rail Shot", "Fire Spray"] else 1
	assert(attacker.ap == ap - expected_cost and (enemy.hp == 0) == shield_final)
	assert((enemy.hp < initial_hp) == (expect_hit or area_attack))
	if melee:
		var recipient = scene._unit_tokens.e0
		assert(is_instance_valid(recipient._feedback_label) == reduced)
		assert(recipient.displayed_hp() == (enemy.hp if reduced else initial_hp))
		if shield_final and not reduced:
			assert(not scene.battle_ended and not recipient._death)
			assert(scene._hud.phase_title() == "COMBAT ENDED" and not scene._banner.visible)
		var deadline := Time.get_ticks_msec() + 1500
		while not is_instance_valid(recipient._feedback_label) and Time.get_ticks_msec() < deadline:
			await process_frame
		assert(is_instance_valid(recipient._feedback_label))
		assert(recipient.displayed_hp() == enemy.hp)
		assert(recipient._feedback_label.text == ("-%d" % (initial_hp - enemy.hp) if expect_hit else "MISS"))
		if shield_final:
			assert(scene.combat_log.any(func(line: String): return line.ends_with("3 dmg.")))
		if not reduced:
			assert(absf(animation.current_animation_position - 0.60) < 0.10,
				"Shield Bash contact played at %s %.3f (speed %.2f)" % [
					animation.current_animation, animation.current_animation_position, animation.get_playing_speed()])
		assert(not scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "melee"),
			"Shield Bash must not draw a blade swing")
		if DisplayServer.get_name() != "headless":
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(output.path_join("shield-bash.png")) == OK)
		if shield_final:
			assert(recipient._death)
			deadline = Time.get_ticks_msec() + 1500
			while not scene.battle_ended and Time.get_ticks_msec() < deadline:
				await process_frame
			assert(scene.battle_ended and scene._results.visible)
			assert(scene._banner._label_text == "MISSION COMPLETE")
			if DisplayServer.get_name() != "headless":
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join("shield-bash-result.png")) == OK)
		scene.queue_free()
		await process_frame
		return true
	var effect_kind: String = {"EMP Pulse": "emp", "Sensor Lock": "sensor_lock", "Shock Burst": "fire", "Grenade": "throw", "Rail Shot": "rail", "Fire Spray": "flame", "Plasma Shot": "plasma"}[action]
	var effect_index: int = scene._visual_fx.effects.find_custom(func(effect: Dictionary): return effect.kind == effect_kind)
	assert(effect_index >= 0)
	var effect: Dictionary = scene._visual_fx.effects[effect_index]
	assert(effect.hits_target == (expect_hit or area_attack))
	var muzzle: Vector2 = board.weapon_muzzle_position("p0", scene._unit_tokens, 0.0 if area_attack else 0.22)
	assert(muzzle.is_finite() and muzzle.is_equal_approx(effect.from))
	var target: Vector2 = board.cell_to_world(cells[0]) if area_attack else board.actor_body_center("e0")
	assert(effect.to.is_equal_approx(target))
	if area_attack:
		assert(scene._visual_fx.effects.filter(func(entry: Dictionary): return entry.kind == "explosion").size() == 1)
	var token = scene._unit_tokens.e0
	assert(not is_instance_valid(token._feedback_label))
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(effect_kind + "-launch.png")) == OK)
	await create_timer(0.11).timeout
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(effect_kind + "-flight.png")) == OK)
	await create_timer(0.46 if "Burst" in action else 0.22).timeout
	assert(is_instance_valid(token._feedback_label))
	if DisplayServer.get_name() != "headless":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(effect_kind + "-impact.png")) == OK)
	scene.queue_free()
	await process_frame
	return true
