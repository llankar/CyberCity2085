extends SceneTree

const ATTACKS := ["Katana Slash", "Precision Shot", "Mind Spike", "Plasma Burst"]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() in [2, 4] or (args.size() == 5 and args[4] == "--approach"),
		"Expected handoff and output, optionally followed by seed, hostile subtype and --approach")
	var roll_seed := int(args[2]) if args.size() >= 4 else 2086
	var subtype := args[3] if args.size() >= 4 else "grunt"
	var approach := args.size() == 5
	assert(subtype in ["grunt", "psi", "sniper"])
	root.size = Vector2i(1920, 1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(0.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model() and scene.player_units.size() == ATTACKS.size())
	var actor_root := OS.get_environment("CYBERCITY_TEST_ACTOR_ROOT")
	if not actor_root.is_empty():
		board._actor_root = actor_root
		board._actor_scenes.clear()
		board.sync_environment_actors({}, "")
	var hostile: Dictionary = scene.enemy_units[0]
	var origin: Vector2i = scene.player_units[0].position
	var occupied: Array[Vector2i] = []
	for unit: Dictionary in scene.player_units:
		occupied.append(unit.position)
	var neighbors: Array[Vector2i] = board.reachable_cells(origin, 1, occupied)
	assert(not neighbors.is_empty())
	var enemy_cell: Vector2i = neighbors[0]
	var melee_cell := origin
	if approach:
		for cell: Vector2i in board.reachable_cells(origin, 3, occupied):
			var offset := cell - origin
			if absi(offset.x) + absi(offset.y) != 3:
				continue
			var route: Array[Vector2i] = board.find_path(origin, cell, occupied)
			if route.size() == 4:
				enemy_cell = cell
				melee_cell = route[2]
				break
		assert(melee_cell != origin, "The fixture needs an accessible two-step melee approach")
	hostile.merge({"position": enemy_cell, "hp": 70, "max_hp": 70,
		"enemy_theme": "", "enemy_subtype": subtype, "visual_asset": "enemy_" + subtype}, true)
	if scene.unit_textures.has("enemy_grunt") and not scene.unit_textures.has("enemy_" + subtype):
		scene.unit_textures["enemy_" + subtype] = scene.unit_textures["enemy_grunt"]
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	board.sync_environment_actors(scene._unit_tokens, "p0")
	if not actor_root.is_empty():
		for key: String in ["p0", "p1", "p2", "p3", "e0"]:
			var model: Node3D = board._actor_models[key].model
			assert(model.get_meta("catalogue_model_key") == "individual/" + scene._unit_tokens[key].visual_key)
	seed(roll_seed)
	print("ROUND_SCENARIO ", scene.handoff.map.path, " seed=", roll_seed, " enemy=", subtype)
	if approach:
		var rook: Dictionary = scene.player_units[0]
		var before_ap: int = rook.ap
		scene._on_unit_clicked(0, false)
		scene._execute_action("Move")
		scene._on_cell_clicked(melee_cell, true)
		assert(rook.position == melee_cell and rook.ap == before_ap - 2)
		var mover = scene._unit_tokens.p0
		assert(mover.is_moving())
		var deadline := Time.get_ticks_msec() + 2000
		if not actor_root.is_empty():
			var animation: AnimationPlayer = board.actor_animation_player("p0")
			while mover.is_moving() and animation.current_animation != "Walk" and Time.get_ticks_msec() < deadline:
				await process_frame
			assert(animation.current_animation == "Walk", "Expected live Walk, got %s" % animation.current_animation)
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join("approach.png")) == OK)
		while mover.is_moving() and Time.get_ticks_msec() < deadline:
			await process_frame
		assert(not mover.is_moving() and mover.position.is_equal_approx(board.cell_to_world(melee_cell)))
		print("ROUND_APPROACH ", origin, " -> ", melee_cell, " AP=", before_ap, " -> ", rook.ap)
	var actions_taken := 0
	for round_index in 2:
		var turn: int = scene.turn_number
		for index in ATTACKS.size():
			var actor: Dictionary = scene.player_units[index]
			var action: String = ATTACKS[index]
			assert(action in actor.available_actions)
			if actor.hp <= 0 or actor.ap < scene._action_ap_cost(action):
				continue
			var offset: Vector2i = hostile.position - actor.position
			if absi(offset.x) + absi(offset.y) > scene._action_range(action) or not board.has_los(actor.position, hostile.position, []):
				continue
			scene._on_unit_clicked(index, false)
			if index == 0 and round_index > 0 and actor.hp < actor.max_hp:
				var wounded_hp: int = actor.hp
				var treatment_ap: int = actor.ap
				scene._execute_action("Trauma Patch")
				assert(actor.hp > wounded_hp and actor.ap == treatment_ap - 1)
				print("ROUND_SUPPORT ", turn, " ", actor.name, " healed=", actor.hp - wounded_hp)
				await create_timer(0.30).timeout
			scene._execute_action(action)
			var before_ap: int = actor.ap
			var before_hp: int = hostile.hp
			scene._on_unit_clicked(0, true)
			assert(actor.ap == before_ap - scene._action_ap_cost(action))
			actions_taken += 1
			print("ROUND_ACTION ", turn, " ", actor.name, " ", action, " damage=", before_hp - hostile.hp)
			if approach and index == 0 and round_index == 0 and hostile.hp < before_hp:
				assert(str(scene._hud.target_info.get("chance_label", "")).begins_with("MELEE:"))
				var damage: int = scene._action_damage(action) + int(actor.melee_power) / 3
				assert(before_hp - hostile.hp == damage)
				if not actor_root.is_empty():
					var attacker_anim: AnimationPlayer = board.actor_animation_player("p0")
					var target_anim: AnimationPlayer = board.actor_animation_player("e0")
					var contact_deadline := Time.get_ticks_msec() + 500
					while (attacker_anim.current_animation != "Melee" or target_anim.current_animation != "Hit") \
							and Time.get_ticks_msec() < contact_deadline:
						await process_frame
					assert(attacker_anim.current_animation == "Melee" and target_anim.current_animation == "Hit")
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(args[1].path_join("melee-hit.png")) == OK)
				print("ROUND_MELEE_HIT damage=", damage, " ap=", before_ap, " -> ", actor.ap)
			await create_timer(0.28).timeout
		if subtype == "psi" and round_index == 1:
			var caster: Dictionary = scene.player_units[2]
			var cost: int = scene._action_ap_cost("Psi Focus")
			var affected: Dictionary = scene._psi_focus_relief()
			assert(caster.ap >= cost and not affected.is_empty())
			var stress_before: Array = scene.player_units.map(func(unit: Dictionary): return unit.stress)
			var before_ap: int = caster.ap
			scene._on_unit_clicked(2, false)
			var effects_before: int = scene._visual_fx.effects.size()
			scene._execute_action("Psi Focus")
			assert(caster.ap == before_ap - cost)
			for index in ATTACKS.size():
				assert(scene.player_units[index].stress == stress_before[index] - affected.get(index, 0))
			var pulses: Array = scene._visual_fx.effects.slice(effects_before).filter(
				func(effect: Dictionary): return effect.kind == "psi")
			var pulse_targets: Array = affected.keys()
			if not 2 in pulse_targets:
				pulse_targets.append(2)
			for index in pulse_targets:
				var anchor: Vector2 = board.actor_body_center("p%d" % index)
				if not anchor.is_finite():
					assert(actor_root.is_empty(), "Expected an exact native actor for Psi Focus")
					anchor = scene._unit_tokens["p%d" % index].position
				assert(pulses.any(func(effect: Dictionary):
					return effect.from.is_equal_approx(anchor) and effect.to.is_equal_approx(anchor)),
					"Psi Focus must be centered on each affected 3D model")
			await RenderingServer.frame_post_draw
			assert(root.get_texture().get_image().save_png(args[1].path_join("psi-focus.png")) == OK)
			print("ROUND_PSI_SUPPORT ", turn, " relief_by_index=", affected, " ap=", cost)
		assert(hostile.hp > 0 and not scene.battle_ended)
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join("round-%d.png" % turn)) == OK)
		scene._execute_action("END TURN")
		scene._execute_action("END TURN")
		assert(scene.turn_side == "enemy")
		var deadline := Time.get_ticks_msec() + 5000
		while scene.turn_number == turn and Time.get_ticks_msec() < deadline:
			await process_frame
		assert(scene.turn_number == turn + 1 and scene.turn_side == "player")
		print("ROUND_COMPLETE ", round_index + 1, " hostile_hp=", hostile.hp,
			" squad_hp=", scene.player_units.map(func(unit: Dictionary): return unit.hp))
	assert(actions_taken >= 4)
	print("NATIVE_MIXED_ROUNDS_PASS")
	quit()
