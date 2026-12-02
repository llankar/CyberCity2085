extends SceneTree

const ATTACKS := ["Katana Slash", "Precision Shot", "Mind Spike", "Plasma Burst"]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected handoff and output")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == ATTACKS.size())
	var hostile: Dictionary = scene.enemy_units[0]
	var rook: Dictionary = scene.player_units[0]
	var origin: Vector2i = rook.position
	var enemy_cell := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, 12):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) == 10 and board.has_los(origin, cell, []):
			enemy_cell = cell
			break
	assert(enemy_cell.x >= 0)
	for index in range(1, scene.player_units.size()):
		scene.player_units[index].hp = 0
	rook.merge({"hp": 50, "max_hp": 50, "defense": 0}, true)
	hostile.merge({"name": "Precision specialist", "position": enemy_cell, "hp": 70, "max_hp": 70,
		"enemy_subtype": "elite", "enemy_theme": "corp_37_robot", "visual_asset": "enemy_corp_37_robot_elite"}, true)
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	seed(1)

	assert(board._actor_scenes.get("individual/enemy_corp_37_robot_elite") != null)
	assert(await enemy_phase(scene))
	assert(hostile.precision_lock == [0, origin.x, origin.y])
	assert(rook.hp == 50 and scene._hud.precision_targets.has(0))
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1].path_join("precision-lock.png")) == OK)
	var occupied: Array[Vector2i] = [enemy_cell]
	var steps: Array[Vector2i] = board.reachable_cells(origin, 1, occupied)
	assert(not steps.is_empty())
	scene._execute_action("Move")
	scene._on_cell_clicked(steps[0])
	assert(rook.position == steps[0] and scene._hud.precision_targets.is_empty())
	assert(await enemy_phase(scene))
	assert(not hostile.has("precision_lock"))
	print("NATIVE_PRECISION_COUNTERPLAY_PASS distance=10 hp_after=", rook.hp)
	quit()


func enemy_phase(scene) -> bool:
	var turn: int = scene.turn_number
	scene._execute_action("END TURN")
	scene._execute_action("END TURN")
	assert(scene.turn_side == "enemy")
	var deadline := Time.get_ticks_msec() + 5000
	while scene.turn_number == turn and Time.get_ticks_msec() < deadline:
		await process_frame
	return scene.turn_side == "player" and scene.turn_number == turn + 1
