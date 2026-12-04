extends SceneTree

const CHASSIS := [
	["robot_k9_breacher", "enemy_giant_robot_02_quadruped_siege"],
	["robot_titan_combat", "enemy_giant_robot_05_railgun_sniper"],
]
const RECRUITS := [
	["robot_recruit_assault", "enemy_giant_robot_01_assault_mech"],
	["robot_recruit_sentinel", "enemy_giant_robot_16_twin_cannon"],
]
const ARMOR := [
	["power_armor_aegis", "enemy_corp_37_power_armor_heavy"],
	["power_armor", "enemy_corp_samurai_power_armor_heavy"],
]

const SNIPERS := [
	["agent_diverse_11_rail_sniper", "enemy_corp_37_power_armor_sniper"],
	["agent_diverse_16_heavy_breacher", "enemy_corp_samurai_power_armor_sniper"],
]
const LEGACY_SPECIALISTS := [
	["agent_diverse_11_rail_sniper", "enemy_raider_04_scrap_sniper"],
	["agent_diverse_16_heavy_breacher", "enemy_psi"],
]
const FACTION_PSI := [
	["agent_diverse_11_rail_sniper", "enemy_corp_37_psi"],
	["agent_diverse_16_heavy_breacher", "enemy_corp_samurai_psi"],
]
const FACTION_SNIPERS := [
	["agent_diverse_11_rail_sniper", "enemy_corp_37_sniper"],
	["agent_diverse_16_heavy_breacher", "enemy_corp_samurai_sniper"],
]
const FACTION_SNIPER_ELITES := [
	["enemy_corp_37_elite", "enemy_corp_37_sniper"],
	["enemy_corp_samurai_elite", "enemy_corp_samurai_sniper"],
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3 or (args.size() == 4 and args[3] in ["--armor", "--recruits", "--snipers", "--legacy-specialists", "--faction-psi", "--faction-snipers", "--faction-sniper-elites"]),
		"Expected map GLB, actor root, evidence directory and optional scenario")
	var legacy := "--legacy-specialists" in args
	var faction_psi := "--faction-psi" in args
	var elite_pair := "--faction-sniper-elites" in args
	var faction_snipers := "--faction-snipers" in args or elite_pair
	var scenario := args[3] if args.size() == 4 else ""
	var pairs: Array = {"--legacy-specialists": LEGACY_SPECIALISTS, "--snipers": SNIPERS,
		"--faction-psi": FACTION_PSI, "--faction-snipers": FACTION_SNIPERS, "--recruits": RECRUITS}.get(scenario, CHASSIS)
	if elite_pair:
		pairs = FACTION_SNIPER_ELITES
	var armor_pair := "--armor" in args
	if armor_pair:
		pairs = ARMOR
	var support_pair := pairs in [CHASSIS, RECRUITS, ARMOR]
	var enemy_themes: Array = {"--legacy-specialists": ["raider", "corp_37"],
		"--snipers": ["corp_37_power_armor", "corp_samurai_power_armor"],
		"--faction-psi": ["corp_37", "corp_samurai"],
		"--faction-snipers": ["corp_37", "corp_samurai"],
		"--faction-sniper-elites": ["corp_37", "corp_samurai"]}.get(scenario, [])
	var output := args[2]
	root.size = Vector2i(1920, 1080)
	var fixture := output.path_join("handoff.json")
	var file := FileAccess.open(fixture, FileAccess.WRITE)
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"map": {"path": "assets/maps/wasteland_outdoor_11_convoy_crossing.png",
			"environment": "wasteland", "model_3d": args[0]},
		"mission": {"title": "Convoy Crossing", "starting_enemy_count": 2},
		"squad": [
			{"name": "Corp 37 Elite" if elite_pair else "Rail Sniper", "role": "sniper", "visual_asset": pairs[0][0]},
			{"name": "Samurai Elite" if elite_pair else "Heavy Breacher", "role": "samurai", "visual_asset": pairs[1][0]},
		] if not support_pair else [],
		"support_assets": [
			{"id": "support_a", "name": "Aegis" if armor_pair else ("Bastion" if pairs == RECRUITS else "K-9 Breacher"),
				"asset_type": "power_armor" if armor_pair else "combat_robot",
				"visual_asset": pairs[0][0], "hp": 70, "max_hp": 70},
			{"id": "support_b", "name": "Mantis" if armor_pair else ("Sentinel" if pairs == RECRUITS else "Titan"),
				"asset_type": "power_armor" if armor_pair else "combat_robot",
				"visual_asset": pairs[1][0], "hp": 70, "max_hp": 70},
		] if support_pair else [],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = fixture
	root.add_child(scene)
	await create_timer(.25).timeout
	var field = scene._battlefield
	assert(field.has_environment_model())
	field._actor_root = args[1]
	field._actor_scenes.clear()
	if legacy:
		field._actor_scenes["individual/enemy_corp_37_psi"] = null
	for index in pairs.size():
		var ally: Vector2i = scene.player_units[index].position
		var cell := ally
		for option: Vector2i in field.reachable_cells(ally, 3):
			if ally.distance_to(option) >= 1.8 and field.has_los(ally, option, []) 					and not scene._is_cell_occupied(option, -1, index):
				cell = option
				break
		assert(cell != ally)
		scene.enemy_units[index].merge({"position": cell, "visual_asset": pairs[index][1],
			"is_giant": false, "size_scale": 0.75}, true)
		if not support_pair:
			var enemy: Dictionary = scene.enemy_units[index]
			enemy.erase("visual_asset")
			enemy["enemy_theme"] = enemy_themes[index]
			enemy["enemy_subtype"] = "psi" if faction_psi or (legacy and index == 1) else "sniper"
	scene._spawn_all_tokens()
	scene._update_player_visibility()
	scene._sync_display()
	scene._camera.zoom = Vector2.ONE * scene._close_zoom()
	if not support_pair:
		for index in pairs.size():
			var token = scene._unit_tokens["e%d" % index]
			# Older sprite tables can point both roles at the same elite artwork.
			token.visual_key = "enemy_%s_elite" % scene.enemy_units[index].enemy_theme
		field.sync_environment_actors({}, "")
	for index in pairs.size():
		var ally: Vector2i = scene.player_units[index].position
		var enemy: Vector2i = scene.enemy_units[index].position
		scene._camera.position = field.cell_to_world(ally).lerp(field.cell_to_world(enemy), .5) - Vector2(0, 85)
		scene._camera.force_update_scroll()
		await create_timer(.25).timeout
		for team in ["p", "e"]:
			var other_key := "%s%d" % [team, 1 - index]
			scene._unit_tokens[other_key].hide()
			scene._unit_tokens["%s%d" % [team, index]].show()
		field.sync_environment_actors(scene._unit_tokens, "")
		for team in ["p", "e"]:
			var key := "%s%d" % [team, index]
			var model: Node3D = field._actor_models[key].model
			if model.get_meta("catalogue_model_key") != "individual/" + pairs[index][int(team == "e")] \
					or not model.visible or scene._unit_tokens[key].model_body_visible:
				push_error("Wrong native model for " + key + ": " + str(model.get_meta("catalogue_model_key")))
				quit(1)
				return
		if scenario == "--snipers" and index == 0:
			scene._unit_tokens.p0.play_action("fire", field.cell_to_world(enemy))
			field.sync_environment_actor(scene._unit_tokens, "p0")
			var shot_clip: AnimationPlayer = field.actor_animation_player("p0")
			assert(shot_clip != null and shot_clip.current_animation == "Shoot")
			shot_clip.pause()
			shot_clip.seek(0.22, true)
		if legacy or faction_psi or faction_snipers:
			var enemy_key := "e%d" % index
			var action := "fire" if faction_snipers or (legacy and index == 0) else "psi"
			scene._unit_tokens[enemy_key].play_action(action, field.cell_to_world(ally))
			field.sync_environment_actor(scene._unit_tokens, enemy_key)
			var clip: AnimationPlayer = field.actor_animation_player(enemy_key)
			var expected := "Shoot" if action == "fire" else "PsiCast"
			if clip == null or clip.current_animation != expected:
				push_error("Missing native action " + expected)
				quit(1)
				return
			clip.advance(0.0)
			clip.seek(0.22 if faction_snipers else 0.26, true)
			if faction_snipers and not field.weapon_muzzle_position(enemy_key, scene._unit_tokens).is_finite():
				push_error("Missing native rifle muzzle")
				quit(1)
				return
			if faction_snipers:
				var shooter: Node3D = field._actor_models[enemy_key].model
				var recipient: Node3D = field._actor_models["p%d" % index].model
				var rifle := shooter.find_child("EquipmentDrawn_CorporateRifle", true, false) as MeshInstance3D
				var muzzle := shooter.find_child("WeaponMuzzle", true, false) as Node3D
				var attachment := muzzle.get_parent() as BoneAttachment3D
				var skeleton := attachment.get_parent() as Skeleton3D
				skeleton.force_update_all_bone_transforms()
				var pose := skeleton.global_transform * skeleton.get_bone_global_pose(attachment.bone_idx)
				var barrel: Vector3 = muzzle.position - rifle.get_aabb().get_center()
				var bounds: AABB = recipient.get_meta("actor_bounds")
				var shot: Vector3 = recipient.to_global(bounds.get_center()) - pose * muzzle.position
				var axis: Vector3 = pose.basis * barrel
				var horizontal_barrel := Vector2(axis.x, axis.z).normalized()
				var forward := shooter.global_basis.z
				var heading_alignment := horizontal_barrel.dot(Vector2(forward.x, forward.z).normalized())
				var target_alignment := horizontal_barrel.dot(Vector2(shot.x, shot.z).normalized())
				print("NATIVE_RIFLE_ALIGNMENT ", pairs[index][1], " heading=", heading_alignment, " target=", target_alignment)
				print("NATIVE_RIFLE_FRAME axis=", shooter.global_basis.inverse() * axis,
					" basis=", shooter.global_basis.inverse() * pose.basis,
					" barrel=", barrel, " muzzle=", muzzle.position, " shot=", shooter.global_basis.inverse() * shot)
				var support := shooter.find_child("RifleSupportWrist", true, false) as Node3D
				if support != null:
					var left_hand := skeleton.find_bone("hand_l")
					var support_position := skeleton.get_bone_global_pose(attachment.bone_idx) * support.position
					var grip_error := support_position.distance_to(skeleton.get_bone_global_pose(left_hand).origin)
					print("NATIVE_RIFLE_SUPPORT ", pairs[index][1], " distance=", grip_error)
					if grip_error > .08:
						push_error("Left wrist misses the rifle support position")
						quit(1)
						return
				if heading_alignment < 0.99 or target_alignment < 0.96:
					push_error("Rifle barrel must follow the tactical heading and point near the target")
					quit(1)
					return
			print("NATIVE_SPECIALIST_ACTION ", pairs[index][1], " ", expected)
			clip.pause()
		await process_frame
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(output.path_join("pair-%d.png" % index)) == OK)
	print("NATIVE_ALLIED_CHASSIS_CAPTURE_PASS")
	quit()
