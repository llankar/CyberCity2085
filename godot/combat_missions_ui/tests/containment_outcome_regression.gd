extends SceneTree
## Drives regional objective terminal states through normal combat actions.
## It never calls _end_combat/_complete_mission or mutates completion state.

func _initialize() -> void:
	call_deferred("run")

func _arg_value(args: PackedStringArray, key: String) -> String:
	for index in range(args.size() - 1):
		if args[index] == key:
			return args[index + 1]
	return ""

func _resolve_enemy_phase(mission) -> void:
	mission._resolve_enemy_turn()
	for frame in range(120):
		if not mission._enemy_handoff_pending:
			return
		await process_frame
	assert(not mission._enemy_handoff_pending, "Enemy presentation did not release the turn")

func run() -> void:
	seed(2085)
	var args := OS.get_cmdline_user_args()
	var expected := _arg_value(args, "--qa-outcome")
	assert(expected in ["victory", "defeat", "retreat"])
	var mission = load("res://scenes/combat_mission_ui.tscn").instantiate()
	mission.handoff_path = _arg_value(args, "--handoff")
	root.add_child(mission)
	for attempt in range(90):
		if mission.battle_started:
			break
		await process_frame
	assert(mission.battle_started)
	var kind := _arg_value(args, "--qa-objective")
	assert(mission.objective.get("type", "") == kind)

	if expected == "defeat":
		assert(kind == "containment")
		var marker := mission.objective.cell as Vector2i
		var breachers: Array[int] = mission._containment_breacher_indices()
		assert(breachers.size() == 1)
		var breacher: int = breachers[0]
		var placed := false
		var width := int(mission.objective.get("breach_half_width_cells", 3))
		for y in range(maxi(0, marker.y - width), mini(mission.GRID_ROWS, marker.y + width + 1)):
			var goal := Vector2i(marker.x, y)
			var start := goal + Vector2i.RIGHT
			if mission._battlefield.is_wall(goal) or mission._battlefield.is_wall(start):
				continue
			if mission._is_cell_occupied(goal, -1, breacher) or mission._is_cell_occupied(start, -1, breacher):
				continue
			mission.enemy_units[breacher].position = start
			placed = true
			break
		assert(placed, "The authored breach needs an unoccupied approach for this fixture.")
		mission.turn_side = "enemy"
		await _resolve_enemy_phase(mission)
		assert(mission._containment_breached())
	elif kind in ["civilian_rescue", "recon_scan"]:
		var stages := 1 if expected == "retreat" else int(mission.objective.progress_needed)
		# Keep active hostiles on the map while isolating the marker/export contract.
		var layout = load("res://scripts/map_wall_layout.gd")
		var markers: Array[Vector2i] = [mission.objective.cell]
		for cell: Array in mission.objective.phase_cells:
			markers.append(Vector2i(cell[0], cell[1]))
		var rear: Array[Vector2i] = layout.largest_floor_region(mission._battlefield, markers[0])
		rear = rear.filter(func(cell: Vector2i):
			return markers.all(func(marker: Vector2i): return cell.distance_squared_to(marker) > 100))
		assert(rear.size() >= mission.enemy_units.size())
		for index in mission.enemy_units.size():
			mission.enemy_units[index]["position"] = rear[index]
		var visited: Array[Vector2i] = []
		for stage in range(stages):
			var marker: Vector2i = mission.objective.cell
			assert(marker not in visited and not mission._battlefield.is_wall(marker))
			if not visited.is_empty():
				assert(not mission._battlefield.find_path(visited.back(), marker).is_empty())
			visited.append(marker)
			var operative: Dictionary = mission.player_units[mission.active_player_index]
			operative["position"] = marker
			assert(not mission._objective_under_guard(operative))
			mission._on_cell_clicked(marker)
			assert(mission.objective_progress == stage + 1, "Stage %d, HP %d, AP %d, status: %s" % [stage, operative.hp, operative.ap, mission.status_line])
			if stage + 1 < stages:
				assert(not mission._objective_interaction_available())
				mission._end_player_turn()
				await _resolve_enemy_phase(mission)
		if expected == "retreat":
			mission._execute_action("RETREAT")
			assert(not mission.battle_ended)
			mission._execute_action("RETREAT")
		print("REGIONAL_PHASES_CHECK_PASSED progress=", stages)
	elif kind == "sabotage_window":
		var operative: Dictionary = mission.player_units[mission.active_player_index]
		var marker: Vector2i = mission.objective.cell
		operative["position"] = marker + Vector2i.LEFT
		assert(not mission._battlefield.is_wall(operative.position) and not mission._objective_under_guard(operative))
		var arming_turn: int = mission.turn_number
		var initial_ap: int = operative.ap
		mission._on_cell_clicked(marker)
		assert(mission.objective_progress == 1 and operative.ap == initial_ap - 1)
		assert(mission.objective.hold_until_turn == arming_turn + 1 and not mission.battle_ended)
		mission._end_player_turn()
		await _resolve_enemy_phase(mission)
		assert(mission.turn_number == arming_turn + 1 and mission._enemy_alive_count() > 0)
		print("SABOTAGE_COUNTERPUSH_CHECK_PASSED")
	elif kind == "defend":
		assert(not mission._defense_zone_breached())
		_check_defense_reaction(mission)
		mission.turn_number = int(mission.objective["defend_turns_required"])
		mission.turn_side = "enemy"
		await _resolve_enemy_phase(mission)
		assert(mission._enemy_alive_count() > 0)
	else:
		var actor := mission.player_units[mission.active_player_index] as Dictionary
		actor["aim"] = 100
		var priority_target: int = mission._assassination_target_index()
		for index in range(mission.enemy_units.size()):
			if kind == "assassination" and index != priority_target:
				continue
			var enemy := mission.enemy_units[index] as Dictionary
			enemy["hp"] = 1
			enemy["defense"] = 0
			enemy["position"] = mission._cell_position(actor) + Vector2i.RIGHT
			for attempt in range(20):
				actor["ap"] = 4
				mission._attack_enemy(index, "Rifle Burst")
				if int(enemy.get("hp", 0)) == 0:
					break
			assert(int(enemy.get("hp", 0)) == 0)
		if kind == "assassination":
			assert(priority_target >= 0 and mission._enemy_alive_count() > 0)

	if mission.turn_side == "ended" and not mission.battle_ended:
		await create_timer(2.0).timeout
	assert(mission.battle_ended)
	assert(mission._results._outcome == expected)
	if expected == "victory":
		assert(mission.objective_completed)
	else:
		assert(not mission.objective_completed)
	var session: Dictionary = mission.handoff.session
	assert(FileAccess.file_exists(session.prepared_path))
	assert(not FileAccess.file_exists(session.result_path))
	mission._results._extract_btn.pressed.emit()
	assert(FileAccess.file_exists(session.result_path))
	print("REGIONAL_NATIVE_OUTCOME_PASSED objective=", kind, " outcome=", expected)
	quit()


