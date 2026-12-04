extends SceneTree
func _initialize() -> void:call_deferred("run")
func run() -> void:
	root.size = Vector2i(1280, 720)
	var scene=load("res://scripts/combat_mission_ui.gd").new()
	assert(scene._action_range("Pistol Shot")>=6)
	assert(scene._action_range("Rifle Burst")>=18)
	assert(scene._action_range("Plasma Burst")>=15)
	assert(scene._action_range("Precision Shot")>scene._action_range("Rifle Burst"))
	assert(scene._action_range("Rifle Burst")>scene._action_range("Plasma Shot"))
	assert(scene._action_damage("Precision Shot")>scene._action_damage("Rifle Burst"))
	assert(scene._action_damage("Rifle Burst")>scene._action_damage("Pistol Shot"))
	assert(scene._action_damage("Shotgun Blast")>scene._action_damage("Rifle Burst") and scene._action_range("Shotgun Blast")<scene._action_range("Rifle Burst"))
	assert(scene._subtype_attack_range("grunt")==scene._action_range("Pistol Shot"))
	assert(scene._subtype_attack_range("elite")==scene._action_range("Rifle Burst"))
	assert(scene._subtype_attack_range("sniper")==scene._action_range("Precision Shot"))
	for action in ["Katana Slash","Blade Strike","Servo Punch"]:assert(scene._action_range(action)==1 and scene._action_ap_cost(action)==1)
	assert(scene._action_type("PSI")=="PSI" and scene._role_attack_range("psi","PSI")==5)
	assert(scene._action_type("Mind Spike")=="PSI" and scene._action_range("Mind Spike")>=10)
	assert(scene._action_damage("Mind Spike")>0 and scene._action_ap_cost("Mind Spike")==1)
	assert(scene._action_ap_cost("Rifle Burst")==1 and scene._action_ap_cost("Plasma Burst")==2)
	var recon := {"aim": 5}
	var hostile := {"defense": 5}
	assert(scene._action_range("Sensor Lock") < scene._action_range("EMP Pulse"))
	assert(scene._action_damage("Sensor Lock") < scene._action_damage("EMP Pulse"))
	assert(scene._action_ap_cost("Sensor Lock") == scene._action_ap_cost("EMP Pulse"))
	scene.free()
	var live=load("res://scenes/combat_mission_ui.tscn").instantiate()
	live.handoff_path="user://weapon-balance-fixture.json"
	var file:=FileAccess.open(live.handoff_path,FileAccess.WRITE)
	file.store_string(JSON.stringify({"audio":{"enabled":false},"mission":{"objective_type":"hack","risk_level":1},"squad":[{"name":"QA","role":"samurai","hp":24,"max_hp":24,"aim":100}],"support_assets":[{"name":"QA Armor","asset_type":"power_armor","hp":40,"aim":3},{"name":"QA Robot","asset_type":"combat_robot","hp":36}]}));file.close()
	root.add_child(live);await process_frame;await process_frame
	assert(live._hud.action_tooltips["Plasma Burst"] == "2 AP · Range: 18 tiles · Base damage: 9")
	assert(live._hud.action_tooltips["Katana Slash"].ends_with("Adds melee power / 3"))
	assert(live._hud.action_tooltips["Sensor Lock"].ends_with("+20 percentage points to hit"))
	assert(live._hud.action_tooltips["Missile Salvo"].contains("Blast radius: 2 tiles. Enemies take 1 less damage per tile from center"))
	assert(live._hud.action_tooltips["Grenade"].contains("Range: 12 tiles"))
	assert(is_equal_approx(
		live._player_hit_chance(recon, hostile, "FIRE", "Sensor Lock") -
		live._player_hit_chance(recon, hostile, "FIRE", "EMP Pulse"), 20.0))
	var marksman := {"position": Vector2i(5, 5), "aim": 8, "psi": 8}
	var covered := {"position": Vector2i(13, 5), "defense": 6}
	var cover_cell := Vector2i(12, 5)
	var board = live._battlefield
	board._opaque_cells.clear()
	board._blocked.clear()
	assert(is_equal_approx(live._player_hit_chance(marksman, covered, "FIRE", "Rifle Burst"), 54.0))
	board._blocked.append(cover_cell)
	assert(board.has_los(marksman.position, covered.position, []))
	assert(is_equal_approx(live._player_hit_chance(marksman, covered, "FIRE", "Rifle Burst"), 39.0))
	assert(is_equal_approx(live._player_hit_chance(marksman, covered, "FIRE", "Plasma Burst"), 39.0))
	assert(is_equal_approx(live._player_hit_chance(marksman, covered, "PSI", "Mind Spike"), 54.0))
	board._blocked.clear()
	check_role_attack_choices(live, marksman, covered)
	assert(live.player_units.size()==3,"both support entity families retain default actions when a handoff omits them")
	assert(live.player_units[1].available_actions==["Move","Defend","Rifle Burst","Servo Punch","Overwatch"])
	assert(live.player_units[2].available_actions==["Move","Defend","Missile Salvo"])
	assert(live.player_units[1].aim == 3 and live.player_units[2].aim == 5,
		"Use the chassis accuracy supplied by the bridge and keep the legacy fallback")
	var armor: Dictionary = live.player_units[1]
	var target := {"position": armor.position + Vector2i(1, 0), "defense": 6}
	var rifle_operator := {"position": armor.position, "aim": 8}
	var armor_odds: float = live._player_hit_chance(armor, target, "FIRE", "Rifle Burst")
	var rifle_odds: float = live._player_hit_chance(rifle_operator, target, "FIRE", "Rifle Burst")
	assert(is_equal_approx(armor_odds, 44.0) and is_equal_approx(rifle_odds, 54.0))
	print("MATCHED_RIFLE_ODDS armor=", armor_odds, " infantry=", rifle_odds)
	var old_armor := armor.duplicate()
	old_armor.aim = 5
	assert(is_equal_approx(
		live._player_hit_chance(old_armor, target, "FIRE", "Rifle Burst") -
		live._player_hit_chance(armor, target, "FIRE", "Rifle Burst"), 4.0))
	var selection_state:=JSON.stringify(live.player_units)
	live._on_unit_clicked(1,false);assert(live.active_player_index==1,"power armor selects through the combat controller")
	live._on_unit_clicked(2,false);assert(live.active_player_index==2,"robot selects through the combat controller")
	live._on_unit_clicked(1000,false);assert(live.active_player_index==2,"decorative vehicles never become combat selections")
	live._on_unit_clicked(0,false);assert(live.active_player_index==0)
	assert(JSON.stringify(live.player_units)==selection_state,"selection never spends AP or changes unit statistics")
	for ally: Dictionary in live.player_units:
		ally.position = Vector2i(5, 5)
		ally.vision_range = 15
	live.enemy_units[0].position = Vector2i(30, 5)
	live._update_player_visibility()
	assert(not live._is_enemy_visible_to_player(0))
	live._attack_enemy(0, "Precision Shot")
	assert(live.status_line.begins_with("No visible hostile"))
	live.player_units[1].position = Vector2i(19, 5)
	live._update_player_visibility()
	assert(live._is_enemy_visible_to_player(0), "An ally can spot a target for the sniper")
	live.active_player_index=0;live.player_units[0].position=Vector2i(5,5);live.player_units[0].ap=4;live.player_units[0].aim=100
	live.enemy_units[0].position=Vector2i(23,5);live.enemy_units[0].hp=100;live.enemy_units[0].defense=0
	live._battlefield._opaque_cells.clear()
	live.player_units[0].vision_range = 18
	live._update_player_visibility()
	live._attack_enemy(0,"Pistol Shot")
	assert(live.player_units[0].ap==4 and live.enemy_units[0].hp==100 and live.status_line.begins_with("Target out of range"))
	var hit_seed:=0
	seed(hit_seed)
	while randf()>=.94:
		hit_seed+=1;seed(hit_seed)
	seed(hit_seed)
	var impacts: Array[Vector2] = []
	var record_impact := func(kind: String, position: Vector2):
		if kind in ["impact_metal", "impact_organic"]:
			impacts.append(position)
	var signals := root.get_node("CombatSignals")
	signals.fx_at.connect(record_impact)
	live._attack_enemy(0,"Rifle Burst")
	assert(live.player_units[0].ap==3 and live.enemy_units[0].hp==93,"rifle genuinely hits at 18 cells for its new damage and unchanged AP")
	assert(impacts.is_empty(), "logical damage precedes the visual impact")
	await create_timer(0.30).timeout
	assert(impacts.is_empty(), "the first tracer must not resolve the entire burst")
	await create_timer(0.25).timeout
	assert(impacts.size() == 1, "the target reacts once when the last tracer reaches it")
	signals.fx_at.disconnect(record_impact)
	var recipient = live._unit_tokens["e0"]
	recipient._spawn_float_text("MISS", Color.WHITE)
	var feedback := recipient.get_child(-1) as Label
	var extent := feedback.get_combined_minimum_size() * feedback.scale
	assert(is_equal_approx(feedback.position.x + extent.x * 0.5, 0.0))
	assert(feedback.position.y + extent.y < recipient._health_bar_rect().position.y)
	var original_position: Vector2 = recipient.global_position
	var view_transform: Transform2D = recipient.get_canvas_transform()
	var bar_center: Vector2 = recipient.get_global_transform_with_canvas() * recipient._health_bar_rect().get_center()
	recipient.global_position += view_transform.affine_inverse().basis_xform(Vector2(-4, 8) - bar_center)
	recipient._spawn_float_text("MISS", Color.WHITE)
	var edge_feedback := recipient.get_child(-1) as Label
	var edge_rect: Rect2 = recipient.get_global_transform_with_canvas() * Rect2(
		edge_feedback.position, edge_feedback.get_combined_minimum_size() * edge_feedback.scale)
	assert(recipient.get_viewport_rect().encloses(edge_rect), "Feedback stays visible when its health bar is partly outside the viewport")
	assert(edge_feedback.position.y > recipient._health_bar_rect().end.y)
	recipient._spawn_float_text("+2 HP", Color.AQUAMARINE)
	var support := recipient.get_child(-1) as Label
	var support_rect: Rect2 = recipient.get_global_transform_with_canvas() * Rect2(
		support.position, support.get_combined_minimum_size() * support.scale)
	assert(recipient.get_viewport_rect().encloses(support_rect) and not support_rect.intersects(edge_rect),
		"Simultaneous damage and treatment labels for one unit stay distinct")
	var visible_feedback: Array[Rect2] = [edge_rect, support_rect]
	for message in ["-25 STRESS", "+12 HP", "-14", "BLEEDING STOPPED", "-8 / MISS", "-9"]:
		var packed_label: Label = recipient._create_float_text(message, Color.WHITE)
		var packed_bounds := packed_label.get_global_transform_with_canvas() * Rect2(
			Vector2.ZERO, packed_label.get_combined_minimum_size())
		assert(recipient.get_viewport_rect().encloses(packed_bounds))
		assert(not visible_feedback.any(func(rect: Rect2): return rect.intersects(packed_bounds)),
			"Closely spaced feedback near the corner remains legible: " + message)
		visible_feedback.append(packed_bounds)
	recipient.global_position = original_position
	await create_timer(0.35).timeout
	recipient.play_hit(3, true)
	recipient.play_hit(4, true)
	recipient.play_hit(0, false)
	recipient.play_hit(0, false)
	await process_frame
	var grouped: Label = recipient._feedback_label
	assert(grouped.text == "-7 / MISS ×2")
	await create_timer(0.1).timeout
	recipient.play_hit(2, true)
	await process_frame
	assert(recipient._feedback_label.text == "-9 / MISS ×2")
	assert(not is_instance_valid(grouped) or not grouped.visible)
	await create_timer(0.35).timeout
	recipient.play_hit(0, false)
	await process_frame
	assert(recipient._feedback_label.text == "MISS")
	var neighbor = live._unit_tokens["p0"]
	var neighbor_position: Vector2 = neighbor.global_position
	var neighbor_bar: Vector2 = neighbor.get_global_transform_with_canvas() * neighbor._health_bar_rect().get_center()
	var recipient_bar: Vector2 = recipient.get_global_transform_with_canvas() * recipient._health_bar_rect().get_center()
	var center: Vector2 = recipient.get_viewport_rect().get_center()
	recipient.global_position += view_transform.affine_inverse().basis_xform(center - recipient_bar)
	neighbor.global_position += view_transform.affine_inverse().basis_xform(center - Vector2(0, 18) - neighbor_bar)
	var latest: Label = recipient._create_float_text("MISS", Color.WHITE)
	var latest_bounds := latest.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, latest.get_combined_minimum_size())
	var adjacent: Label = neighbor._create_float_text("MISS", Color.WHITE)
	var adjacent_bounds := adjacent.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, adjacent.get_combined_minimum_size())
	assert(not latest_bounds.intersects(adjacent_bounds), "Adjacent feedback labels must not overlap")
	var bar_bounds: Rect2 = neighbor.get_global_transform_with_canvas() * neighbor._health_bar_rect()
	var drift: Vector2 = recipient.get_global_transform_with_canvas().basis_xform(
		Vector2(0, float(latest.get_meta("feedback_end_y")) - latest.position.y))
	var latest_path := latest_bounds.merge(Rect2(latest_bounds.position + drift, latest_bounds.size))
	assert(not latest_path.intersects(bar_bounds), "Impact text must clear the neighboring health bar throughout its rise")
	neighbor.global_position = neighbor_position
	recipient.global_position = original_position
	latest.queue_free()
	adjacent.queue_free()
	live.selected_action="Missile Salvo"
	live._apply_missile_salvo(Vector2i(39,27))
	assert(live.player_units[0].ap==3,"AOE cannot bypass its displayed range or spend AP on an invalid target")
	var origin: Vector2i = live.player_units[0].position
	var grenade_limit := origin + Vector2i(12, 0)
	var past_grenade_limit := origin + Vector2i(13, 0)
	live.selected_action="Grenade";live.enemy_units[0].position=grenade_limit;live.enemy_units[0].hp=100
	live._update_player_visibility()
	assert(live._player_visible_cells.has(grenade_limit) and live._player_visible_cells.has(past_grenade_limit))
	live._apply_missile_salvo(past_grenade_limit)
	assert(live.player_units[0].ap == 3 and live.enemy_units[0].hp == 100
		and live.status_line.begins_with("Target out of range"))
	live.selected_target_index = 0
	live._update_visual_context()
	assert(live._hud.target_info.chance_label == "AREA IMPACT // RADIUS 2")
	live._apply_missile_salvo(grenade_limit)
	assert(live.player_units[0].ap==1 and live.enemy_units[0].hp==92,"AOE uses the selected weapon damage rather than hardcoded missile stats")
	var missed: Array[String] = []
	var record_miss := func(event: String):
		if event == "miss":
			missed.append(event)
	signals.audio_event.connect(record_miss)
	var miss_seed := 0
	seed(miss_seed)
	while randf() < .95:
		miss_seed += 1
		seed(miss_seed)
	for reduced in [false, true]:
		missed.clear()
		live.handoff["accessibility"] = {"reduced_motion": reduced}
		live.player_units[0].ap = 4
		live._visual_fx.effects.clear()
		seed(miss_seed)
		live._attack_enemy(0, "Rifle Burst")
		assert(live.player_units[0].ap == 3 and live.enemy_units[0].hp == 92)
		assert(missed.size() == (1 if reduced else 0))
		assert(live._visual_fx.effects.is_empty() if reduced else live._visual_fx.effects.size() == 3,
			"Reduced motion suppresses traveling tracers while normal mode shows the burst")
		await create_timer(0.55).timeout
		assert(missed.size() == 1, "A miss has exactly one audio event in either motion mode")
	signals.audio_event.disconnect(record_miss)
	live.handoff["accessibility"]["reduced_motion"] = false
	var moving_target = live._unit_tokens.e0
	var reaction_cell: Vector2i = live.enemy_units[0].position
	var reaction_position: Vector2 = board.cell_to_world(reaction_cell)
	moving_target.position = reaction_position - Vector2(70, 24)
	live._visual_fx.effects.clear()
	seed(miss_seed)
	live._attack_enemy(0, "Rifle Burst", 0)
	assert(not live._visual_fx.effects.is_empty())
	assert(live._visual_fx.effects.back().to.is_equal_approx(
		reaction_position - Vector2(0, moving_target._sh * 0.5)))
	var recon_effects := {"EMP Pulse": "emp", "Sensor Lock": "sensor_lock"}
	for attack: String in recon_effects:
		var travel: float = live._visual_attack("p0", "e0", "FIRE", attack)
		assert(is_equal_approx(travel, 0.24))
		assert(live._visual_fx.effects.back().kind == recon_effects[attack])
	live.enemy_units[0].hp = 1
	var pending_route: Array[Vector2] = [reaction_position + Vector2(70, 24)]
	moving_target.move_route(pending_route, live.enemy_units[0])
	assert(moving_target.is_moving())
	seed(1)
	live._attack_enemy(0, "Rifle Burst", 0)
	assert(live.enemy_units[0].hp == 0 and not moving_target._death)
	assert(moving_target.displayed_hp() == 1, "The stopped target retains its displayed health until impact")
	assert(not moving_target.is_moving() and moving_target.position.is_equal_approx(reaction_position))
	await create_timer(0.55).timeout
	assert(moving_target._death and moving_target.displayed_hp() == 0)
	check_precision_and_salvo(live, hit_seed)
	DirAccess.remove_absolute(live.handoff_path)
	live.handoff["accessibility"]["reduced_motion"] = true
	live._spawn_all_tokens()
	await process_frame
	var stationary_recipient = live._unit_tokens.e0
	assert(live._unit_tokens.p0.reduced_motion and stationary_recipient.reduced_motion)
	var stationary: Label = stationary_recipient._create_float_text("-7 / MISS", Color.SALMON)
	var start := stationary.position
	await create_timer(0.35).timeout
	assert(stationary.position == start and stationary.modulate.a == 1.0,
		"Reduced-motion feedback remains legible at its initial position")
	await create_timer(0.34).timeout
	assert(stationary.position == start and stationary.modulate.a < 1.0,
		"Reduced-motion feedback fades without drifting")
	live.queue_free();await process_frame
	print("WEAPON_BALANCE_CHECKS_PASSED")
	quit()

