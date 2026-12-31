extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] in ["--boundary-aircraft", "--depth-fog", "--vehicle-parking", "--squad-angles", "--wreck-surfaces", "--impact-chassis", "--individual", "--recovery-wreck", "--recruit-robots", "--agent-actions"]),
		"Expected handoff path, evidence directory and optional visual check")
	var output := args[1]
	root.size = Vector2i(1920,1080)
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = args[0]
	root.add_child(combat)
	await create_timer(0.25).timeout
	var field = combat._battlefield
	assert(field.has_environment_model())
	if str(combat.handoff.get("map", {}).get("path", "")).ends_with("/city_district_holo_square.png"):
		var active_key := "p%d" % combat.active_player_index
		assert(field.show_squad_cutaway)
		var squad_hidden: int = field._occluders.filter(func(entry: Dictionary): return not entry.group.visible).size()
		field.show_squad_cutaway = false
		field.sync_environment_actors(combat._unit_tokens, active_key)
		var active_hidden: int = field._occluders.filter(func(entry: Dictionary): return not entry.group.visible).size()
		assert(squad_hidden > active_hidden, "Squad framing reveals allies behind an additional facade")
		combat._frame_squad()
		field.sync_environment_actors(combat._unit_tokens, active_key)
		print("NATIVE_SQUAD_CUTAWAY_PASS ", active_hidden, " -> ", squad_hidden)
	var actor_root := OS.get_environment("CYBERCITY_TEST_ACTOR_ROOT")
	if not actor_root.is_empty():
		field._actor_root = actor_root
		field._actor_scenes.clear()
		field.sync_environment_actors({}, "")
		field.sync_environment_actors(combat._unit_tokens, "p%d" % combat.active_player_index)
	assert(combat.player_units.size() > 0)
	for index in combat.player_units.size():
		var key := "p%d" % index
		var token = combat._unit_tokens[key]
		var expected: String = combat.player_units[index].visual_asset
		var native_actor: Node3D = field._actor_models.get(key, {}).get("model")
		assert(is_instance_valid(native_actor) and native_actor.visible and not token.model_body_visible)
		assert(native_actor.get_meta("catalogue_model_key") == "individual/" + expected)
		if expected.begins_with("vehicle_aerial_") and expected.ends_with("_crashed"):
			assert(not native_actor.has_meta("animation_player"), "Wreck carries an active animation: " + expected)
			var bounds := AABB()
			for mesh: MeshInstance3D in native_actor.find_children("*", "MeshInstance3D", true, false):
				bounds = bounds.merge((native_actor.global_transform.affine_inverse() * mesh.global_transform) * mesh.get_aabb())
			assert(absf(bounds.position.y) < 0.001 and bounds.size.y > 0.0, "Wreck must rest on the ground: " + expected)
		if expected.begins_with("vehicle_terrestrial_civil_"):
			var body := native_actor.get_child(0) as Node3D
			assert(body.scale.is_equal_approx(Vector3.ONE * 2.2) and body.position.y > 0.0,
				"Civilian vehicle uses the native scale and its ground offset: " + expected)
		if expected.begins_with("vehicle_terrestrial_") or expected.begins_with("vehicle_aerial_"):
			var bounds: AABB = native_actor.get_meta("vehicle_bounds")
			var projected_top := INF
			for corner in range(8):
				var world: Vector2 = field._environment_point_to_world(native_actor.to_global(bounds.get_endpoint(corner)))
				projected_top = minf(projected_top, world.y - token.position.y)
			var bar: Rect2 = token._health_bar_rect(false)
			assert(is_equal_approx(token.native_health_top, projected_top) and bar.end.y < projected_top)
		if expected.begins_with("enemy_giant_robot_"):
			var projected_top := INF
			for vertex: Vector3 in native_actor.get_meta("health_vertices"):
				var world: Vector2 = field._environment_point_to_world(native_actor.to_global(vertex))
				projected_top = minf(projected_top, world.y - token.position.y)
			var bar: Rect2 = token._health_bar_rect(false)
			assert(absf(token.native_health_top - projected_top) < 0.01, expected)
			assert(absf(projected_top - bar.end.y - 8.0 * token._screen_pixel().y) < 0.02, expected)
			if expected == "enemy_giant_robot_02_quadruped_siege":
				assert(projected_top - native_actor.get_meta("health_height") * (
					field._environment_point_to_world(Vector3.UP).y -
					field._environment_point_to_world(Vector3.ZERO).y) > 100.0)
		if expected == "robot_support":
			assert(token.native_health_top < 0.0)
			var bar: Rect2 = token._health_bar_rect(false)
			assert(is_equal_approx(bar.position.y, token.native_health_top - 40.0 * token._screen_pixel().y))
		print("EXACT ", combat.player_units[index].name, " ", expected)
	for index in combat.vehicle_units.size():
		if combat.vehicle_units[index].vehicle_key != "vehicle_agent_vtol":
			continue
		const ARRIVAL := "vehicle_aerial_military_01_vtol_gunship"
		assert(combat.vehicle_units[index].visual_asset == ARRIVAL and field._actor_scenes.has("individual/" + ARRIVAL))
		var key := "v%d" % index
		var arrival: Node3D = field._actor_models.get(key, {}).get("model")
		assert(is_instance_valid(arrival) and not combat._unit_tokens[key].model_body_visible)
		assert(arrival.get_meta("animation_player").current_animation == "Rotor_Spin")
	if "--vehicle-parking" in args:
		var parking_index: int = combat.vehicle_units.find_custom(
			func(vehicle): return vehicle.vehicle_key == "vehicle_agent_vtol")
		assert(parking_index >= 0, "Expected a deployment VTOL")
		var cell: Vector2i = combat.vehicle_units[parking_index].position
		var parking_key := "v%d" % parking_index
		var parked: Node3D = field._actor_models[parking_key].model
		var token = combat._unit_tokens[parking_key]
		var airframe := parked.get_child(0) as Node3D
		var ground: Vector3 = parked.position
		var elapsed: float = field._elapsed
		var reduced: bool = token.reduced_motion
		token.reduced_motion = false
		field._elapsed = PI / 4.8
		field.sync_environment_actor(combat._unit_tokens, parking_key)
		var high := airframe.position.y
		field._elapsed = 3.0 * PI / 4.8
		field.sync_environment_actor(combat._unit_tokens, parking_key)
		var low := airframe.position.y
		assert(is_equal_approx(high - low, 0.09) and parked.position.is_equal_approx(ground))
		token.reduced_motion = true
		field.sync_environment_actor(combat._unit_tokens, parking_key)
		assert(is_equal_approx(airframe.position.y, (high + low) * 0.5))
		token.reduced_motion = reduced
		field._elapsed = elapsed
		field.sync_environment_actor(combat._unit_tokens, parking_key)
		for offset_y in range(-1, 2):
			for offset_x in range(-1, 2):
				var neighbor := cell + Vector2i(offset_x, offset_y)
				assert(neighbor.x >= 0 and neighbor.x < field.GRID_COLS)
				assert(neighbor.y >= 0 and neighbor.y < field.GRID_ROWS)
				assert(not field.is_wall(neighbor))
				for unit in combat.player_units + combat.enemy_units:
					assert(unit.position != neighbor)
		combat._camera.position = field.cell_to_world(cell)
		combat._camera.zoom = Vector2.ONE * combat._close_zoom()
		combat._camera.force_update_scroll()
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("arrival-parking.png")) == OK)
		print("NATIVE_VEHICLE_PARKING_PASS ", cell)
	if combat.player_units.size() >= 2:
		check_native_picking(combat)
	if OS.has_environment("CYBERCITY_TEST_ALLY_LOWER_CUTAWAY"):
		check_ally_lower_cutaway(combat)
	if OS.has_environment("CYBERCITY_TEST_AUTHORED_LOWER_CUTAWAY"):
		check_authored_lower_cutaway(combat)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("deployment.png")) == OK)
	var center := Vector2.ZERO
	for index in combat.player_units.size():
		center += Vector2(combat._unit_tokens["p%d" % index].position)
	combat._camera.position = center / combat.player_units.size()
	combat._camera.zoom = Vector2.ONE * combat._close_zoom()
	combat._camera.force_update_scroll()
	await create_timer(0.25).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join("close.png")) == OK)
	if "--individual" in args:
		await capture_individual_models(combat, output)
	if "--agent-actions" in args and not await capture_agent_actions(combat, output):
		quit(1)
		return
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	var viewport: SubViewport = field._environment_view
	var rendering_rid := viewport.get_viewport_rid()
	var started := Time.get_ticks_usec()
	var draw_calls := 0
	for frame in range(120):
		await RenderingServer.frame_post_draw
		draw_calls += RenderingServer.viewport_get_render_info(rendering_rid,
			RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE, RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)
	print("RENDER_MS ", (Time.get_ticks_usec() - started) / 120000.0)
	print("MEAN_NATIVE_DRAW_CALLS ", draw_calls / 120.0)
	if "--boundary-aircraft" in args:
		await check_boundary_aircraft(combat, output)
	if "--squad-angles" in args:
		await capture_squad_angles(combat, output)
	for index in combat.player_units.size():
		if combat.player_units[index].visual_asset == "robot_combat":
			if not await check_robot_cutaway(combat, index, output):
				quit(1)
				return
	if OS.has_environment("CYBERCITY_TEST_CUTAWAY_SWEEP"):
		write_cutaway_sweep(field, output)
	if "--depth-fog" in args:
		await measure_native_fog(field)
		await check_native_depth_fog(field)
	if "--wreck-surfaces" in args:
		await capture_flooded_wreck_surfaces(combat, output)
	if "--recovery-wreck" in args:
		await capture_recovery_wreck(combat, output)
	if "--impact-chassis" in args:
		await capture_chassis_impacts(combat, output)
	if "--recruit-robots" in args and not await capture_robot_recruit_actions(combat, output):
		quit(1)
		return
	print("NATIVE_SQUAD_SILHOUETTE_CAPTURE_PASS")
	quit()

