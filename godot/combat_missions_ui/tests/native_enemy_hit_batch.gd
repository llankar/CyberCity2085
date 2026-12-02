extends SceneTree

const ENEMIES := [
	"enemy_mutant_04_four_arm_brawler",
	"enemy_raider_14_armored_queen",
	"enemy_starver_20_long_claw",
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected starter handoff and evidence directory")
	root.size = Vector2i(1920, 1080)
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = args[0]
	root.add_child(combat)
	await create_timer(0.25).timeout
	var board = combat._battlefield
	assert(board.has_environment_model())
	var shooter: Dictionary = combat.player_units[1]
	var origin: Vector2i = shooter.position
	var target_cell := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, 6):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) == 5 and board.has_los(origin, cell, []) 				and not combat.player_units.any(func(unit: Dictionary): return unit.position == cell):
			target_cell = cell
			break
	assert(target_cell.x >= 0)
	for id: String in ENEMIES:
		if not await check_hit(combat, target_cell, id, args[1]):
			quit(1)
			return
	print("NATIVE_ENEMY_HIT_BATCH_PASS")
	quit()


func check_hit(combat, target_cell: Vector2i, id: String, output: String) -> bool:
	var enemy: Dictionary = combat.enemy_units[0]
	enemy.merge({"position": target_cell, "hp": 70, "max_hp": 70, "visual_asset": id}, true)
	combat.player_units[1].ap = 4
	combat._spawn_all_tokens()
	combat._sync_display()
	combat._on_unit_clicked(1, false)
	combat._execute_action("Precision Shot")
	var board = combat._battlefield
	board.sync_environment_actors(combat._unit_tokens, "p1")
	assert(board._actor_scenes.get("individual/" + id) != null)
	var actor: Node3D = board._actor_models.e0.model
	var animation := actor.get_meta("animation_player") as AnimationPlayer
	assert(animation.current_animation == "Idle")
	combat._camera.position = combat._unit_tokens.e0.position
	combat._camera.force_update_scroll()
	seed(1)
	combat._on_unit_clicked(0, true)
	assert(enemy.hp == 59 and combat.player_units[1].ap == 2)
	assert(animation.current_animation == "Idle")
	var deadline := Time.get_ticks_msec() + 2000
	while animation.current_animation != "Hit" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(animation.current_animation == "Hit")
	await create_timer(0.10).timeout
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join(id + ".png")) == OK)
	deadline = Time.get_ticks_msec() + 2000
	while animation.current_animation != "Idle" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(animation.current_animation == "Idle")
	print("NATIVE_ENEMY_HIT ", id, " damage=11 clip=Hit return=Idle")
	return true
