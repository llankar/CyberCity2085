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
	assert(args.size() == 2 or (args.size() == 3 and args[2] in ["--finish", "--edge", "--compare", "--long-claw"]),
		"Expected starter handoff, evidence directory and optional --finish, --edge, --compare or --long-claw")
	root.size = Vector2i(1920, 1080)
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = args[0]
	root.add_child(combat)
	await create_timer(0.25).timeout
	var board = combat._battlefield
	assert(board.has_environment_model())
	var actor_root := OS.get_environment("CYBERCITY_TEST_ACTOR_ROOT")
	if not actor_root.is_empty():
		board._actor_root = actor_root
		board._actor_scenes.clear()
	var shooter: Dictionary = combat.player_units[1]
	var origin: Vector2i = shooter.position
	var target_cell := Vector2i(-1, -1)
	for cell: Vector2i in board.reachable_cells(origin, 6):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) == 5 and board.has_los(origin, cell, []) 				and not combat.player_units.any(func(unit: Dictionary): return unit.position == cell):
			target_cell = cell
			break
	assert(target_cell.x >= 0)
	if "--finish" in args:
		await check_finishing_shot(combat, target_cell, args[1])
		quit()
		return
	var mode := args[2] if args.size() == 3 else ""
	var enemies: Array = [ENEMIES[2]] if mode == "--long-claw" else ENEMIES
	for id: String in enemies:
		if not await check_hit(combat, target_cell, id, args[1], mode):
			quit(1)
			return
	print("NATIVE_ENEMY_HIT_BATCH_PASS")
	quit()


func check_hit(combat, target_cell: Vector2i, id: String, output: String, mode: String) -> bool:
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
	if mode == "--long-claw":
		await create_timer(0.65).timeout
	if mode == "--compare":
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join(id + "-idle.png")) == OK)
	seed(1)
	combat._on_unit_clicked(0, true)
	assert(enemy.hp == 59 and combat.player_units[1].ap == 2)
	assert(animation.current_animation == "Idle")
	if mode == "--long-claw":
		await create_timer(0.65).timeout
	var token = combat._unit_tokens.e0
	if mode == "--edge":
		combat._camera.force_update_scroll()
		var canvas: Transform2D = token.get_canvas_transform()
		var bar_center: Vector2 = token.get_global_transform_with_canvas() * token._health_bar_rect().get_center()
		combat._camera.position += canvas.affine_inverse().basis_xform(bar_center - Vector2(-4, 225))
		combat._camera.force_update_scroll()
	var deadline := Time.get_ticks_msec() + 2000
	while animation.current_animation != "Hit" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(animation.current_animation == "Hit")
	var impacts: Array = combat._visual_fx.effects.filter(
		func(effect: Dictionary): return effect.kind in ["impact_metal", "impact_organic"])
	assert(not impacts.is_empty())
	assert(impacts.back().to.is_equal_approx(board.actor_body_center("e0")))
	await create_timer(0.10).timeout
	await RenderingServer.frame_post_draw
	if mode == "--edge":
		var bar: Rect2 = token.get_global_transform_with_canvas() * token._health_bar_rect()
		var label: Label = token._feedback_label
		assert(is_instance_valid(label) and label.text == "-11")
		var bounds := label.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, label.get_combined_minimum_size())
		var view := root.get_visible_rect()
		assert(view.intersects(bar) and not view.has_point(bar.get_center()))
		assert(view.grow(-5.0).encloses(bounds), "Impact text retains a margin for its outline")
	assert(root.get_texture().get_image().save_png(output.path_join(id + ".png")) == OK)
	deadline = Time.get_ticks_msec() + 2000
	while animation.current_animation != "Idle" and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(animation.current_animation == "Idle")
	print("NATIVE_ENEMY_HIT ", id, " damage=11 clip=Hit return=Idle")
	return true


func check_finishing_shot(combat, target_cell: Vector2i, output: String) -> void:
	combat.objective = {"type": "eliminate", "progress_needed": 1}
	for index in range(1, combat.enemy_units.size()):
		combat.enemy_units[index].hp = 0
	var enemy: Dictionary = combat.enemy_units[0]
	enemy.merge({"position": target_cell, "hp": 3, "max_hp": 13, "visual_asset": ENEMIES[0]}, true)
	combat._spawn_all_tokens()
	combat._sync_display()
	combat._on_unit_clicked(1, false)
	combat._execute_action("Precision Shot")
	var board = combat._battlefield
	board.sync_environment_actors(combat._unit_tokens, "p1")
	var actor: Node3D = board._actor_models.e0.model
	var token = combat._unit_tokens.e0
	var animation := actor.get_meta("animation_player") as AnimationPlayer
	combat._camera.position = token.position
	combat._camera.force_update_scroll()
	var result_path := output.path_join("confirmed.json")
	var prepared_path := output.path_join("prepared.json")
	var snapshot_path := output.path_join("snapshot.json")
	combat.handoff["session"] = {
		"session_id": "native-final-shot", "mission_id": "final-shot",
		"result_path": result_path, "prepared_path": prepared_path,
		"snapshot_path": snapshot_path,
	}
	seed(1)
	combat._on_unit_clicked(0, true)
	assert(enemy.hp == 0 and combat.player_units[1].ap == 2)
	assert(token.displayed_hp() == 3 and not token._death and not combat.battle_ended)
	assert(combat.turn_side == "ended")
	var saw_impact := false
	for frame in range(180):
		await RenderingServer.frame_post_draw
		if combat.battle_ended:
			break
		assert(not FileAccess.file_exists(prepared_path) and not FileAccess.file_exists(result_path))
		assert(not FileAccess.file_exists(snapshot_path))
		if animation.current_animation == "Death":
			assert(token.displayed_hp() == 0 and actor.visible and not combat._results.visible)
			if not saw_impact:
				assert(root.get_texture().get_image().save_png(output.path_join("death-before-victory.png")) == OK)
				saw_impact = true
	assert(saw_impact and combat.battle_ended and combat._results.visible)
	assert(not FileAccess.file_exists(snapshot_path) and not FileAccess.file_exists(result_path))
	var prepared: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(prepared_path))
	assert(prepared.phase == "prepared" and prepared.outcome == "victory")
	combat._results._on_extract()
	var confirmed: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(result_path))
	prepared.phase = "confirmed"
	prepared.erase("music_playback")
	confirmed.erase("music_playback")
	assert(prepared == confirmed and confirmed.session_id == "native-final-shot")
	print("NATIVE_FINAL_PLAYER_SHOT_PASS")