func capture_agent_actions(combat, output: String) -> bool:
	const CLIPS := {"move": "Walk", "cover": "CoverStudy", "fire": "Shoot", "melee": "Melee"}
	var field = combat._battlefield
	var captured_agents := 0
	for index in combat.player_units.size():
		var unit: Dictionary = combat.player_units[index]
		var visual := str(unit.visual_asset)
		if not visual.begins_with("agent_") and not visual.begins_with("arcade_tripo_agent_"):
			continue
		captured_agents += 1
		var key := "p%d" % index
		var token = combat._unit_tokens[key]
		var player: AnimationPlayer = field.actor_animation_player(key)
		combat._camera.position = field.cell_to_world(unit.position) - Vector2(0, 60)
		combat._camera.force_update_scroll()
		var toward: Vector2 = field.cell_to_world(unit.position + Vector2i.RIGHT)
		for action: String in CLIPS:
			token.play_action(action, toward)
			field.sync_environment_actor(combat._unit_tokens, key)
			if player == null or player.assigned_animation != CLIPS[action]:
				push_error("Missing agent animation: %s/%s" % [unit.visual_asset, CLIPS[action]])
				return false
			player.advance(0.0)
			player.seek(player.current_animation_length * 0.4, true)
			player.pause()
			await RenderingServer.frame_post_draw
			var path := output.path_join("%s-%s.png" % [unit.visual_asset, CLIPS[action]])
			if root.get_texture().get_image().save_png(path) != OK:
				push_error("Could not save agent animation capture: " + path)
				return false
			print("NATIVE_AGENT_ACTION ", unit.visual_asset, " ", CLIPS[action])
	return captured_agents > 0


