extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = "user://combat-feedback-fixture.json"
	var fixture := FileAccess.open(scene.handoff_path,FileAccess.WRITE)
	var asset_base_dir := ProjectSettings.globalize_path("res://../..")
	fixture.store_string(JSON.stringify({"asset_base_dir":asset_base_dir,"mission":{"risk_level":3}, "squad":[
		{"name":"Tester","role":"samurai","hp":20,"max_hp":20},
		{"name":"Spotter","role":"sniper","hp":20,"max_hp":20},
	]}))
	fixture.close()
	root.add_child(scene)
	await process_frame
	await process_frame
	var board = scene._battlefield
	scene.active_player_index = 0
	scene.player_units[0]["position"] = Vector2i(5,5)
	scene.player_units[0]["ap"] = 4
	scene.player_units[1]["position"] = Vector2i(21,5)
	scene.enemy_units[0]["position"] = Vector2i(20,5)
	board._opaque_cells.clear()
	board._opaque_cells[Vector2i(6,5)] = true
	scene.selected_action = "Pistol Shot"
	scene.selected_target_index = 0
	# The squad can see the target through the spotter, although the shooter cannot.
	scene._update_player_visibility()
	var before := JSON.stringify([scene.player_units,scene.enemy_units])
	scene._attack_enemy(0,"Pistol Shot")
	assert(scene.status_line.begins_with("Target out of range"), "range takes priority over blocked LOS")
	assert("distance 15" in scene.status_line, "actual distance explained")
	assert(scene._hud.target_info.chance_label=="OUT OF RANGE", "target card matches click feedback")
	assert(JSON.stringify([scene.player_units,scene.enemy_units])==before, "rejected shot spends no AP or HP")
	scene.enemy_units[0]["position"] = Vector2i(7,5)
	scene.player_units[1]["position"] = Vector2i(8,5)
	scene._update_player_visibility()
	before = JSON.stringify([scene.player_units,scene.enemy_units])
	scene._attack_enemy(0,"Pistol Shot")
	assert(scene.status_line.begins_with("Shot blocked"), "in-range obstruction uses generic accurate wording")
	assert(JSON.stringify([scene.player_units,scene.enemy_units])==before)
	assert(scene._hud.target_info.chance_label=="LINE OF FIRE BLOCKED")
	assert(not scene._hud.target_info.has("hp_loss_on_hit"))
	board._opaque_cells.clear()
	scene.player_units[0].merge({"name": "Phantom", "role": "robot", "aim": 5,
		"available_actions": ["EMP Pulse", "Sensor Lock"]}, true)
	scene.enemy_units[0]["defense"] = 5
	scene._update_player_visibility()
	scene.selected_action = "EMP Pulse"
	scene._sync_display()
	scene._hud.fit_viewport(Vector2(1280, 720))
	var lock_button: Button = scene._hud._action_btns["Sensor Lock"]
	var caption := lock_button.get_node("Caption") as Label
	assert(caption.text == "SENSOR LOCK" and caption.max_lines_visible == 2)
	assert(caption.autowrap_mode == TextServer.AUTOWRAP_WORD_SMART)
	assert(caption.position.y + caption.size.y <= lock_button.size.y)
	scene._update_visual_context()
	var emp_label: String = scene._hud.target_info.chance_label
	assert(scene._hud.target_info.hp_loss_on_hit == 5)
	scene.selected_action = "Sensor Lock"
	scene._update_visual_context()
	var lock_label: String = scene._hud.target_info.chance_label
	assert(scene._hud.target_info.hp_loss_on_hit == 3)
	assert(emp_label.begins_with("SHOT: ") and lock_label.begins_with("SHOT: "))
	assert(int(lock_label.get_slice(" ", 1)) - int(emp_label.get_slice(" ", 1)) == 20,
		"Both previews use the same cover and show Sensor Lock's precision bonus")
	# A low obstacle leaves the shot available. PSI uses the same sightline
	# without the ballistic chance penalty.
	var cover_cell := Vector2i(6, 5)
	board._non_cover_cells.erase(cover_cell)
	if not board._blocked.has(cover_cell):
		board._blocked.append(cover_cell)
	scene.player_units[0]["psi"] = 5
	scene.selected_action = "Rifle Burst"
	scene._update_visual_context()
	assert(scene._hud.target_info.chance_label == "SHOT: 35 % · COVER −15")
	assert(scene._hud._fit(scene._hud.target_info.chance_label, 294, 23) == scene._hud.target_info.chance_label)
	scene.selected_action = "Mind Spike"
	scene._update_visual_context()
	assert(scene._hud.target_info.chance_label == "PSI: 50 %")
	assert(scene._hud.target_info.hp_loss_on_hit == scene._action_damage("Mind Spike"))
	scene.player_units[0]["aim"] = 28
	scene.selected_action = "Rifle Burst"
	scene._update_visual_context()
	assert(scene._hud.target_info.chance_label == "SHOT: 81 % · COVER −14")
	board._blocked.erase(cover_cell)
	var enemy_hp: int = scene.enemy_units[0].hp
	scene.enemy_units[0].position = Vector2i(6, 5)
	scene.player_units[0].melee_power = 15
	scene.selected_action = "Katana Slash"
	scene._update_visual_context()
	assert(scene._hud.target_info.hp_loss_on_hit == scene._action_damage("Katana Slash") + 5)
	scene.enemy_units[0].hp = 2
	scene._update_visual_context()
	assert(scene._hud.target_info.hp_loss_on_hit == 2, "Preview caps HP loss at the target's remaining HP")
	scene.enemy_units[0].hp = enemy_hp
	scene.player_units[0].ap = 0
	scene._update_visual_context()
	assert(not scene._hud.target_info.has("hp_loss_on_hit"))
	scene.player_units[0].ap = 4
	scene.enemy_units[0].position = Vector2i(7, 5)
	var impacts: Array[String] = []
	var record_impact := func(event: String):
		if event.begins_with("hit"):
			impacts.append(event)
	var signals := root.get_node("CombatSignals")
	signals.audio_event.connect(record_impact)
	var enemy_token = scene._unit_tokens.e0
	var saved_target: Dictionary = enemy_token.unit_data
	enemy_token.unit_data = saved_target.duplicate()
	enemy_token.unit_data["enemy_theme"] = "corp_samurai_robot"
	assert(scene._present_player_attack_result("e0", 3, true, false, 0.02))
	assert(impacts.is_empty(), "Impact audio waits for the projectile")
	await create_timer(0.06).timeout
	await process_frame
	assert(impacts == ["hit_metal"], str(impacts))
	enemy_token.unit_data["enemy_theme"] = "mutant"
	enemy_token.unit_data["visual_asset"] = "enemy_mutant_01_hulk"
	scene._present_player_attack_result("e0", 3, true, false, 0.0)
	assert(impacts == ["hit_metal", "hit_organic"], str(impacts))
	enemy_token.unit_data = saved_target
	signals.audio_event.disconnect(record_impact)
	scene.handoff["accessibility"] = {"reduced_motion": true}
	scene.player_units[0].hp = 1
	scene.player_units[0].defense = 0
	seed(1)
	scene._enemy_attack(0, 0, "sniper")
	await process_frame
	assert(scene.player_units[0].hp == 0)
	assert(scene._unit_tokens.p0._feedback_label.text == "-1")
	var vehicles := {"agent_vehicle":{"name":"arrival VTOL"},"enemy_vehicle":{"name":"enemy vehicle"}}
	for path in ["city_interior_blacksite_lab.png", "cybercity_inner_02_safehouse.png", "wasteland_inner_01_bunker.png", "city_maintenance_tunnel.png"]:
		scene.handoff = {"map":{"path":"assets/maps/"+path}}
		assert(scene._decorative_vehicles(vehicles).is_empty(), "interiors omit every decorative vehicle")
	scene.handoff = {"map":{"path":"assets/maps/city_exterior_neon_market_alley.png"}}
	assert(scene._decorative_vehicles(vehicles)==[vehicles.agent_vehicle,vehicles.enemy_vehicle], "exterior vehicles retained")
	assert(vehicles.size()==2, "source encounter unchanged")
	var generator = load("res://scripts/encounter_generator.gd").new()
	for filename: String in DirAccess.get_files_at(scene.project_root.path_join("assets/maps")):
		if not filename.ends_with(".png"): continue
		var map := {"path":"assets/maps/"+filename}
		if not generator.is_interior_map(map): continue
		var encounter: Dictionary = generator.generate({"map":map,"mission":{"risk_level":10,"faction":"Samurai Consortium"}},40,28)
		assert(encounter.vehicles.is_empty(), "no interior arrival or decorative enemy vehicle")
		for enemy: Dictionary in encounter.enemy_units:
			assert(not enemy.get("is_vehicle",false), "no interior vehicle combat unit")
	scene.handoff = {"map":{"path":"assets/maps/city_interior_blacksite_lab.png"},"support_assets":[{"name":"Mantis", "asset_type":"power_armor", "hp":40, "actions":["Move","Rifle Burst"]}]}
	var allies: Array[Dictionary] = scene._build_player_units()
	assert(allies.size()==1 and allies[0].role=="power_armor", "power armor remains deployable indoors")
	scene.handoff = {"squad":[{"name":"Null","role":"psi","hp":20,"max_hp":20,"portrait_path":"assets/ui/portraits/agent_male_01.png"}]}
	var null_allies: Array[Dictionary] = scene._build_player_units()
	assert(null_allies.size()==1 and null_allies[0].name=="Null", "Null is a legitimate agent name, not an empty JSON value")
	scene._load_map_and_portraits()
	assert(scene.portrait_textures.has("Null"), "Null portrait remains keyed to the displayed agent name")
	DirAccess.remove_absolute(scene.handoff_path)
	scene._audio.stop_playback()
	scene.queue_free()
	await process_frame
	await create_timer(0.1).timeout
	print("COMBAT_FEEDBACK_CHECKS_PASSED")
	quit()
