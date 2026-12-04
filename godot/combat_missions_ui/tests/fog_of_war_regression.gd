extends SceneTree

class ResultSink extends Control:
	var outcome := ""
	var result_data: Dictionary = {}

	func show_banner(_side: String, _turn: int) -> void:
		pass

	func show_results(result: String, data: Dictionary, _root: String, _pipe: String, _audio) -> void:
		outcome = result
		result_data = data

class RouteSink extends RefCounted:
	var points: Array[Vector2] = []

	func move_route(route: Array[Vector2], _data: Dictionary) -> void:
		points = route

class ReactionToken extends RefCounted:
	var visual_key := ""
	var position := Vector2.ZERO
	var aimed_at := Vector2.INF
	var hit_feedback: Array[bool] = []

	func attack_lunge(target: Vector2) -> void:
		aimed_at = target

	func play_hit(_damage: int, hit: bool) -> void:
		hit_feedback.append(hit)

class ApproachToken extends ReactionToken:
	var pending: Callable

	func after_move(action: Callable) -> void:
		pending = action


func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var token = load("res://scripts/unit_visual.gd").new()
	root.add_child(token)
	var shot_positions: Array[Vector2] = []
	var approach: Array[Vector2] = [Vector2(10, 0)]
	var retreat: Array[Vector2] = [Vector2(20, 0)]
	token.move_route(approach, {})
	token.after_move(func(): shot_positions.append(token.position))
	token.withdraw_route(retreat, {})
	token._moving.custom_step(0.14)
	assert(shot_positions == [Vector2(10, 0)], "Raider shoots once at the approach destination")
	assert(token.position == Vector2(10, 0), "withdrawal waits for the shot")
	token._moving.custom_step(1.0)
	assert(token.position == Vector2(20, 0))
	token.move_route(approach, {})
	token._moving.custom_step(0.05)
	token.after_move(func(): shot_positions.append(token.position))
	assert(shot_positions.size() == 1, "Follow-up waits even when the approach has already started")
	token._moving.custom_step(1.0)
	assert(shot_positions == [Vector2(10, 0), Vector2(10, 0)])
	token.free()
	var fog = preload("res://scripts/fog_of_war.gd")
	var clear_los := func(_origin: Vector2i, _destination: Vector2i): return true
	var blocked_los := func(origin: Vector2i, destination: Vector2i):
		return not (origin.y == 0 and destination.y == 0 and origin.x < 2 and destination.x > 2)
	var scout := {"hp": 20, "position": Vector2i(0, 0), "vision_range": 15}
	var near := {"hp": 10, "position": Vector2i(0, 15), "vision_range": 15}
	var far := {"hp": 10, "position": Vector2i(0, 16), "vision_range": 15}
	var hidden := {"hp": 10, "position": Vector2i(3, 0), "vision_range": 15}
	assert(fog.can_see(scout, near, clear_los), "target at 15 cells must be visible")
	assert(not fog.can_see(scout, far, clear_los), "target at 16 cells must remain hidden")
	assert(not fog.can_see(scout, hidden, blocked_los), "opaque obstacle must preserve fog behind it")
	var units: Array[Dictionary] = [scout]
	var cells: Dictionary = fog.visible_cells(units, 40, 28, blocked_los)
	assert(cells.has(Vector2i(0, 15)), "vision map must include the fifteenth cell")
	assert(not cells.has(Vector2i(0, 16)), "vision map must exclude the sixteenth cell")
	assert(not cells.has(Vector2i(3, 0)), "vision map leaked behind LOS blocker")
	var cybereyes := {"hp": 20, "position": Vector2i(0, 0), "vision_range": 18}
	assert(fog.can_see(cybereyes, far, clear_los), "Cybereyes Mk III must extend vision to 18")
	var board = load("res://scripts/battlefield.gd").new()
	var walls: Array[Dictionary] = []
	for x in range(40):
		for y in [0, 2]:
			walls.append({"cell": Vector2i(x, y), "solid": true})
	board.configure(Vector2(1280, 720), null, walls, Vector2i(20, 14))
	var mission = load("res://scripts/combat_mission_ui.gd").new()
	mission._battlefield = board
	mission._hud = load("res://scripts/hud_controller.gd").new()
	var base_hud = mission._hud
	mission._hud = load("res://scripts/visual_hud.gd").new()
	mission.objective = {"type": "sabotage_window", "hold_until_turn": 4}
	mission.turn_number = 2
	mission._update_visual_context()
	assert(mission._hud.objective_text == "CHARGE ARMED // Enemy phases left: 2")
	mission.turn_number = 3
	mission._update_visual_context()
	assert(mission._hud.objective_text == "CHARGE ARMED // Enemy phases left: 1")
	mission._hud.free()
	mission._hud = base_hud
	mission.objective = {}
	mission.turn_number = 1
	var start := Vector2i(1, 1)
	mission.player_units.assign([{"hp": 20, "position": Vector2i(13, 1)}])
	mission.enemy_units.assign([
		{"hp": 20, "ap": 4, "position": start, "enemy_subtype": "grunt"},
		{"hp": 20, "position": Vector2i(2, 1)},
	])
	mission._enemy_act(0)
	assert(mission.enemy_units[0]["position"] == start, "pursuit cannot cross an allied unit")
	assert(mission.enemy_units[0]["ap"] == 4, "blocked pursuit consumes no move AP")
	mission.enemy_units.pop_back()
	mission._enemy_act(0)
	assert(mission.enemy_units[0]["position"] == Vector2i(3, 1), "pursuit stops at the first legal shot")
	var no_walls: Array[Dictionary] = []
	board.configure(Vector2(1280, 720), null, no_walls, Vector2i(2, 1))
	mission.enemy_units.assign([
		{"hp": 20, "ap": 2, "position": start, "enemy_subtype": "grunt"},
		{"hp": 20, "position": Vector2i(2, 1)},
	])
	mission._enemy_act(0)
	var pursuit_step: Vector2i = mission.enemy_units[0].position
	assert(pursuit_step.x == start.x and absi(pursuit_step.y - start.y) == 1, "pursuit takes the open side around an allied blocker")
	mission.objective = {"type": "containment", "cell": Vector2i(2, 1)}
	mission.enemy_units.assign([
		{"hp": 20, "ap": 4, "position": Vector2i(5, 1)},
		{"hp": 20, "position": Vector2i(4, 1)},
	])
	var routed_token := RouteSink.new()
	mission._unit_tokens["e0"] = routed_token
	mission._enemy_containment_act(0)
	var detour: Vector2i = mission.enemy_units[0]["position"]
	assert(detour.x == 5 and absi(detour.y - 1) == 1, "breacher detours around an ally")
	assert(routed_token.points == [board.cell_to_world(detour)], "containment animates the validated detour")
	mission._unit_tokens.erase("e0")
	mission.objective["breach_steps_per_phase"] = 3
	mission.enemy_units.assign([{"hp": 20, "ap": 2, "position": Vector2i(7, 1)}])
	mission._enemy_containment_act(0)
	assert(mission.enemy_units[0].position == Vector2i(5, 1), "authored breach speed is capped by available AP")
	mission.player_units.assign([{"hp": 20, "position": Vector2i(20, 1), "available_actions": ["Pistol Shot"]}])
	mission.enemy_units.assign([{"hp": 100, "ap": 2, "position": Vector2i(11, 1)}])
	mission.overwatch_indices.assign([0])
	mission._enemy_containment_act(0)
	assert(mission.enemy_units[0].position == Vector2i(9, 1))
	assert(mission.overwatch_indices.is_empty(), "watcher reacts at the intermediate cell in pistol range")
	var center := Vector2i(20, 14)
	var center_wall: Array[Dictionary] = [{"cell": center, "solid": true}]
	board.configure(Vector2(1280, 720), null, center_wall, center)
	mission.player_units.assign([{"hp": 20, "position": Vector2i(39, 27)}])
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": Vector2i(15, 14)}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0]["position"] == Vector2i(17, 14), "a blocked search goal still permits movement")
	assert(mission.player_units[0]["hp"] == 20, "search cannot attack a hidden target")
	assert(board.find_path(Vector2i(19, 14), center).is_empty(), "exact paths still reject blocked destinations")
	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission.turn_number = 2
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 12), "an enemy already at the center starts patrolling immediately")
	mission.enemy_units[0]["ap"] = 3
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 10), "patrol continues toward its sector across turns")
	mission.turn_number = 9
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 12), "search continues after the initial center sweep")
	assert(mission.player_units[0].hp == 20, "the patrol has no knowledge of hidden targets")
	mission.enemy_units.assign([{"hp": 20, "ap": 1, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 13), "one remaining AP still permits a patrol step")
	assert(mission.player_units[0].hp == 20, "the lone AP was spent on movement")
	var previous_objective: Dictionary = mission.objective
	var patrol_handoff: Dictionary = mission.handoff
	mission.objective = {"type": "data_with_detour", "cell": Vector2i(10, 14)}
	mission.handoff = {"mission": {"tactical_profile": {"objective_bias": 1.2}}}
	mission.enemy_units.assign([{"hp": 20, "ap": 1, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(19, 14), "Objective doctrine patrols toward the installation")
	assert(mission.player_units[0].hp == 20, "The installation does not reveal a hidden player")
	mission.objective_progress = 1
	mission.objective["extraction_cell"] = [10, 14]
	mission.enemy_units.assign([{"hp": 20, "ap": 1, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 13), "The private extraction marker does not redirect patrols")
	mission.objective_progress = 0
	mission.objective = previous_objective
	mission.handoff = patrol_handoff
	mission.enemy_units.assign([{"hp": 20, "ap": 1, "position": center, "enemy_theme": "starver_tide"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 12), "Starver patrol gains one movement-only cell")
	mission.player_units[0].position = Vector2i(20, 10)
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": center, "enemy_theme": "starver_tide"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(20, 11), "Starver pursuit stops adjacent at its extra stride")
	assert(mission.enemy_units[0].ap == 0, "the extra stride preserves precisely the AP needed for one attack")
	mission.player_units[0].hp = 20
	seed(2085)
	for attempt in range(20):
		mission._enemy_attack(0, 0, "grunt")
		if mission.player_units[0].hp < 20:
			break
	assert(mission.player_units[0].hp == 14, "a Starver grunt bite gains two damage over the ordinary grunt attack")
	var approach_shooter := ApproachToken.new()
	var approach_recipient := ReactionToken.new()
	mission._unit_tokens["e0"] = approach_shooter
	mission._unit_tokens["p0"] = approach_recipient
	mission.enemy_units[0]["enemy_theme"] = "corp_samurai_robot"
	var shooter_cell: Vector2i = mission.enemy_units[0].position
	mission._player_visible_cells[shooter_cell] = true
	var approach_outcomes: Dictionary = {}
	for attempt in range(32):
		mission.player_units[0].hp = 20
		approach_shooter.aimed_at = Vector2.INF
		approach_recipient.hit_feedback.clear()
		seed(attempt)
		mission._enemy_attack(0, 0, "grunt")
		var hit: bool = mission.player_units[0].hp < 20
		assert(approach_shooter.pending.is_valid() and approach_shooter.aimed_at == Vector2.INF and approach_recipient.hit_feedback.is_empty())
		approach_shooter.pending.call()
		assert(approach_shooter.aimed_at == approach_recipient.position and approach_recipient.hit_feedback == [hit])
		approach_outcomes[hit] = true
		if approach_outcomes.size() == 2:
			break
	assert(approach_outcomes.size() == 2, "Hit and miss both wait for the firing position")
	mission._player_visible_cells.erase(shooter_cell)
	approach_shooter.aimed_at = Vector2.INF
	approach_recipient.hit_feedback.clear()
	mission.player_units[0].hp = 20
	mission._enemy_attack(0, 0, "grunt")
	approach_shooter.pending.call()
	assert(approach_shooter.aimed_at == Vector2.INF, "Hidden fire must not draw a line from the shooter")
	assert(approach_recipient.hit_feedback.size() == 1, "The target still receives hit or miss feedback")
	mission._unit_tokens.erase("e0")
	mission._unit_tokens.erase("p0")
	mission.player_units[0].hp = 20
	mission.player_units[0].position = Vector2i(20, 7)
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": center, "vision_range": 5, "enemy_subtype": "psi"}])
	mission._unit_tokens["e0"] = routed_token
	mission._enemy_act(0)
	assert(routed_token.points == [
		board.cell_to_world(Vector2i(20, 13)),
		board.cell_to_world(Vector2i(20, 12)),
		board.cell_to_world(Vector2i(20, 11)),
	], "patrol and pursuit animate every accepted step in one route")
	mission._unit_tokens.erase("e0")
	mission.player_units[0].position = Vector2i(39, 27)
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": Vector2i(20, 7)}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position != Vector2i(20, 7), "a reached waypoint advances to another sector")
	var sector_wall: Array[Dictionary] = [{"cell": Vector2i(20, 7), "solid": true}]
	board.configure(Vector2(1280, 720), null, sector_wall, center)
	mission.enemy_units.assign([{"hp": 20, "ap": 3, "position": center}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(18, 14), "blocked sector falls back to a reachable waypoint")
	assert(mission.player_units[0].hp == 20)
	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission.turn_number = 1
	mission.player_units.assign([{"hp": 20, "position": Vector2i(10, 5)}])
	mission.enemy_units.assign([{"hp": 20, "ap": 1, "position": Vector2i(5, 5), "enemy_subtype": "psi"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(6, 5), "one AP can close the distance to a visible target")
	assert(mission.player_units[0].hp == 20, "closing the distance leaves no AP to attack")
	var shooter := {"hp": 20, "position": Vector2i(5, 5)}
	mission.player_units.assign([
		{"hp": 20, "defense": 10, "position": Vector2i(6, 5)},
		{"hp": 20, "defense": 3, "position": Vector2i(9, 5)},
		{"hp": 20, "defense": 0, "position": Vector2i(22, 5)},
	])
	assert(mission._select_visible_player_target(shooter, "grunt", 10) == 0, "grunt prioritizes proximity")
	assert(mission._select_visible_player_target(shooter, "elite", 24) == 1, "elite prioritizes the exposed visible target")
	assert(mission._select_visible_player_target(shooter, "elite", 3) == 0, "elite prefers an available shot")
	var low_wall: Array[Dictionary] = [{"cell": Vector2i(6, 6), "solid": true, "high": false}]
	board.configure(Vector2(1280, 720), null, low_wall, center)
	var covered_guard := {"position": Vector2i(5, 6), "defense": 4}
	var exposed_guard := {"position": Vector2i(5, 5), "defense": 4}
	var cover_shooter := {"position": Vector2i(9, 5), "aim": 5, "psi": 5}
	assert(mission._player_hit_chance(cover_shooter, covered_guard, "FIRE") == 37.0)
	assert(mission._player_hit_chance(cover_shooter, exposed_guard, "FIRE") == 52.0)
	assert(mission._player_hit_chance(cover_shooter, covered_guard, "PSI") == 52.0)
	assert(mission._cover_hit_penalty({"position": Vector2i(4, 6)}, covered_guard, "FIRE") == 0.0)
	mission._hud = load("res://scripts/visual_hud.gd").new()
	mission.selected_action = "Rail Shot"
	mission.player_units.assign([cover_shooter.merged({"hp": 20, "ap": 2})])
	mission.enemy_units.assign([covered_guard.merged({"hp": 20})])
	mission._player_visible_cells[covered_guard.position] = true
	mission._update_visual_context()
	assert(mission._hud.target_info.get("chance_label") == "SHOT: 37 % · COVER −15")
	mission.player_units[0].position = Vector2i(4, 6)
	mission._update_visual_context()
	assert(mission._hud.target_info.get("chance_label") == "SHOT: 52 %")
	mission.selected_action = "Mind Spike"
	mission.player_units[0].position = Vector2i(9, 5)
	mission.player_units[0].psi = 9
	mission._update_visual_context()
	assert(mission._hud.target_info.get("chance_label") == "PSI: 60 %")
	assert("RANGE 12" in mission._hud.target_info.get("detail", ""))
	mission.player_units[0].ap = 0
	mission._update_visual_context()
	assert(mission._hud.target_info.get("chance_label") == "INSUFFICIENT AP")
	mission.player_units[0].position = Vector2i(20, 6)
	mission._update_visual_context()
	assert(mission._hud.target_info.get("chance_label") == "OUT OF RANGE")
	mission._hud.free()
	mission._hud = base_hud
	mission.player_units.assign([{"hp": 20, "position": Vector2i(9, 5)}])
	mission.enemy_units.assign([{"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_subtype": "elite"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0]["position"] == Vector2i(5, 6), "elite moves to low cover toward its target")
	assert(mission.enemy_units[0]["ap"] == 0, "elite spends one AP on repositioning and one on fire")
	mission.enemy_units.assign([{"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_subtype": "grunt"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0]["position"] == Vector2i(5, 5), "grunt holds an available firing position")
	mission.enemy_units.assign([{"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_theme": "raider"}])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(5, 6), "Raider spends remaining AP reaching cover")
	assert(mission.enemy_units[0].ap == 0)
	assert("hits" in mission.combat_log[-1] or "misses" in mission.combat_log[-1], "Raider fired before withdrawing")
	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission.enemy_units.assign([
		{"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_theme": "raider"},
		{"hp": 20, "position": Vector2i(1, 5), "enemy_theme": "raider"},
	])
	mission._enemy_act(0)
	assert(mission.enemy_units[0].position == Vector2i(4, 5), "Raider regroups when no better cover is available")
	assert(mission._raider_withdraw(0, Vector2i(9, 5), 1) == 0, "Raiders already at group distance hold position")
	mission.enemy_units[0].ap = 2
	mission._enemy_act(0)
	assert(mission.enemy_units[0].raider_overwatch and mission.enemy_units[0].ap == 0)
	var guard_token = load("res://scripts/unit_visual.gd").new()
	mission._unit_tokens["e0"] = guard_token
	mission._sync_display()
	assert(guard_token.has_overwatch and guard_token.visible, "A visible Raider advertises its armed reaction")
	mission.player_units[0].position = Vector2i(30, 5)
	mission._sync_display()
	assert(not guard_token.has_overwatch and not guard_token.visible, "Fog hides the stance marker")
	mission._unit_tokens.erase("e0")
	guard_token.free()
	mission.player_units[0].position = Vector2i(30, 5)
	mission._trigger_raider_overwatch(0)
	assert(mission.enemy_units[0].raider_overwatch, "Overwatch ignores hidden or out-of-range agents")
	mission.player_units[0].position = Vector2i(6, 5)
	var reaction_token := ReactionToken.new()
	mission._unit_tokens["e0"] = reaction_token
	mission._unit_tokens["p0"] = ReactionToken.new()
	mission._trigger_raider_overwatch(0)
	assert(reaction_token.aimed_at == board.cell_to_world(Vector2i(6, 5)), "Reaction aims at the traversed cell even while the target sprite is behind")
	mission._unit_tokens.erase("e0")
	mission._unit_tokens.erase("p0")
	assert(not mission.enemy_units[0].has("raider_overwatch"), "Entering range spends the guard shot once")
	var guard: Dictionary = mission.enemy_units[0]
	for status in ["suppressed", "stunned", "panicked"]:
		guard["raider_overwatch"] = true
		guard["status_effects"] = [status]
		assert(not mission._raider_can_react(guard))
		var log_count: int = mission.combat_log.size()
		mission._trigger_raider_overwatch(0)
		assert(not guard.has("raider_overwatch") and mission.combat_log.size() == log_count)
	guard["raider_overwatch"] = true
	mission._apply_hp_damage(guard, int(guard.hp))
	assert(not guard.has("raider_overwatch"), "A lethal hit immediately cancels the guard order")
	mission.enemy_units.assign([
		{"hp": 20, "position": Vector2i(5, 5), "enemy_theme": "raider", "vision_range": 1},
		{"hp": 20, "position": Vector2i(10, 5), "enemy_theme": "raider"},
	])
	mission.player_units.assign([{"hp": 20, "position": Vector2i(7, 5)}])
	assert(Vector2i(7, 5) not in mission._enemy_known_occupied_cells(0))
	assert(mission._raider_withdraw(0, Vector2i(5, 9), 2) == 1)
	assert(mission.enemy_units[0].position == Vector2i(6, 5), "Retreat stops before an unseen blocker")
	mission.player_units.assign([
		{"hp": 20, "max_hp": 20, "position": Vector2i(6, 5)},
		{"hp": 6, "max_hp": 20, "position": Vector2i(9, 5)},
	])
	mission.handoff = {"mission": {"tactical_profile": {"wounded_weight": 38, "distance_weight": 3}}}
	assert(mission._select_visible_player_target(shooter, "grunt", 10) == 1, "Novatek prioritizes wounded targets")
	assert(mission._select_visible_player_target(shooter, "grunt", 2) == 0, "doctrine cannot override range")
	mission.handoff = {"mission": {"tactical_profile": {"distance_weight": 2}}}
	var raider := shooter.duplicate()
	raider["enemy_theme"] = "raider"
	mission.player_units.assign([
		{"hp": 20, "position": Vector2i(6, 5)},
		{"hp": 20, "position": Vector2i(6, 6)},
		{"hp": 20, "position": Vector2i(9, 4)},
	])
	assert(mission._select_visible_player_target(raider, "grunt", 6) == 2, "Raiders prefer a separated target")
	assert(mission._select_visible_player_target(raider, "grunt", 3) == 0, "Raiders prioritize an available shot")
	mission.player_units[1].hp = 0
	assert(mission._select_visible_player_target(raider, "grunt", 6) == 0, "a downed ally no longer provides support")

	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission.handoff = {"mission": {"tactical_profile": {"command_radius_cells": 4}}}
	mission.player_units.assign([
		{"hp": 20, "position": Vector2i(6, 5)},
		{"hp": 20, "position": Vector2i(5, 9)},
	])
	mission.enemy_units.assign([
		{"hp": 20, "position": Vector2i(5, 5), "enemy_theme": "corp_37"},
		{"hp": 20, "position": Vector2i(5, 8), "enemy_theme": "corp_37", "enemy_subtype": "commander"},
	])
	assert(mission._enemy_engagement_target(0, "grunt", 10) == 1, "linked follower shares commander target")
	mission.enemy_units[0]["enemy_theme"] = "corp_37_power_armor"
	assert(mission._linked_enemy_commander(0) == 1, "armored variants link to their parent faction")
	mission.enemy_units[0]["enemy_theme"] = "corp_samurai_robot"
	assert(mission._linked_enemy_commander(0) == -1, "rival corporate units cannot share orders")
	for unit in mission.enemy_units:
		unit["enemy_theme"] = "mutant"
	assert(mission._linked_enemy_commander(0) == -1, "noncorporate leaders cannot use a corporate link")
	for unit in mission.enemy_units:
		unit["enemy_theme"] = "corp_37"
	assert(mission._enemy_hit_chance(0, 0, "FIRE", 60.0) == 50.0)
	assert(mission._enemy_hit_chance(0, 0, "PSI", 60.0) == 48.0)
	assert(mission._enemy_engagement_target(0, "grunt", 2) == 0, "follower cannot fire beyond range")
	mission.enemy_units[0]["vision_range"] = 2
	assert(mission._enemy_engagement_target(0, "grunt", 10) == 0, "command link cannot reveal targets")
	mission.enemy_units[0].erase("vision_range")
	mission.enemy_units[1]["status_effects"] = ["suppressed"]
	assert(mission._enemy_engagement_target(0, "grunt", 10) == 0, "suppressed commander loses the link")
	mission.enemy_units[1]["status_effects"] = []
	mission.enemy_units[0].enemy_subtype = "heavy"
	mission.enemy_units[0].ap = 2
	mission.player_units[1].ap = 4
	mission.player_units[1].defense = 0
	var suppression_seed := 0
	seed(suppression_seed)
	while randf() >= 0.7:
		suppression_seed += 1
		seed(suppression_seed)
	seed(suppression_seed)
	mission._enemy_act(0)
	assert(mission.enemy_units[0].ap == 0, "Linked heavy spends two AP on suppression")
	assert("suppressed" in mission.player_units[1].status_effects)
	assert(mission._player_move_budget(mission.player_units[1]) == 2 and mission.player_units[1].ap == 4)
	mission.active_player_index = 1
	mission._hud = load("res://scripts/visual_hud.gd").new()
	mission._update_visual_context()
	assert(mission._hud.action_tooltips["Move"].begins_with("Move up to 2 tiles."))
	assert("Suppressed:" in mission._hud.action_tooltips["Move"])
	mission._hud.free()
	mission._hud = base_hud
	mission._move_active_unit_to(Vector2i(8, 9))
	assert(mission.status_line.begins_with("Suppressed:"))
	mission.battle_started = true
	mission.selected_action = "MOVE"
	mission._visual_cell_hovered(Vector2i(7, 9))
	assert(board.path_cells.size() == 3)
	mission._visual_cell_hovered(Vector2i(8, 9))
	assert(board.path_cells.is_empty(), "Suppression hides routes beyond the reduced movement budget")
	assert(board.path_cover_label.is_empty())
	var low_barricade: Array[Dictionary] = [{"cell": Vector2i(8, 9), "solid": true, "high": false}]
	board.configure(Vector2(1280, 720), null, low_barricade, center)
	var saved_enemies: Array[Dictionary] = mission.enemy_units.duplicate(true)
	var saved_visibility: Dictionary = mission._player_visible_cells.duplicate()
	mission.enemy_units.assign([
		{"hp": 20, "position": Vector2i(9, 9)},
		{"hp": 20, "position": Vector2i(7, 12)},
		{"hp": 20, "position": Vector2i(10, 9)},
	])
	mission._player_visible_cells = {Vector2i(7, 9): true, Vector2i(9, 9): true, Vector2i(7, 12): true}
	mission._visual_cell_hovered(Vector2i(7, 9))
	assert(board.path_cover_label == "LOW COVER 1/2", "Only visible threats with LOS count")
	mission._player_visible_cells.erase(Vector2i(9, 9))
	mission._visual_cell_hovered(Vector2i(7, 9))
	assert(board.path_cover_label.is_empty(), "Hidden threats must not reveal cover status")
	mission.player_units[1].position = Vector2i(7, 9)
	mission._player_visible_cells[Vector2i(9, 9)] = true
	mission._player_visible_cells[Vector2i(7, 8)] = true
	mission._visual_cell_hovered(Vector2i(7, 8))
	assert(board.path_cover_label == "LEAVES COVER")
	mission._player_visible_cells.erase(Vector2i(7, 8))
	mission._visual_cell_hovered(Vector2i(7, 8))
	assert(board.path_cover_label.is_empty(), "Unseen destinations must not reveal cover status")
	mission.player_units[1].position = Vector2i(5, 9)
	mission.enemy_units.assign(saved_enemies)
	mission._player_visible_cells = saved_visibility
	mission.battle_started = false
	assert(mission.player_units[1].position == Vector2i(5, 9) and mission.player_units[1].ap == 4)
	mission.active_player_index = 0
	var link_wall: Array[Dictionary] = [{"cell": Vector2i(5, 6), "solid": true}]
	board.configure(Vector2(1280, 720), null, link_wall, center)
	assert(mission._linked_enemy_commander(0) == -1, "opaque wall breaks commander link")
	assert(mission._enemy_hit_chance(0, 0, "FIRE", 60.0) == 48.0)
	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission.player_units.assign([{"hp": 40, "defense": 0, "position": Vector2i(8, 5)}])
	mission.enemy_units.assign([
		{"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_theme": "novatek_hybrid", "enemy_subtype": "elite"},
	])
	mission._player_visible_cells[Vector2i(5, 5)] = true
	mission._enemy_act(0)
	assert(mission.enemy_units[0].precision_lock == [0, 8, 5] and mission.player_units[0].hp == 40)
	mission._hud = load("res://scripts/visual_hud.gd").new()
	mission._update_visual_context()
	assert(mission._hud.precision_targets.has(0), "A valid visible lock warns the targeted agent")
	assert(board.precision_lock_cells.has(Vector2i(8, 5)))
	assert("Precision lock" in mission._hud.action_tooltips["Move"])
	mission._player_visible_cells.erase(Vector2i(5, 5))
	mission._update_visual_context()
	assert(mission._hud.precision_targets.is_empty(), "A hidden shooter does not disclose its lock")
	assert(board.precision_lock_cells.is_empty())
	mission._player_visible_cells[Vector2i(5, 5)] = true
	assert(not mission._precision_target_valid(mission.enemy_units[0], 0, Vector2i(7, 5), 10))
	mission.player_units[0].position = Vector2i(9, 5)
	mission._update_visual_context()
	assert(mission._hud.precision_targets.is_empty(), "Leaving the marked cell clears the warning")
	assert(board.precision_lock_cells.is_empty())
	mission._hud.free()
	mission._hud = base_hud
	mission.enemy_units[0].ap = 2
	mission._enemy_act(0)
	assert(not mission.enemy_units[0].has("precision_lock"), "Movement spoils the original lock")
	assert(mission.enemy_units[0].ap == 0, "Spoiled aim costs one AP before an ordinary shot")
	mission.enemy_units[0].ap = 2
	mission._enemy_act(0)
	assert(mission.enemy_units[0].precision_lock == [0, 9, 5])
	mission.player_units[0].hp = 40
	mission.enemy_units[0].ap = 2
	seed(suppression_seed)
	mission._enemy_act(0)
	assert(mission.player_units[0].hp in [22, 31] and mission.enemy_units[0].ap == 0, "Holding the marked tile allows the boosted shot")
	mission.player_units[0].position = Vector2i(8, 5)
	mission.enemy_units[0] = {"hp": 20, "ap": 2, "position": Vector2i(5, 5), "enemy_theme": "mutant", "enemy_subtype": "heavy"}
	mission._enemy_act(0)
	assert(mission.enemy_units[0].sludge_aim == [8, 5])
	mission.player_units[0].position = Vector2i(9, 5)
	mission.enemy_units[0].ap = 2
	mission._enemy_act(0)
	assert(mission.enemy_units[0].sludge_cell == [8, 5] and mission.enemy_units[0].ap == 0)
	mission.player_units[0].hp = 20
	mission.player_units[0].ap = 4
	mission._apply_player_sludge()
	assert(mission.player_units[0].hp == 20 and mission.player_units[0].ap == 4, "Sludge does not follow a moving target")
	mission.player_units[0].position = Vector2i(8, 5)
	mission._apply_player_sludge()
	assert(mission.player_units[0].hp == 19 and mission.player_units[0].ap == 3, "The marked tile costs HP and AP on exposure")
	mission.player_units[0].hp = 1
	mission._apply_player_sludge()
	assert(mission.player_units[0].hp == 0 and mission.player_units[0].ap == 0, "Lethal sludge leaves no actions")
	mission.enemy_units.clear()
	for action in ["EXTRACT", "RESCUE", "HACK"]:
		mission.objective = {"needs_marker": true, "action_key": action}
		assert(not mission._elimination_objective_met(), "an interactive objective still requires its action")
	mission.objective = {"needs_marker": false, "type": "kill_all"}
	assert(mission._elimination_objective_met(), "elimination missions still reward clearing the board")
	var generator = load("res://scripts/encounter_generator.gd").new()
	mission.objective = generator.build_objective("data_with_detour", 40, 28)
	assert(mission.objective.progress_needed == 2, "data download takes two interactions")
	assert(mission.objective.interact_range == 1, "new objectives use the same one-cell reach as Arcade")
	mission.battle_ended = true # Skip presentation in the headless fixture.
	mission.turn_number = 1
	mission.active_player_index = 0
	mission.player_units.assign([{"hp": 20, "ap": 3}, {"hp": 20, "ap": 3}])
	mission._interact_with_objective()
	assert(mission.objective_progress == 1 and not mission.objective_completed)
	assert(mission.objective.label == "Complete Download", "the terminal shows the second data theft step")
	assert(mission.player_units[0].ap == 2)
	mission.active_player_index = 1
	mission._interact_with_objective()
	assert(mission.objective_progress == 1 and mission.player_units[1].ap == 3)
	mission.turn_number += 1
	assert(mission._objective_interaction_available(), "next squad turn can complete the download")
	var layout = load("res://scripts/map_wall_layout.gd")
	mission.objective = generator.build_objective("safe_extraction", 40, 28)
	mission.player_units.assign([{"hp": 20, "ap": 3, "position": Vector2i(1, 1)}])
	mission.active_player_index = 0
	mission.objective_progress = 0
	layout.place_encounter(mission.player_units, mission.enemy_units, mission.objective, board)
	var witness: Vector2i = mission.objective.cell
	mission.battle_started = true
	mission.battle_ended = false
	mission.turn_side = "player"
	mission.selected_action = "Rail Shot"
	mission.player_units[0].position = witness - Vector2i(2, 0)
	mission._on_cell_clicked(witness, true)
	assert(mission.objective_progress == 0 and mission.player_units[0].ap == 3)
	mission.player_units[0].position = witness - Vector2i(1, 0)
	mission.enemy_units.assign([{"hp": 20, "position": witness}])
	mission._update_player_visibility()
	mission.selected_action = "MOVE"
	mission._on_cell_clicked(witness, true)
	assert(mission.objective_progress == 0 and mission.player_units[0].ap == 3)
	assert("is contested" in mission.status_line)
	mission.selected_action = "Rail Shot"
	mission.player_units[0].ap = 1
	mission.selected_target_index = -1
	mission._on_cell_clicked(witness, true)
	assert(mission.selected_target_index == 0 and mission.objective_progress == 0,
		"a selected attack targets the visible hostile on the marker")
	assert(mission.player_units[0].ap == 1, "insufficient AP cannot fire or spend objective AP")
	mission.player_units[0].ap = 3
	mission.enemy_units[0].hp = 0
	mission.enemy_units.append({"hp": 20, "position": witness + Vector2i(0, 1)})
	mission.selected_action = "Missile Salvo"
	mission._update_player_visibility()
	mission._visual_cell_hovered(witness)
	assert(board.blast_preview_center == witness)
	var was_visual: bool = mission.visual_mode
	mission.visual_mode = false
	mission._on_cell_clicked(witness, true)
	mission.visual_mode = was_visual
	assert(mission.objective_progress == 0 and mission.player_units[0].ap == 1)
	assert(mission.enemy_units[1].hp == 11, "Clicking the empty objective resolves the aimed blast")
	mission.enemy_units[1].hp = 0
	mission.player_units[0].ap = 3
	mission.selected_action = "MOVE"
	mission._on_cell_clicked(witness, true)
	assert(mission.objective_progress == 1 and mission.player_units[0].ap == 2)
	mission.battle_ended = true
	var exit: Vector2i = mission.objective.cell
	assert(exit != witness and not board.is_wall(exit), "witness secured reveals a distinct floor marker")
	assert(absi(exit.x - witness.x) + absi(exit.y - witness.y) > mission.objective.interact_range)
	assert(not board.find_path(witness, exit).is_empty(), "extraction stays reachable")
	assert(board.objective_cell == exit and mission.objective.label == "Reach Extraction")
	mission._hud = load("res://scripts/visual_hud.gd").new()
	mission._update_visual_context()
	assert(mission._hud.objective_text == "1/2 // Reach Extraction // NEXT TURN")
	mission.turn_number += 1
	mission._update_visual_context()
	assert(mission._hud.objective_text == "1/2 // Reach Extraction")
	mission.turn_number -= 1
	mission._hud.free()
	mission._hud = base_hud
	assert(not mission.objective_completed and not mission._objective_interaction_available())
	mission.objective = generator.build_objective("data_with_detour", 40, 28)
	mission.objective_progress = 0
	mission.turn_number = 1
	mission.player_units[0].ap = 3
	layout.place_encounter(mission.player_units, mission.enemy_units, mission.objective, board)
	var terminal: Vector2i = mission.objective.cell
	mission.player_units[0].position = terminal - Vector2i(1, 0)
	mission.enemy_units.assign([{"hp": 20, "position": terminal + Vector2i(1, 0)}])
	mission.battle_ended = false
	mission._sync_display()
	assert("field proxy (1 AP, one extra step)" in mission.status_line)
	mission.battle_ended = true
	mission._interact_with_objective()
	assert(mission.objective.progress_needed == 3 and mission.objective_progress == 1)
	assert(mission.objective.cell != terminal and mission.objective.label == "Establish Field Proxy")
	assert(not board.find_path(terminal, mission.objective.cell).is_empty())
	mission.turn_number += 1
	mission.player_units[0].position = mission.objective.cell
	mission._interact_with_objective()
	assert(mission.objective_progress == 2 and not mission.objective_completed)
	assert(mission.objective.label == "Complete Download")
	var sink := ResultSink.new()
	mission._banner = sink
	mission._results = sink
	mission.player_units[0]["name"] = "Witness Escort"
	mission.player_units[0]["max_hp"] = 20
	mission.turn_number += 1
	mission._interact_with_objective()
	assert(sink.outcome == "victory" and mission.objective_completed)
	mission.enemy_units.clear()
	mission.objective = generator.build_objective("sabotage_window", 40, 28)
	mission.objective_completed = false
	mission.objective_progress = 0
	mission.player_units[0].ap = 3
	mission._interact_with_objective()
	assert(not mission.objective_completed)
	assert(mission.objective.hold_until_turn == mission.turn_number + 1)
	mission._interact_with_objective()
	assert(mission.player_units[0].ap == 2, "arming only spends AP once")
	assert(not mission._elimination_objective_met(), "clearing hostiles cannot skip the hold")
	var armed_turn: int = mission.turn_number
	for survives in [false, true]:
		mission.turn_number = armed_turn
		mission.turn_side = "enemy"
		mission.objective_completed = false
		mission.player_units[0].hp = 20 if survives else 0
		mission._resolve_enemy_turn()
		assert(sink.outcome == ("victory" if survives else "defeat"))
		assert(mission.objective_completed == survives)
		assert(sink.result_data.objective_total == 2)
		assert(sink.result_data.objective_progress == (2 if survives else 1))
	mission.objective = generator.build_objective("defend", 40, 28)
	mission.objective.cell = Vector2i(14, 14)
	mission.player_units[0].hp = 20
	mission.turn_number = 3
	mission.turn_side = "enemy"
	mission.objective_completed = false
	sink.outcome = ""
	assert(not mission._elimination_objective_met())
	var handoff_tokens: Array = []
	var arrivals: Array[int] = []
	for step_count in [1, 3]:
		var mover = load("res://scripts/unit_visual.gd").new()
		root.add_child(mover)
		var route: Array[Vector2] = []
		for cell in range(1, step_count + 1):
			route.append(Vector2(cell * 10, 0))
		mover.move_route(route, {})
		mover.after_move(func(): arrivals.append(step_count))
		mission._unit_tokens["e%d" % handoff_tokens.size()] = mover
		handoff_tokens.append(mover)
	mission._resolve_enemy_turn()
	assert(mission.turn_side == "enemy" and mission.turn_number == 3)
	handoff_tokens[0]._moving.custom_step(0.20)
	handoff_tokens[1]._moving.custom_step(0.20)
	mission._try_finish_enemy_turn()
	assert(arrivals == [1] and mission.turn_side == "enemy")
	handoff_tokens[1]._moving.custom_step(0.30)
	var fx = preload("res://scripts/combat_visual_fx.gd")
	mission._enemy_feedback_until = mission.elapsed_time + fx.BALLISTIC_TRAIL_TIME
	mission._try_finish_enemy_turn()
	assert(arrivals == [1, 3] and mission.turn_side == "enemy")
	mission.elapsed_time += fx.BALLISTIC_TRAVEL_TIME
	mission._try_finish_enemy_turn()
	assert(mission.turn_side == "enemy", "The tracer is still visible at impact")
	mission.elapsed_time += fx.BALLISTIC_TRAIL_TIME - fx.BALLISTIC_TRAVEL_TIME + 0.01
	mission._try_finish_enemy_turn()
	assert(arrivals == [1, 3] and mission.turn_side == "player" and mission.turn_number == 4)
	for slot in handoff_tokens.size():
		mission._unit_tokens.erase("e%d" % slot)
		handoff_tokens[slot].free()
	assert(sink.outcome.is_empty() and mission.objective_progress == 3)
	mission.turn_side = "enemy"
	mission._resolve_enemy_turn()
	assert(sink.outcome == "victory" and mission.objective_progress == 4)
	mission.turn_side = "enemy"
	mission.turn_number = 4
	mission.objective_completed = false
	mission.enemy_units.assign([{"hp": 20, "position": Vector2i(16, 14)}])
	mission.battle_ended = false
	mission._resolve_enemy_turn()
	assert(mission.enemy_units[0].position == Vector2i(15, 14), "breacher advances to the defense zone")
	assert(sink.outcome == "defeat" and not mission.objective_completed)
	mission.objective.cell = Vector2i(14, 14)
	mission.enemy_units[0].position = Vector2i(15, 14)
	layout.place_encounter(mission.player_units, mission.enemy_units, mission.objective, board)
	assert(not mission._defense_zone_breached(), "deployment cannot place a guard inside the marked defense zone")
	mission.objective = generator.build_objective("containment", 40, 28)
	mission.objective.cell = Vector2i(14, 14)
	mission.enemy_units.assign([{"hp": 20, "position": Vector2i(13, 14)}])
	mission.turn_side = "enemy"
	mission.battle_ended = false
	sink.outcome = ""
	mission._resolve_enemy_turn()
	assert(sink.outcome == "defeat" and "Containment failed" in mission.status_line)
	assert(sink.result_data.get("failure_reason") == "containment_breach")
	var results = load("res://scripts/mission_results.gd").new()
	results._result = sink.result_data
	results._outcome = sink.outcome
	assert(results._payload("confirmed").get("failure_reason") == "containment_breach")
	results.free()
	assert(mission.enemy_units[0].position == Vector2i(13, 14), "an existing breach ends the phase before movement")
	mission.player_units.assign([
		{"name": "Oracle", "hp": 20, "ap": 3, "stress": 0, "available_actions": []},
		{"name": "Rook", "hp": 0, "stress": 35},
		{"name": "Vera", "hp": 10, "stress": 0},
	])
	mission.active_player_index = 0
	mission.player_units[2].stress = 8
	mission._apply_psi_focus()
	assert(mission.player_units[0].ap == 3 and mission.player_units[2].stress == 8, "focus requires the operative's available action")
	mission.player_units[0]["available_actions"] = ["Psi Focus"]
	mission.player_units[2].stress = 0
	mission._apply_psi_focus()
	assert(mission.player_units[0].ap == 3 and mission.player_units[1].stress == 35)
	mission.player_units[2].stress = 8
	mission._apply_psi_focus()
	assert(mission.player_units[0].ap == 2 and mission.player_units[2].stress == 0)
	assert(mission.player_units[1].stress == 35 and "8 stress" in mission.status_line)
	var guard_actor: Dictionary = mission.player_units[0]
	var was_ended: bool = mission.battle_ended
	mission.battle_ended = false
	var was_started: bool = mission.battle_started
	var old_side: String = mission.turn_side
	mission.battle_started = true
	mission.turn_side = "player"
	guard_actor["defense"] = 4
	guard_actor["ap"] = 1
	mission._execute_action("Defend")
	assert(guard_actor.ap == 0 and guard_actor.defense == 7 and 0 in mission.defend_indices)
	mission._execute_action("Defend")
	assert(guard_actor.ap == 0 and guard_actor.defense == 4 and 0 not in mission.defend_indices)
	mission._execute_action("Defend")
	assert(guard_actor.defense == 4 and mission.status_line == "Defend requires 1 AP.")
	guard_actor.merge({"position": Vector2i(4, 4), "ap": 2, "available_actions": ["First Aid"], "campaign_name": "Oracle"}, true)
	var wounded := {"hp": 8, "max_hp": 10, "position": Vector2i(6, 4), "status_effects": ["bleeding"], "campaign_name": "Vera"}
	mission.player_units[2] = wounded
	mission._execute_action("First Aid")
	mission._on_unit_clicked(2, false)
	assert(wounded.hp == 8 and guard_actor.ap == 2)
	wounded["position"] = Vector2i(5, 4)
	mission._on_unit_clicked(2, false)
	assert(wounded.hp == 10 and guard_actor.ap == 1 and wounded.status_effects.is_empty())
	assert(guard_actor.ally_hp_restored == 2 and guard_actor.rescued_allies == {"Vera": true})
	mission._on_unit_clicked(2, false)
	assert(guard_actor.ap == 1)
	wounded["status_effects"] = ["bleeding"]
	guard_actor["ap"] = 2
	mission._on_unit_clicked(2, false)
	assert(wounded.hp == 10 and wounded.status_effects.is_empty() and guard_actor.ap == 1)
	assert(guard_actor.ally_hp_restored == 2, "Stopping bleeding alone must not add healing credit")
	wounded["hp"] = 9
	wounded["ap"] = 1
	var other_ap: int = mission.player_units[1].get("ap", 0)
	mission.player_units[1]["ap"] = 0
	mission._on_unit_clicked(2, false)
	assert(wounded.hp == 10 and guard_actor.ap == 0)
	assert(mission.active_player_index == 2 and mission.selected_action == "MOVE")
	mission.player_units[1]["ap"] = other_ap
	mission.active_player_index = 0
	mission._hud.active_player_idx = 0
	mission.selected_action = "MOVE"
	mission.battle_ended = was_ended
	mission.battle_started = was_started
	mission.turn_side = old_side
	var psi_target := {"defense": 5}
	var phantom := {"aim": 5, "position": Vector2i(1, 1)}
	var lock_target := {"defense": 5, "position": Vector2i(2, 1)}
	assert(mission._player_hit_chance(phantom, lock_target, "FIRE", "Sensor Lock") ==
		mission._player_hit_chance(phantom, lock_target, "FIRE", "EMP Pulse") + 20)
	assert(mission._action_damage("Sensor Lock") < mission._action_damage("EMP Pulse"))
	assert(mission._action_range("Sensor Lock") < mission._action_range("EMP Pulse"))
	assert(mission._player_hit_chance({"psi": 8}, psi_target, "PSI") ==
		mission._player_hit_chance({"psi": 5}, psi_target, "PSI") + 6)
	var medical_healing := {"Trauma Patch": 12, "Med Kit Pro": 16, "Nano-Repair Kit": 18}
	for item in medical_healing:
		var patient := {"name": "Oracle", "hp": 10, "max_hp": 40, "ap": 3, "available_actions": [item]}
		mission.player_units[0] = patient
		mission._apply_medical_utility(item)
		assert(patient.hp == 10 + medical_healing[item])
		assert(patient.ap == 2 and item in mission.status_line)
		patient.hp = 39
		mission._apply_medical_utility(item)
		assert(patient.hp == 39 and patient.ap == 2 and "already used" in mission.status_line)
		mission.turn_number += 1
		mission._apply_medical_utility(item)
		assert(patient.hp == 40 and patient.ap == 1)
		assert(patient.medical_utility_turn == mission.turn_number)
		mission._apply_medical_utility(item)
		assert(patient.ap == 1)
		patient.hp = 20
		patient.available_actions = []
		mission._apply_medical_utility(item)
		assert(patient.hp == 20 and patient.ap == 1)
	assert(mission._attack_audio_event({}, "Mind Spike", "PSI") == "psi")
	mission._configure_visual_hud()
	mission._hud.size = Vector2(1280, 720)
	mission._hud.player_units.assign([{"available_actions": [
		"Move", "Psi Focus", "Trauma Patch", "VTOL Heavy Strike",
		"Adrenaline Shot", "Smoke Grenade", "Tactical Scanner", "Stim Pack", "Hacking Module",
	]}])
	mission._hud._rebuild_agent_actions()
	assert(mission._hud._visible_actions == [
		"Move", "Psi Focus", "Trauma Patch", "VTOL Heavy Strike", "RETREAT", "NEXT", "END TURN",
	])
	assert("1 AP" in mission._hud._action_btns["Psi Focus"].tooltip_text)
	assert("25 stress per living" in mission._hud._action_btns["Psi Focus"].tooltip_text)
	assert("12 HP to this agent" in mission._hud._action_btns["Trauma Patch"].tooltip_text)
	var previous_handoff: Dictionary = mission.handoff
	mission.handoff = {"mission": {"starting_enemy_count": 8}}
	var encounter := preload("res://scripts/encounter_generator.gd").new()
	var authored_units: Array[Dictionary] = encounter.generate(mission.handoff, mission.GRID_COLS, mission.GRID_ROWS)["enemy_units"]
	var starver_units: Array[Dictionary] = encounter.generate({"mission": {
		"title": "STORY", "starting_enemy_count": 8, "risk_level": 10, "enemy_theme": "starver_tide",
	}}, mission.GRID_COLS, mission.GRID_ROWS)["enemy_units"]
	assert(starver_units.size() == 8)
	for enemy in starver_units:
		assert(enemy.enemy_subtype in ["grunt", "heavy"], "Starver packs contain no ranged specialists")
		assert(mission._subtype_attack_range(enemy.enemy_subtype, enemy.enemy_theme) == 1)
	assert(mission._subtype_attack_range("sniper", "corp_samurai") > 1)
	var spawn_cells := {}
	for enemy in authored_units:
		spawn_cells[enemy.position] = true
	assert(authored_units.size() == 8 and spawn_cells.size() == 8, "authored encounters are not truncated or stacked")
	mission.handoff = {"squad": [
		{"name": "Armed", "available_actions": ["Move", "Pistol Shot"]},
		{"name": "Unarmed", "available_actions": ["Move", "Defend", "Overwatch"]},
	]}
	mission._hud.player_units.assign(mission._build_player_units())
	mission._hud.active_player_idx = 0
	mission._hud._rebuild_agent_actions()
	assert("Overwatch" in mission._hud._visible_actions)
	mission._hud.active_player_idx = 1
	mission._hud._rebuild_agent_actions()
	assert("Overwatch" not in mission._hud._visible_actions)
	mission.handoff = previous_handoff
	mission.player_units.assign([{"name": "Oracle", "hp": 20, "max_hp": 20, "ap": 3, "position": Vector2i(1, 1)}])
	mission.enemy_units.clear()
	for kind in ["civilian_rescue", "recon_scan"]:
		mission.objective = generator.build_objective(kind, 40, 28)
		mission.objective_progress = 0
		mission.objective_completed = false
		sink.outcome = ""
		layout.place_encounter(mission.player_units, mission.enemy_units, mission.objective, board)
		var visited: Array[Vector2i] = []
		for step in range(3):
			var marker: Vector2i = mission.objective.cell
			assert(not board.is_wall(marker) and marker not in visited)
			if not visited.is_empty():
				assert(not board.find_path(visited.back(), marker).is_empty())
			visited.append(marker)
			assert(mission.objective.label == mission.objective.phase_labels[step])
			mission.player_units[0].position = marker
			mission.player_units[0].ap = 2
			mission._interact_with_objective()
			assert(mission.objective_progress == step + 1)
			if step < 2:
				assert(sink.outcome.is_empty() and not mission._objective_interaction_available())
			mission.turn_number += 1
		assert(sink.outcome == "victory" and mission.objective_completed)
	mission.objective = {}
	mission.enemy_units.clear()
	mission.player_units[0].defense = 7
	mission.player_units[0].base_ap = 5
	mission.player_units[0].ap = 1
	mission.player_units.append({"hp": 20, "stress": 80, "base_ap": 5, "ap": 0, "position": Vector2i(2, 1)})
	mission.player_units.append({"hp": 20, "base_ap": 3, "ap": 0, "position": Vector2i(3, 1)})
	mission.player_units.append({"hp": 0, "base_ap": 4, "ap": 0, "position": Vector2i(4, 1)})
	mission.defend_indices.assign([0])
	mission._end_player_turn()
	assert(mission.turn_side == "enemy" and mission.defend_indices == [0])
	assert(mission.player_units[0].defense == 7, "guard protects during the enemy phase")
	assert(mission.player_units[0].ap == 1, "AP refills only on return to the player")
	mission._resolve_enemy_turn()
	assert(mission.turn_side == "player" and mission.defend_indices.is_empty())
	assert(mission.player_units[0].defense == 4, "guard bonus expires without stacking")
	assert(mission.player_units.map(func(unit: Dictionary) -> int: return unit.ap) == [5, 2, 3, 0])
	mission.player_units[0].available_actions = ["Rifle Burst", "Overwatch"]
	mission.player_units[0].position = Vector2i(0, 0)
	mission.enemy_units.assign([{"name": "Patrol", "hp": 20, "position": Vector2i(16, 0)}])
	mission.battle_started = true
	mission.battle_ended = false
	mission._execute_action("Overwatch")
	assert(mission.player_units[0].ap == 4 and mission.overwatch_indices == [0])
	mission._trigger_overwatch(0)
	assert(mission.overwatch_indices == [0], "hidden enemies cannot trigger reaction fire")
	mission.enemy_units[0].position = Vector2i(5, 0)
	mission._trigger_overwatch(0)
	assert(mission.overwatch_indices.is_empty() and mission.player_units[0].ap == 4)
	var log_size: int = mission.combat_log.size()
	mission._trigger_overwatch(0)
	assert(mission.combat_log.size() == log_size, "the reaction is spent only once")
	mission.player_units.resize(1)
	var hostile_start := Vector2i(11, 0)
	mission.enemy_units.assign([{"name": "Patrol", "enemy_subtype": "grunt", "hp": 20, "position": hostile_start}])
	mission.combat_log.clear()
	mission._execute_action("Overwatch")
	mission._end_player_turn()
	mission._resolve_enemy_turn()
	assert(mission.enemy_units[0].position != hostile_start, "the hostile spends AP approaching pistol range")
	assert(mission.combat_log.count("Oracle fires on overwatch.") == 1, "hostile movement triggers exactly one reaction")
	assert(mission.turn_side == "player" and mission.player_units[0].ap == 5)
	mission.combat_log.clear()
	mission._execute_action("Overwatch")
	mission._end_player_turn()
	mission._resolve_enemy_turn()
	assert(not "Oracle fires on overwatch." in mission.combat_log, "a stationary hostile does not trigger a reaction")
	assert(mission.overwatch_indices.is_empty(), "unused overwatch expires")
	mission.enemy_units.assign([
		{"hp": 30, "position": Vector2i(14, 0)},
		{"hp": 1, "position": Vector2i(16, 0)},
	])
	mission.selected_action = "Missile Salvo"
	mission.visual_mode = false
	mission._update_player_visibility()
	assert(mission._is_enemy_visible_to_player(0) and not mission._is_enemy_visible_to_player(1))
	mission._visual_cell_hovered(Vector2i(13, 1))
	assert(board.blast_preview_cells.size() == 12 and Vector2i(13, 1) in board.blast_preview_cells)
	mission._visual_cell_hovered(Vector2i(14, 0))
	assert(Vector2i(16, 0) in board.blast_preview_cells)
	assert(board.blast_visible_targets == [Vector2i(14, 0)], "Blast highlights reveal only confirmed enemy positions")
	assert(board.blast_preview_label == "%d AP  /  1 VISIBLE  /  −%d HP" % [
		mission._action_ap_cost("Missile Salvo"), mission._action_damage("Missile Salvo")],
		"Visible HP estimate excludes a hidden enemy within the blast")
	mission.enemy_units[0].hp = 5
	mission._visual_cell_hovered(Vector2i(14, 0))
	assert(board.blast_preview_label.ends_with("−5 HP  /  KOs: 1"),
		"Forecast counts only the visible lethal hit")
	mission.enemy_units[0].hp = 30
	mission.enemy_units[1].hp = 30
	mission.selected_action = "VTOL Heavy Strike"
	mission.heavy_strike_available = true
	mission.heavy_strike_used = true
	mission._visual_cell_hovered(Vector2i(14, 0))
	assert(board.blast_preview_cells.is_empty(), "An expended support strike never previews")
	mission.heavy_strike_used = false
	mission.heavy_strike_available = false
	mission.selected_action = "Missile Salvo"
	mission._visual_cell_hovered(Vector2i(16, 0))
	assert(board.blast_preview_cells.is_empty(), "a hidden center has no blast preview")
	assert(board.blast_visible_targets.is_empty(), "A rejection must never disclose enemy positions")
	assert(board.blast_preview_label == "FOG OF WAR")
	mission._apply_missile_salvo(Vector2i(16, 0))
	assert(mission.player_units[0].ap == 5 and mission.enemy_units[1].hp == 30)
	assert("hidden by fog" in mission.status_line)
	mission.selected_target_index = 0
	mission.turn_side = "enemy"
	mission._confirm_tactical_action("ENTER")
	assert(mission.player_units[0].ap == 5 and mission.enemy_units[0].hp == 30)
	mission.turn_side = "player"
	mission._execute_action("RETREAT")
	mission._on_cell_clicked(Vector2i(14, 0))
	assert(not mission.pending_retreat_confirmation and mission.player_units[0].ap == 5)
	mission._execute_action("END TURN")
	mission._on_unit_clicked(0, true)
	assert(not mission.pending_end_turn_confirmation and mission.enemy_units[0].hp == 30)
	mission._confirm_tactical_action("ENTER")
	assert(mission.enemy_units[0].hp < 30 and mission.enemy_units[1].hp < 30)
	assert("Confirmed hits: 1." in mission.combat_log.back(), "blast feedback excludes hidden targets")
	mission.player_units[0].ap = 5
	mission.enemy_units.assign([{"name": "Last hostile", "enemy_subtype": "grunt", "hp": 1, "position": hostile_start}])
	mission.player_units[0].aim = 100
	mission.combat_log.clear()
	sink.outcome = ""
	mission._execute_action("Overwatch")
	mission._end_player_turn()
	seed(42)
	mission._resolve_enemy_turn()
	assert(sink.outcome == "victory" and mission.battle_ended, "a fatal reaction resolves the mission immediately")
	assert(sink.result_data.objective_completed and sink.result_data.objective_progress == sink.result_data.objective_total,
		"Elimination victory reports completed objective progress in the mission result")
	assert(mission.enemy_units[0].hp == 0 and mission.turn_side == "ended")
	mission.battle_ended = false
	mission.turn_side = "player"
	mission.selected_action = "Missile Salvo"
	sink.outcome = ""
	mission.objective = {"needs_marker": true, "cell": Vector2i(1, 0), "label": "Hack"}
	mission.objective_completed = false
	mission.player_units[0].ap = 4
	mission._execute_action("RETREAT")
	assert(sink.outcome.is_empty() and mission.pending_retreat_confirmation)
	assert(mission._hud.status_line.begins_with("Confirm retreat") and "Esc: cancel" in mission._hud.status_line)
	mission._confirm_tactical_action("ENTER")
	assert(sink.outcome == "retreat" and mission.battle_ended)
	mission.battle_ended = false
	mission.turn_side = "player"
	mission.selected_action = "Move"
	mission.objective = {}
	mission.player_units.assign([
		{"name": "Rook", "position": Vector2i(2, 2), "hp": 20, "ap": 5},
		{"name": "Vera", "position": Vector2i(3, 2), "hp": 20, "ap": 5},
	])
	mission.enemy_units.clear()
	mission.active_player_index = 0
	board.configure(Vector2(1280, 720), null, no_walls, center)
	mission._sync_display()
	assert(Vector2i(3, 2) not in board.move_range_cells)
	mission._move_active_unit_to(Vector2i(4, 2))
	assert(mission.player_units[0].position == Vector2i(4, 2))
	assert(mission.player_units[0].ap == 1, "the detour around Vera costs four AP")
	mission.player_units[0].position = Vector2i(2, 2)
	mission.player_units[0].ap = 5
	mission.player_units[1].position = Vector2i(8, 8)
	mission.enemy_units.assign([{"position": Vector2i(3, 2), "hp": 20}])
	mission._player_visible_cells.clear()
	assert(Vector2i(3, 2) not in mission._player_known_occupied_cells(), "route planning respects fog")
	board.move_range_cells.assign([Vector2i(4, 2)])
	mission._move_active_unit_to(Vector2i(4, 2))
	assert(mission.player_units[0].position == Vector2i(2, 2) and mission.player_units[0].ap == 5,
		"a blocked route cannot pass through a hidden enemy or charge AP")
	mission.player_units[0].hp = 1
	mission.player_units[0].defense = 0
	mission.enemy_units.assign([
		{"name": "Raider", "position": Vector2i(5, 3), "hp": 20, "enemy_theme": "raider", "raider_overwatch": true},
	])
	board.move_range_cells.assign([Vector2i(5, 2)])
	var hit_seed := 0
	seed(hit_seed)
	while randf() >= 0.6:
		hit_seed += 1
		seed(hit_seed)
	seed(hit_seed)
	mission._move_active_unit_to(Vector2i(5, 2))
	assert(mission.player_units[0].hp == 0)
	assert(mission.player_units[0].position == Vector2i(3, 2), "Lethal reaction stops the route on the first exposed step")
	assert(mission.player_units[0].ap == 4, "Only the traversed step is charged")
	assert(mission.active_player_index == 1, "Control passes to the surviving agent")
	mission.handoff = {"squad": [
		{"name": "Rook", "hp": 20, "max_hp": 20, "initiative": 8},
		{"name": "Vera", "hp": 20, "max_hp": 20, "initiative": 12},
		{"name": "Downed", "hp": 0, "max_hp": 20, "initiative": 99},
	]}
	mission._seed_combat_state()
	assert(mission.active_player_index == 0)
	mission.handoff["combat_ui"] = {"deployment_upgrades": ["vector_engines"]}
	mission._seed_combat_state()
	assert(mission.active_player_index == 1, "Vector Engines opens on the highest-initiative living operative")
	sink.free()
	mission._hud.free()
	mission.free()
	board.free()
	print("GODOT_FOG_OF_WAR_CHECKS_PASSED")
	quit(0)