func check_ally_lower_cutaway(combat) -> void:
	var field = combat._battlefield
	var camera: Camera3D = field._environment_view.get_camera_3d()
	var active_key := "p%d" % combat.active_player_index
	var ally_key := "p1" if active_key == "p0" else "p0"
	var ally: Node3D = field._actor_models[ally_key].model
	var focus: Vector2 = ally.get_meta("cutaway_focus", Vector2(0.65, 0.0))
	var lower := ally.position + Vector3.UP * minf(focus.x * 0.4, 0.25)
	var origin := camera.project_ray_origin(camera.unproject_position(lower))
	var center := lower.move_toward(origin, 0.6)
	var blocker := Node3D.new()
	field._environment_view.add_child(blocker)
	field._occluders.append({"group": blocker, "bounds": [AABB(center - Vector3.ONE * 0.04, Vector3.ONE * 0.08)]})
	field.show_squad_cutaway = false
	field.sync_environment_actors(combat._unit_tokens, active_key)
	assert(blocker.visible, "Ally-only scenery remains when framing the active unit")
	field.show_squad_cutaway = true
	field.sync_environment_actors(combat._unit_tokens, active_key)
	assert(not blocker.visible, "Squad framing clears scenery hiding an ally's lower body")
	field._occluders.pop_back()
	blocker.queue_free()
	print("NATIVE_ALLY_LOWER_CUTAWAY_PASS")

func check_authored_lower_cutaway(combat) -> void:
	var field = combat._battlefield
	var camera: Camera3D = field._environment_view.get_camera_3d()
	for angle in range(4):
		for row in range(field.GRID_ROWS):
			for col in range(field.GRID_COLS):
				var cell := Vector2i(col, row)
				if field.is_wall(cell):
					continue
				var upper := Vector3(col + 0.5 - field.GRID_COLS * 0.5, 0.65,
					row + 0.5 - field.GRID_ROWS * 0.5)
				var lower := upper - Vector3.UP * 0.4
				var upper_origin := camera.project_ray_origin(camera.unproject_position(upper))
				var lower_origin := camera.project_ray_origin(camera.unproject_position(lower))
				for entry: Dictionary in field._occluders:
					if entry.bounds.any(func(box: AABB): return box.intersects_segment(upper_origin, upper) != null):
						continue
					if not entry.bounds.any(func(box: AABB): return box.intersects_segment(lower_origin, lower) != null):
						continue
					field._update_environment_cutaway(upper)
					assert(entry.group.visible)
					var lower_targets: Array[Vector3] = [lower]
					field._update_environment_cutaway(upper, 0.0, lower_targets)
					assert(not entry.group.visible)
					print("NATIVE_AUTHORED_LOWER_CUTAWAY_PASS ", entry.group.name, " ", cell, " angle=", angle)
					field.rotate_environment(-angle)
					field.sync_environment_actors(combat._unit_tokens, "p%d" % combat.active_player_index)
					return
		field.rotate_environment(1)
	assert(false, "No authored obstacle intersects only the lower-body sightline")


func capture_robot_recruit_actions(combat, output: String) -> bool:
	const ACTION_CLIPS := {"move": "Walk", "cover": "CoverStudy", "fire": "Shoot", "melee": "Melee"}
	var field = combat._battlefield
	var count := 0
	for index in combat.player_units.size():
		var unit: Dictionary = combat.player_units[index]
		if not str(unit.visual_asset).begins_with("robot_recruit_"):
			continue
		count += 1
		var key := "p%d" % index
		var token = combat._unit_tokens[key]
		var model: Node3D = field._actor_models[key].model
		var graded_surfaces := 0
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			for surface in mesh.mesh.get_surface_count():
				var source := mesh.mesh.surface_get_material(surface) as BaseMaterial3D
				if source == null or source.resource_name != "Material_0":
					continue
				var active := mesh.get_active_material(surface) as BaseMaterial3D
				assert(is_equal_approx(active.albedo_color.r, source.albedo_color.r * 0.72))
				assert(active.albedo_texture == source.albedo_texture)
				graded_surfaces += 1
		assert(graded_surfaces > 0)
		var clip: AnimationPlayer = field.actor_animation_player(key)
		combat._camera.position = field.cell_to_world(unit.position) - Vector2(0, 60)
		combat._camera.zoom = Vector2.ONE * combat._close_zoom()
		combat._camera.force_update_scroll()
		for action: String in ACTION_CLIPS:
			var toward: Vector2 = field.cell_to_world(unit.position + Vector2i.RIGHT)
			token.play_action(action, toward)
			field.sync_environment_actor(combat._unit_tokens, key)
			var expected: String = ACTION_CLIPS[action]
			if clip == null or clip.assigned_animation != expected:
				push_error("Missing native recruit action: " + str(unit.visual_asset) + "/" + expected)
				return false
			clip.advance(0.0)
			clip.seek(minf(.22, clip.current_animation_length), true)
			if action == "fire" and not field.weapon_muzzle_position(key, combat._unit_tokens).is_finite():
				push_error("Robot recruit weapon muzzle unavailable")
				return false
			clip.pause()
			await process_frame
			await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_png(output.path_join("%s-%s.png" % [unit.visual_asset, action])) != OK:
				return false
			print("NATIVE_ROBOT_RECRUIT ", unit.visual_asset, " ", expected)
	if count != 2:
		push_error("Expected two recruited robot chassis")
		return false
	return await verify_robot_recruit_damage(combat, output)


