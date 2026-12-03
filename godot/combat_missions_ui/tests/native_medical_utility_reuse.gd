extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2, "Expected handoff JSON and evidence directory")
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	scene._start_combat("medical utility regression")
	var field = scene._battlefield
	assert(field.has_environment_model() and scene.battle_started)
	var patient: Dictionary = scene.player_units[0]
	assert("Trauma Patch" in patient.available_actions)
	scene.active_player_index = 0
	scene._sync_display()
	scene._camera.position = field.cell_to_world(patient.position) - Vector2(0, 60)
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	scene._camera.force_update_scroll()
	await create_timer(.3).timeout
	var hp: int = patient.hp
	var ap: int = patient.ap
	var turn: int = scene.turn_number
	scene._on_action_pressed("Trauma Patch")
	assert(patient.hp == hp + 12 and patient.ap == ap - 1)
	await RenderingServer.frame_post_draw
	assert(root.get_texture().get_image().save_png(args[1].path_join("treatment.png")) == OK)
	for repeat in range(3):
		scene._on_action_pressed("Trauma Patch")
	assert(patient.hp == hp + 12 and patient.ap == ap - 1)
	assert("already used" in scene._hud._action_btns["Trauma Patch"].tooltip_text)
	scene._end_player_turn()
	var deadline := Time.get_ticks_msec() + 4000
	while scene.turn_number == turn and Time.get_ticks_msec() < deadline:
		await process_frame
	assert(scene.turn_number == turn + 1 and scene.turn_side == "player")
	assert(patient.hp > 0 and patient.max_hp - patient.hp >= 12)
	scene._on_unit_clicked(0, false)
	hp = patient.hp
	ap = patient.ap
	scene._on_action_pressed("Trauma Patch")
	assert(patient.hp == hp + 12 and patient.ap == ap - 1)
	assert(patient.medical_utility_turn == scene.turn_number)
	print("NATIVE_MEDICAL_UTILITY_REUSE_PASS")
	quit()
