extends SceneTree

const NULL_MODEL := "agent_diverse_24_hooded_psion"

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected handoff JSON and evidence directory")
	var output := args[1]
	root.size = Vector2i(1920, 1080)
	var combat = load("res://scenes/combat_mission_ui.tscn").instantiate()
	combat.handoff_path = args[0]
	root.add_child(combat)
	await create_timer(0.25).timeout
	var field = combat._battlefield
	assert(field.has_environment_model())
	var index: int = combat.player_units.find_custom(func(unit): return unit.visual_asset == NULL_MODEL)
	assert(index >= 0)
	combat.active_player_index = index
	combat._sync_display()
	var key := "p%d" % index
	var token = combat._unit_tokens[key]
	var player: AnimationPlayer = field.actor_animation_player(key)
	assert(is_instance_valid(player) and not token.model_body_visible)
	var actor: Node3D = field._actor_models[key].model
	assert(float(actor.get_meta("walk_cycle_distance", 0.0)) > 0.0)
	var unit: Dictionary = combat.player_units[index]
	var origin: Vector2i = unit.position
	combat._camera.position = field.cell_to_world(origin)
	combat._camera.zoom = Vector2.ONE * combat._close_zoom()
	combat._camera.force_update_scroll()
	await capture(output, "idle")

	var ap: int = unit.ap
	var stress: int = unit.stress
	combat._apply_psi_focus()
	assert(unit.ap == ap - 1 and unit.stress < stress)
	await create_timer(0.12).timeout
	assert(player.current_animation == "PsiCast")
	await capture(output, "psi-focus")
	await create_timer(1.0).timeout

	var destination := origin
	for cell: Vector2i in field.move_range_cells:
		if abs(cell.x - origin.x) + abs(cell.y - origin.y) == 1 and not combat._is_cell_occupied(cell, index, -1):
			destination = cell
			break
	assert(destination != origin)
	ap = unit.ap
	combat._move_active_unit_to(destination)
	assert(unit.position == destination and unit.ap == ap - 1)
	var gait_advanced := false
	for _frame in range(12):
		await process_frame
		if player.assigned_animation == "Walk" and float(actor.get_meta("walk_phase", 0.0)) > 0.0:
			gait_advanced = true
			break
	assert(gait_advanced, "Walk must advance with movement on the tactical grid")
	await capture(output, "move")
	assert(player.assigned_animation == "Walk")
	await create_timer(0.60).timeout
	assert(token.position.distance_to(field.cell_to_world(destination)) < 1.0)

	token.play_action("hit")
	field.sync_environment_actor(combat._unit_tokens, key)
	assert(player.current_animation == "Hit")
	await capture(output, "hit")
	print("NATIVE_NULL_MOTION_PASS")
	quit()

func capture(output: String, phase: String) -> void:
	if DisplayServer.get_name() == "headless":
		return
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(output.path_join(phase + ".png")) == OK)