func verify_robot_recruit_damage(combat, output: String) -> bool:
	var field = combat._battlefield
	var reduced := bool(combat.handoff.get("accessibility", {}).get("reduced_motion", false))
	for index in combat.player_units.size():
		var unit: Dictionary = combat.player_units[index]
		if not str(unit.visual_asset).begins_with("robot_recruit_"):
			continue
		var key := "p%d" % index
		var occupied: Array[Vector2i] = []
		occupied.assign(combat.player_units.map(func(ally: Dictionary): return ally.position))
		var start: Vector2i = unit.position
		var adjacent := Vector2i(-1, -1)
		for cell: Vector2i in field.reachable_cells(start, 1, occupied):
			if (absi(cell.x - start.x) + absi(cell.y - start.y) == 1
					and field.has_los(start, cell, []) and cell != combat.objective.get("cell", Vector2i(-1, -1))):
				adjacent = cell
				break
		if adjacent.x < 0:
			push_error("No adjacent target cell for " + unit.name)
			return false
		combat.enemy_units[0].merge({"position": adjacent, "hp": 100, "max_hp": 100}, true)
		combat._spawn_all_tokens()
		combat._activate_player_from_portrait(index)
		combat._sync_display()
		field.sync_environment_actors(combat._unit_tokens, key)
		combat._camera.position = field.cell_to_world(start).lerp(field.cell_to_world(adjacent), .5) - Vector2(0, 60)
		combat._camera.zoom = Vector2.ONE * combat._close_zoom()
		combat._camera.force_update_scroll()
		for action in ["Rifle Burst", "Silent Kill"]:
			var hp := int(combat.enemy_units[0].hp)
			var ap := int(unit.ap)
			var kind: String = combat._action_type(action)
			var chance: float = combat._player_hit_chance(unit, combat.enemy_units[0], kind, action)
			var hit_seed := -1
			for candidate in range(100):
				seed(candidate)
				if randf() * 100.0 < chance:
					hit_seed = candidate
					break
			if hit_seed < 0:
				push_error("No reproducible hit roll for " + action)
				return false
			combat._on_action_pressed(action)
			seed(hit_seed)
			combat._on_unit_clicked(0, true)
			var cost: int = combat._action_ap_cost(action)
			var remaining := int(combat.enemy_units[0].hp)
			if int(combat.player_units[index].ap) != ap - cost or remaining >= hp:
				push_error("%s did not resolve %s: %s" % [unit.name, action, combat.status_line])
				return false
			var clip: AnimationPlayer = field.actor_animation_player(key)
			field.sync_environment_actor(combat._unit_tokens, key)
			var expected_clip := "Shoot" if kind == "FIRE" else "Melee"
			if (kind != "FIRE" or not reduced) and (clip == null or clip.assigned_animation != expected_clip):
				push_error("Resolved attack did not play " + expected_clip)
				return false
			var pending_melee := kind == "MELEE" and not reduced
			var target = combat._unit_tokens.e0
			if pending_melee and (target.displayed_hp() != hp or not is_equal_approx(clip.get_playing_speed(), 1.6)):
				push_error("Robot melee feedback appeared before contact")
				return false
			if reduced and target.displayed_hp() != remaining:
				push_error("Reduced motion deferred the robot attack feedback")
				return false
			if kind == "FIRE" and not reduced:
				var muzzle: Vector2 = field.weapon_muzzle_position(key, combat._unit_tokens)
				if not muzzle.is_finite() or not combat._visual_fx.effects.any(func(effect: Dictionary):
						return (effect.kind == "fire" and effect.from.is_equal_approx(muzzle)
							and effect.to.is_equal_approx(field.actor_body_center("e0")))):
					push_error("Rifle effect does not follow the native muzzle and target")
					return false
			await process_frame
			await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_png(output.path_join("%s-resolved-%s.png" % [unit.visual_asset, kind])) != OK:
				return false
			print("NATIVE_ROBOT_RECRUIT_DAMAGE ", unit.visual_asset, " ", action, " PA=", cost, " HP=", hp, " -> ", remaining)
			if pending_melee:
				var deadline := Time.get_ticks_msec() + 1200
				while target.displayed_hp() == hp and Time.get_ticks_msec() < deadline:
					await process_frame
				if absf(clip.current_animation_position - .633333) > .14:
					push_error("Robot hit did not coincide with its melee contact pose")
					return false
				print("NATIVE_ROBOT_MELEE_CONTACT ", unit.visual_asset, " clip_time=", clip.current_animation_position)
				await RenderingServer.frame_post_draw
				if root.get_texture().get_image().save_png(output.path_join("%s-melee-contact.png" % unit.visual_asset)) != OK:
					return false
			else:
				await create_timer(.55).timeout
			if combat._unit_tokens.e0.displayed_hp() != remaining:
				push_error("Displayed health did not finish resolving " + action)
				return false
	return true