func _check_defense_reaction(mission) -> void:
	var enemies: Array[Dictionary] = mission.enemy_units.duplicate(true)
	var squad: Array[Dictionary] = mission.player_units.duplicate(true)
	var marker: Vector2i = mission.objective.cell
	var zone: Array[Vector2i] = load("res://scripts/battlefield.gd").defense_zone_cells(marker)
	var board = mission._battlefield
	var origin := Vector2i(-1, -1)
	var approach := Vector2i.ZERO
	for direction: Vector2i in [Vector2i.RIGHT, Vector2i.LEFT, Vector2i.UP, Vector2i.DOWN]:
		var start := marker + direction * 3
		var step := marker + direction * 2
		var route: Array[Vector2i] = board.find_path(start, marker + direction)
		if route.size() == 3 and route[1] == step and board.has_los(marker, step):
			origin = start
			approach = step
			break
	assert(origin.x >= 0, "Defense fixture needs a clear two-step breach approach.")
	var watcher: Dictionary = mission.player_units[0]
	watcher.merge({"position": marker, "aim": 100, "available_actions": ["Rifle Burst"]}, true)
	var breacher: Dictionary = mission.enemy_units[0]
	for index in range(1, mission.enemy_units.size()):
		mission.enemy_units[index]["hp"] = 0
	var reaction_cells: Array[Vector2i] = []
	var record := func(_attacker: int, is_enemy: bool, _target: int, _target_enemy: bool, _damage: int, _hit: bool):
		if not is_enemy:
			reaction_cells.append(breacher.position)
	var signals := root.get_node("CombatSignals")
	signals.unit_attacked.connect(record)
	for attempt in range(16):
		breacher.merge({"position": origin, "hp": 1, "defense": 0, "ap": 2}, true)
		mission.overwatch_indices.assign([0])
		assert(mission._advance_defense_breacher(0))
		if int(breacher.hp) == 0:
			break
	signals.unit_attacked.disconnect(record)
	assert(not reaction_cells.is_empty())
	assert(reaction_cells.all(func(cell: Vector2i): return cell == approach))
	assert(int(breacher.hp) == 0 and breacher.position not in zone)
	mission.player_units.assign(squad)
	mission.enemy_units.assign(enemies)
	mission.overwatch_indices.clear()
	print("DEFENSE_REACTION_CHECK_PASSED")