func check_precision_and_salvo(scene, hit_seed: int) -> void:
	var board = scene._battlefield
	board._opaque_cells.clear()
	board._blocked.clear()
	scene.handoff["accessibility"] = {"reduced_motion": true}
	var origin := Vector2i(5, 5)
	var center := Vector2i(11, 5)
	for slot in [0, 2]:
		scene.player_units[slot].position = origin
		scene.player_units[slot].vision_range = 15
	scene.player_units[0].aim = 100
	var template: Dictionary = scene.enemy_units[0].duplicate(true)
	for spacing: int in [1, 3]:
		var damage_totals: Array[int] = []
		for slot in [0, 2]:
			scene.active_player_index = slot
			scene.player_units[slot].ap = 3
			scene.enemy_units.clear()
			for offset in [-spacing, 0, spacing]:
				var enemy := template.duplicate(true)
				enemy.merge({"position": center + Vector2i(0, offset), "hp": 30, "max_hp": 30, "defense": 0}, true)
				scene.enemy_units.append(enemy)
			scene._spawn_all_tokens()
			scene._update_player_visibility()
			assert(scene._visible_enemy_units_for_hud().size() == 3)
			if slot == 0:
				seed(hit_seed)
				scene.selected_action = "Precision Shot"
				scene._on_unit_clicked(1, true)
			else:
				scene.selected_action = "Missile Salvo"
				scene._on_cell_clicked(center)
			assert(scene.player_units[slot].ap == 1, "Both choices cost exactly 2 AP")
			damage_totals.append(90 - int(scene.enemy_units[0].hp) - int(scene.enemy_units[1].hp) - int(scene.enemy_units[2].hp))
		assert(damage_totals == ([11, 28] if spacing == 1 else [11, 10]))
		print("AREA_VS_PRECISION spacing=", spacing, " damage_precision_salvo=", damage_totals)


func check_role_attack_choices(scene, attacker: Dictionary, target: Dictionary) -> void:
	# Same offensive stat and defender isolate the effect of the action itself.
	var cases := [
		["Katana Slash", 1, 1, 7],
		["Servo Punch", 1, 1, 9],
		["Precision Shot", 36, 2, 11],
		["Mind Spike", 12, 1, 7],
		["EMP Pulse", 18, 1, 5],
		["Sensor Lock", 9, 1, 3],
	]
	for test: Array in cases:
		var action: String = test[0]
		assert(scene._action_range(action) == test[1])
		assert(scene._action_ap_cost(action) == test[2])
		assert(scene._action_damage(action) == test[3])
		var attack_type: String = scene._action_type(action)
		var open: float = scene._player_hit_chance(attacker, target, attack_type, action)
		scene._battlefield._blocked.append(Vector2i(12, 5))
		var covered: float = scene._player_hit_chance(attacker, target, attack_type, action)
		scene._battlefield._blocked.clear()
		assert(open - covered == (15.0 if attack_type == "FIRE" else 0.0))
		print("ROLE_ATTACK ", action, " range=", test[1], " ap=", test[2],
			" damage=", test[3], " hit_open=", open, " hit_low_cover=", covered)