func capture_chassis_impacts(combat, output: String) -> void:
	var field = combat._battlefield
	var view := root.get_visible_rect()
	for y: float in [view.position.y + 4.0, view.get_center().y, view.end.y - 4.0]:
		check_health_stack(combat, Vector2(view.get_center().x, y))
	var captured := []
	for index in combat.player_units.size():
		var target: Dictionary = combat.player_units[index]
		if target.visual_asset not in ["power_armor", "power_armor_heavy", "robot_combat", "robot_support"]:
			continue
		var key := "p%d" % index
		var before: int = target.hp
		var chance: float = combat._enemy_hit_chance(0, index, "FIRE", 70.0)
		var hit_seed := -1
		for candidate in range(100):
			seed(candidate)
			if randf() * 100.0 < chance:
				hit_seed = candidate
				break
		assert(hit_seed >= 0)
		combat._activate_player_from_portrait(index)
		combat._camera.zoom = Vector2.ONE * combat._close_zoom()
		combat._camera.force_update_scroll()
		await RenderingServer.frame_post_draw
		seed(hit_seed)
		combat._enemy_attack(0, index, "elite")
		assert(target.hp == before - 7)
		var deadline := Time.get_ticks_msec() + 1500
		var impact := {}
		while impact.is_empty() and Time.get_ticks_msec() < deadline:
			await RenderingServer.frame_post_draw
			for effect: Dictionary in combat._visual_fx.effects:
				if effect.kind == "impact_metal":
					impact = effect
					break
		assert(not impact.is_empty() and impact.to.is_equal_approx(field.actor_body_center(key)))
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(target.visual_asset + ".png")) == OK)
		captured.append(target.visual_asset)
		await create_timer(0.35).timeout
	assert(captured.size() >= 3)
	print("NATIVE_CHASSIS_IMPACTS_PASS ", captured)


func check_health_stack(combat, stack_at: Vector2) -> void:
	var field = combat._battlefield
	var saved_positions := {}
	for index in combat.player_units.size():
		var key := "p%d" % index
		var token = combat._unit_tokens[key]
		saved_positions[key] = token.position
		var transform: Transform2D = token.get_global_transform_with_canvas()
		var center: Vector2 = transform * token._health_bar_rect(false).get_center()
		token.position += transform.affine_inverse().basis_xform(stack_at - center)
	field._layout_native_health_bars()
	var placed: Array[Rect2] = []
	for key in saved_positions:
		var token = combat._unit_tokens[key]
		var bar: Rect2 = token.get_global_transform_with_canvas() * token._health_bar_rect()
		assert(root.get_visible_rect().encloses(bar), "Stacked health bar leaves the viewport")
		assert(not placed.any(func(other: Rect2): return bar.intersects(other)), "Squad health bars overlap")
		placed.append(bar)
		token.position = saved_positions[key]
	field._layout_native_health_bars()
	print("NATIVE_CHASSIS_HEALTH_STACK_PASS ", placed.size(), " at y=", stack_at.y)


func capture_recovery_wreck(combat, output: String) -> void:
	var field = combat._battlefield
	var wrecks: Array = combat.vehicle_units.filter(func(unit: Dictionary): return unit.get("recovery_wreck", false))
	assert(wrecks.size() == 1)
	var wreck: Dictionary = wrecks[0]
	var cell: Vector2i = wreck.position
	var marker: Vector2i = combat.objective.cell
	assert(not field.is_wall(cell) and cell != marker)
	var key := "v%d" % combat.vehicle_units.find(wreck)
	var token = combat._unit_tokens[key]
	var expected: String = {
		"sm_act1_recon": "vehicle_aerial_military_05_attack_hover_drone_crashed",
		"sm_act2_drone": "vehicle_aerial_military_09_electronic_warfare_drone_crashed",
	}[combat.handoff.mission.id]
	var actor: Node3D = field._actor_models[key].model
	assert(actor.get_meta("catalogue_model_key") == "individual/" + expected)
	assert(not actor.has_meta("animation_player") and not token.model_body_visible)
	assert(token.visible == combat._explored_cells.has(cell))
	combat._explored_cells[cell] = true
	combat._sync_display()
	assert(token.visible)
	combat._camera.position = field.cell_to_world(cell)
	combat._camera.force_update_scroll()
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join(expected + ".png")) == OK)
	print("NATIVE_RECOVERY_WRECK_PASS ", expected, " cell=", cell, " objective=", marker)
	var checkpoint := preload("res://scripts/tactical_checkpoint.gd")
	combat.handoff["session"] = {"session_id": "wreck-fixture", "mission_id": combat.handoff.mission.id,
		"handoff_fingerprint": "wreck-fixture"}
	var snapshot := checkpoint.capture(combat)
	assert(checkpoint.validate(snapshot, combat).is_empty())
	var legacy := snapshot.duplicate(true)
	legacy.state.erase("explored_cells")
	assert(checkpoint.validate(legacy, combat).is_empty())
	var malformed := snapshot.duplicate(true)
	malformed.state.explored_cells.append([-1, 0])
	assert(checkpoint.validate(malformed, combat) == "Invalid explored cell")
	var payload: Dictionary = combat.handoff.duplicate(true)
	payload["resume_snapshot"] = snapshot
	var path := output.path_join("resume-handoff.json")
	assert(preload("res://scripts/session_mailbox.gd").publish(path, payload))
	combat.queue_free()
	await process_frame
	var resumed = load("res://scenes/combat_mission_ui.tscn").instantiate()
	resumed.handoff_path = path
	root.add_child(resumed)
	await create_timer(.15).timeout
	assert(resumed.battle_started and resumed._recovery_error.is_empty())
	assert(resumed.objective.cell == marker and resumed._explored_cells.has(cell))
	var restored: Array = resumed.vehicle_units.filter(func(unit: Dictionary): return unit.get("recovery_wreck", false))
	assert(restored.size() == 1 and restored[0].position == cell and restored[0].visual_asset == expected)
	assert(resumed._unit_tokens[key].visible)
	print("NATIVE_RECOVERY_WRECK_RESUME_PASS ", expected)


