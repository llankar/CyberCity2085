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
		"mission": {"title": "Mixed enemy phase", "starting_enemy_count": 3, "risk_level": 3},
		"support_assets": [{"id": "phantom", "name": "Phantom", "asset_type": "support_robot", "hp": 200, "max_hp": 200, "visual_asset": "robot_support"}],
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
	var drone: Node3D = board._actor_models.p0.model
	var recipient = scene._unit_tokens.p0
	assert(board._actor_scenes.get("individual/robot_support") != null)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for sample in 3:
		seed(1)
		var frames: Array[float] = []
		var start := Time.get_ticks_usec()
		var last := start
		var dispatch := 0
		var observed_pending_hp := false
		var turn: int = scene.turn_number
		scene._end_player_turn()
		assert(is_equal_approx(scene.enemy_turn_timer, 0.45))
		while scene.turn_number == turn and Time.get_ticks_usec() - start < 5000000:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			frames.append((now - last) / 1000.0)
			last = now
			if dispatch == 0 and scene.enemy_turn_timer <= 0.0:
				dispatch = now
			if recipient.pending_impact_damage > 0:
				var tactical_hp := int(scene.player_units[0].hp)
				var displayed_hp: int = scene._hud._displayed_player_hp(0)
				assert(displayed_hp > tactical_hp and displayed_hp == recipient.displayed_hp())
				observed_pending_hp = true
		assert(dispatch > start and scene.turn_number == turn + 1)
		assert(scene.player_units[0].hp < 200)
		assert(observed_pending_hp == not reduced_motion and recipient.pending_impact_damage == 0)
		assert(scene._hud._displayed_player_hp(0) == scene.player_units[0].hp)
		frames.sort()
		print("PHASE ", sample, " duration_ms=", (last-start)/1000.0,
			" dispatch_ms=", (dispatch-start)/1000.0,
			" presentation_ms=", (last-dispatch)/1000.0,
			" p95_frame_ms=", frames[ceili(frames.size()*.95)-1],
			" max_frame_ms=", frames.back(), " HP=", scene.player_units[0].hp)
	quit()
