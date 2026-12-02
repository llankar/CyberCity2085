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
	assert(args.size() == 2 or (args.size() == 3 and args[2] == "--reduced-motion"),
		"Expected catalogue, evidence directory and optional --reduced-motion")
	var reduced_motion := args.size() == 3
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
		"mission": {"title": "Multi-target impact", "starting_enemy_count": 3, "risk_level": 3},
		"support_assets": [{"id": "combat_robot", "name": "Combat Robot", "asset_type": "combat_robot", "hp": 200, "max_hp": 200, "action_points": 4, "visual_asset": "robot_combat"}],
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
	var enemies: Array[Dictionary] = []
	var roles := ACTORS.keys()
	for cell: Vector2i in board.reachable_cells(origin, 6):
		var distance := absi(cell.x - origin.x) + absi(cell.y - origin.y)
		if distance < 2 or distance > 4 or not board.has_los(origin, cell, []):
			continue
		var role: String = roles[enemies.size()]
		var unit: Dictionary = scene.enemy_units[0].duplicate(true)
		unit.merge({"position": cell, "enemy_subtype": role, "enemy_theme": "", "visual_asset": ACTORS[role]}, true)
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
	for cell: Vector2i in board.reachable_cells(origin, 6):
		if scene._player_visible_cells.has(cell) and enemies.all(func(unit: Dictionary):
			return absi(cell.x - unit.position.x) + absi(cell.y - unit.position.y) <= 2):
			target = cell
			break
	assert(target.x >= 0)
	var hp_before: Array = enemies.map(func(unit: Dictionary): return unit.hp)
	var ap_before: int = scene.player_units[0].ap
	scene.selected_action = "Missile Salvo"
	scene._apply_missile_salvo(target)
	assert(scene._visual_fx.effects.any(func(effect: Dictionary): return effect.kind == "salvo_rocket") == not reduced_motion)
	assert(scene._visual_fx.effects.any(func(effect: Dictionary):
		return effect.kind == "explosion" and (effect.age < 0) == not reduced_motion))
	for index in enemies.size():
		assert(enemies[index].hp < hp_before[index])
		var token = scene._unit_tokens["e%d" % index]
		assert(not is_instance_valid(token._feedback_label))
		assert(token._pending_hits == (1 if reduced_motion else 0))
	if not reduced_motion:
		await create_timer(0.10).timeout
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("flight.png")) == OK)
		await create_timer(0.18).timeout
	await process_frame
	await process_frame
	await RenderingServer.frame_post_draw
	var launcher: Node3D = board._actor_models.p0.model
	var player: AnimationPlayer = launcher.get_meta("animation_player")
	assert(player.current_animation == "Shoot")
	assert(board._actor_scenes.get("individual/robot_combat") != null)
	var bounds: Array[Rect2] = []
	for i in enemies.size():
		assert(enemies[i].hp < hp_before[i] and enemies[i].hp > 0)
		var label: Label = scene._unit_tokens["e%d" % i]._feedback_label
		assert(is_instance_valid(label) and label.is_visible_in_tree())
		var rect := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.get_combined_minimum_size())
		assert(not bounds.any(func(other: Rect2): return other.intersects(rect)))
		bounds.append(rect)
	assert(scene.player_units[0].ap == ap_before - scene._action_ap_cost("Missile Salvo"))
	assert(root.get_texture().get_image().save_png(output.path_join("salvo.png")) == OK)
	print("NATIVE_ROBOT_SALVO_PASS ", bounds)
	quit()