func capture_flooded_wreck_surfaces(combat, output: String) -> void:
	assert(str(combat.handoff.map.path).ends_with("/wasteland_city_04_flooded_civic_square.png"))
	var field = combat._battlefield
	var visible_cells := {}
	for row in field.GRID_ROWS:
		for column in field.GRID_COLS:
			visible_cells[Vector2i(column, row)] = true
	field.set_fog(visible_cells, {})
	var wrecks := {
		"car_w": Vector2(127, 170), "car_e": Vector2(774, 138),
		"car_e2": Vector2(799, 279), "car_s": Vector2(592, 397),
		"wreck_n": Vector2(413, 66), "southwest_curb": Vector2(116, 400),
		"north_curb": Vector2(599, 98),
	}
	combat._camera.zoom = Vector2.ONE * combat._close_zoom()
	for id: String in wrecks:
		combat._camera.position = field.uv_to_world(wrecks[id] / Vector2(960, 540))
		combat._camera.force_update_scroll()
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("wreck-" + id + ".png")) == OK)
	print("NATIVE_FLOODED_WRECK_SURFACES_CAPTURED ", wrecks.size())


func capture_squad_angles(combat, output: String) -> void:
	var field = combat._battlefield
	var initial: int = field.environment_quarter_turns
	var rotate := InputEventKey.new()
	rotate.keycode = KEY_E
	rotate.pressed = true
	var positions: Array[Vector2i] = []
	for unit in combat.player_units:
		positions.append(unit.position)
	for step in range(4):
		var angle := posmod(initial + step, 4)
		assert(field.environment_quarter_turns == angle)
		combat._frame_squad()
		combat._camera.force_update_scroll()
		await process_frame
		await RenderingServer.frame_post_draw
		for index in positions.size():
			assert(combat.player_units[index].position == positions[index])
		assert(root.get_texture().get_image().save_png(output.path_join("squad-angle-%d.png" % angle)) == OK)
		print_cutaway_groups(field, "squad-angle-%d" % angle)
		combat._gui_input(rotate)
	assert(field.environment_quarter_turns == initial)


func measure_native_fog(field) -> void:
	var viewport: SubViewport = field._environment_view
	var rid := viewport.get_viewport_rid()
	var overlay := viewport.get_camera_3d().get_node("NativeFogOverlay") as MeshInstance3D
	var fog: ImageTexture = field._native_fog
	RenderingServer.viewport_set_measure_render_time(rid, true)
	for native_fog: bool in [false, true, true, false]:
		overlay.visible = native_fog
		field._native_fog = fog if native_fog else null
		field.queue_redraw()
		for warmup in range(24):
			await RenderingServer.frame_post_draw
		var gpu: Array[float] = []
		var frames: Array[float] = []
		var previous := Time.get_ticks_usec()
		for frame in range(120):
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			frames.append((now - previous) / 1000.0)
			previous = now
			var elapsed := RenderingServer.viewport_get_measured_render_time_gpu(rid)
			if elapsed > 0.0:
				gpu.append(elapsed)
		gpu.sort()
		frames.sort()
		print("NATIVE_FOG_COST enabled=", native_fog, " viewport=", viewport.size,
			" median_frame_ms=", frames[60], " p95_frame_ms=", frames[113],
			" median_viewport_gpu_ms=", gpu[gpu.size() >> 1] if not gpu.is_empty() else "unavailable")
	overlay.show()
	field._native_fog = fog
	field.queue_redraw()
	RenderingServer.viewport_set_measure_render_time(rid, false)


func check_native_depth_fog(field) -> void:
	var viewport: SubViewport = field._environment_view
	var camera := viewport.get_camera_3d()
	var probes: Array[MeshInstance3D] = []
	var cells := [Vector2i(16, 11), Vector2i(19, 11)]
	for cell: Vector2i in cells:
		var probe := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.65, 0.25, 0.65)
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.albedo_color = Color(1.0, 0.0, 1.0)
		box.material = mat
		probe.mesh = box
		viewport.add_child(probe)
		probe.position = Vector3(cell.x - field.GRID_COLS * 0.5 + 0.5, 6.0,
			cell.y - field.GRID_ROWS * 0.5 + 0.5)
		probes.append(probe)
	field.set_fog({cells[0]: true}, {})
	for angle in range(4):
		await process_frame
		await RenderingServer.frame_post_draw
		var rendered := viewport.get_texture().get_image()
		for i in probes.size():
			var pixel := Vector2i(camera.unproject_position(probes[i].position))
			var red := rendered.get_pixelv(pixel).r
			assert(red > 0.8 if i == 0 else red < 0.4,
				"Elevated geometry must sample its own tactical cell at angle %d" % angle)
		field.rotate_environment(1)
	print("NATIVE_DEPTH_FOG_PASS")


func check_boundary_aircraft(combat, output: String) -> void:
	var field = combat._battlefield
	var index: int = combat.vehicle_units.find_custom(
		func(vehicle: Dictionary) -> bool: return vehicle.vehicle_key == "vehicle_agent_vtol")
	assert(index >= 0)
	var key := "v%d" % index
	var token = combat._unit_tokens[key]
	var model: Node3D = field._actor_models[key].model
	token.position = field.cell_to_world(Vector2i.ZERO)
	combat._camera.position = token.position
	combat._camera.force_update_scroll()
	field.sync_environment_actors(combat._unit_tokens, "")
	for player: AnimationPlayer in field._environment_view.find_children("*", "AnimationPlayer", true, false):
		player.pause()
	await RenderingServer.frame_post_draw
	var rendered := root.get_texture().get_image()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		mesh.layers = 0
	await RenderingServer.frame_post_draw
	var without_aircraft := root.get_texture().get_image()
	var canvas_to_world: Transform2D = field.get_global_transform_with_canvas().affine_inverse()
	var world_to_ground := Transform2D(field._u_axis, field._v_axis, field.iso_origin).affine_inverse()
	var screen_to_ground := world_to_ground * canvas_to_world
	var outside_pixels := 0
	for y in range(root.size.y / 3, root.size.y * 2 / 3, 3):
		for x in range(root.size.x / 3, root.size.x * 2 / 3, 3):
			var grid_uv := screen_to_ground * Vector2(x, y)
			if Rect2(Vector2.ZERO, Vector2.ONE).has_point(grid_uv):
				continue
			var pixel := rendered.get_pixel(x, y)
			var background := without_aircraft.get_pixel(x, y)
			if absf(pixel.r - background.r) + absf(pixel.g - background.g) + absf(pixel.b - background.b) > 0.18:
				outside_pixels += 1
	assert(outside_pixels > 30, "The arrival VTOL must render beyond the ground polygon")
	assert(rendered.save_png(output.path_join("boundary-aircraft.png")) == OK)
	print("NATIVE_BOUNDARY_AIRCRAFT_PASS samples=", outside_pixels)


func check_native_picking(combat) -> void:
	var field = combat._battlefield
	var camera: Camera3D = field._environment_view.get_camera_3d()
	var back: Node3D = field._actor_models.p0.model
	var front: Node3D = field._actor_models.p1.model
	var front_position := front.position
	var hidden: Array[Node3D] = []
	for entry: Dictionary in field._actor_models.values():
		var model: Node3D = entry.model
		if model != back and model != front and model.visible:
			hidden.append(model)
			model.hide()
	# A bounding box around a multi-legged chassis can center on empty space.
	var point := native_pick_mesh_center(back)
	var front_point := native_pick_mesh_center(front)
	var ray := camera.project_ray_normal(camera.unproject_position(point))
	var back_bounds: AABB = back.global_transform * back.get_meta("actor_bounds", AABB())
	var front_bounds: AABB = front.global_transform * front.get_meta("actor_bounds", AABB())
	var front_depth := back_bounds.size.length() + front_bounds.size.length() + 1.0
	front.global_position += point - ray * front_depth - front_point
	var world: Vector2 = field._environment_point_to_world(point)
	var screen: Vector2 = field.get_global_transform_with_canvas() * world
	# Move gives highlighted ground destinations priority over unit picking.
	var previous_action: String = combat.selected_action
	combat.selected_action = "Defend"
	assert(combat._pick_map_unit(screen) == field._actor_models.p1.token)
	field._actor_models.p1.token.hide()
	assert(combat._pick_map_unit(screen) == field._actor_models.p0.token)
	field._actor_models.p1.token.show()
	var original_meshes: Array = front.get_meta("pick_meshes")
	var separated_meshes: Array[MeshInstance3D] = []
	for side in [-1, 1]:
		var part := MeshInstance3D.new()
		part.mesh = BoxMesh.new()
		front.add_child(part)
		part.global_position = point - ray * front_depth + camera.global_basis.x * (2.0 * side)
		separated_meshes.append(part)
	front.set_meta("pick_meshes", separated_meshes)
	assert(combat._pick_map_unit(screen) == field._actor_models.p0.token,
		"A click between the front model's meshes should reach the rear combatant")
	front.set_meta("pick_meshes", original_meshes)
	for part in separated_meshes:
		part.hide()
		part.queue_free()
	front.position = front_position
	combat.selected_action = previous_action
	for model in hidden:
		model.show()
	print("NATIVE_DEPTH_PICK_PASS")


func native_pick_mesh_center(actor: Node3D) -> Vector3:
	var largest_volume := 0.0
	var center := actor.global_position
	for mesh: MeshInstance3D in actor.get_meta("pick_meshes", []):
		if not mesh.is_visible_in_tree() or mesh.mesh == null:
			continue
		var bounds := mesh.get_aabb()
		if bounds.get_volume() > largest_volume:
			largest_volume = bounds.get_volume()
			center = mesh.to_global(bounds.get_center())
	assert(largest_volume > 0.0)
	return center


func capture_individual_models(combat, output: String) -> void:
	var field = combat._battlefield
	var camera: Camera2D = combat._camera
	var original_position := camera.position
	var tokens: Array[Node2D] = []
	for index in combat.player_units.size():
		tokens.append(combat._unit_tokens["p%d" % index])
	for index in tokens.size():
		for slot in tokens.size():
			tokens[slot].visible = slot == index
		var key := "p%d" % index
		field.sync_environment_actors(combat._unit_tokens, key)
		var center: Vector2 = field.actor_body_center(key)
		assert(center.is_finite())
		camera.position = center
		camera.force_update_scroll()
		await RenderingServer.frame_post_draw
		var model_id: String = combat.player_units[index].visual_asset
		assert(root.get_texture().get_image().save_png(output.path_join(model_id + ".png")) == OK)
		if model_id == "vehicle_aerial_military_05_attack_hover_drone":
			var model: Node3D = field._actor_models[key].model
			var rotor := model.find_child("TaxiRotor_1", true, false) as Node3D
			assert(rotor != null)
			var before := rotor.basis
			await create_timer(.11).timeout
			await RenderingServer.frame_post_draw
			assert(not rotor.basis.is_equal_approx(before), "Rotor must turn in combat")
			assert(root.get_texture().get_image().save_png(output.path_join(model_id + "-spinning.png")) == OK)
	for token in tokens:
		token.show()
	camera.position = original_position
	camera.force_update_scroll()
	field.sync_environment_actors(combat._unit_tokens, "p0")


func check_robot_cutaway(combat, index: int, output: String) -> bool:
	var field = combat._battlefield
	var key := "p%d" % index
	var token = combat._unit_tokens[key]
	var model: Node3D = field._actor_models[key].model
	combat._on_unit_clicked(index, false)
	combat._execute_action("MOVE")
	var robot: Dictionary = combat.player_units[index]
	var destination: Vector2i = robot.position
	for cell: Vector2i in field.move_range_cells:
		if (cell - Vector2i(robot.position)).length_squared() == 1:
			destination = cell
			break
	assert(destination != robot.position, "Robot needs one free adjacent tile")
	var focus := model.position + Vector3.UP * 0.65
	var camera: Camera3D = field._environment_view.get_camera_3d()
	var origin := camera.project_ray_origin(camera.unproject_position(focus))
	var obstruction := origin.lerp(focus, 0.95) + camera.global_basis.x * 0.42
	var sample := Node3D.new()
	field._environment_view.add_child(sample)
	field._occluders.append({"group": sample, "bounds": [
		AABB(obstruction - Vector3.ONE * 0.05, Vector3.ONE * 0.1)]})
	field._update_environment_cutaway(focus)
	assert(sample.visible, "The central ray misses the lateral obstruction")
	field.sync_environment_actors(combat._unit_tokens, key)
	assert(not sample.visible, "Selecting the broad robot clears the lateral obstruction")
	var rotate := InputEventKey.new()
	rotate.keycode = KEY_E
	rotate.pressed = true
	var orientation: int = field.environment_quarter_turns
	combat._gui_input(rotate)
	await RenderingServer.frame_post_draw
	assert(field.environment_quarter_turns == posmod(orientation + 1, 4))
	assert(sample.visible, "Rotation restores scenery outside the new sightline")
	print_cutaway_groups(field, "rotated")
	assert(root.get_texture().get_image().save_png(output.path_join("robot-rotated.png")) == OK)
	rotate.keycode = KEY_Q
	combat._gui_input(rotate)
	await RenderingServer.frame_post_draw
	assert(field.environment_quarter_turns == orientation and not sample.visible,
		"Returning the camera reevaluates the obstruction")
	print_cutaway_groups(field, "selected")
	var other_index: int = (index + 1) % combat.player_units.size()
	combat._on_unit_clicked(other_index, false)
	await RenderingServer.frame_post_draw
	assert(sample.visible, "Selecting a different unit restores the robot's cutaway")
	combat._on_unit_clicked(index, false)
	combat._execute_action("MOVE")
	field._occluders.pop_back()
	sample.queue_free()
	var before: Vector2 = token.position
	var expected_ap: int = robot.ap - 1
	combat._move_active_unit_to(destination)
	assert(robot.position == destination and robot.ap == expected_ap)
	await create_timer(0.06).timeout
	await RenderingServer.frame_post_draw
	print_cutaway_groups(field, "moving")
	assert(root.get_texture().get_image().save_png(output.path_join("robot-move.png")) == OK)
	await create_timer(0.24).timeout
	assert(not token.is_moving() and token.position != before)
	print_cutaway_groups(field, "arrived")
	return true


func print_cutaway_groups(field, phase: String) -> void:
	print("CUTAWAY ", phase, " ", JSON.stringify(hidden_cutaway_groups(field)))


func hidden_cutaway_groups(field) -> PackedStringArray:
	var hidden: PackedStringArray = []
	for entry: Dictionary in field._occluders:
		var group: Node3D = entry.group
		if not group.visible and group.name.begins_with("Occludable_"):
			hidden.append(group.name)
	hidden.sort()
	return hidden


func write_cutaway_sweep(field, output: String) -> void:
	var result := {}
	for angle in range(4):
		for row in range(field.GRID_ROWS):
			for col in range(field.GRID_COLS):
				if field.is_wall(Vector2i(col, row)):
					continue
				var focus := Vector3(col + 0.5 - field.GRID_COLS * 0.5, 0.65,
					row + 0.5 - field.GRID_ROWS * 0.5)
				field._update_environment_cutaway(focus, 0.42)
				var hidden := hidden_cutaway_groups(field)
				if not hidden.is_empty():
					result["%d:%d,%d" % [angle, col, row]] = hidden
		field.rotate_environment(1)
	var file := FileAccess.open(output.path_join("cutaway-sweep.json"), FileAccess.WRITE)
	file.store_string(JSON.stringify(result))
