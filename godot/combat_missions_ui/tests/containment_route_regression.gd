extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var mission = load("res://scripts/combat_mission_ui.gd").new()
	var shots: Array[String] = []
	root.get_node("CombatSignals").audio_event.connect(func(event: String):
		if event == "fire_pistol":
			shots.append(event))
	var battlefield = load("res://scripts/battlefield.gd").new()
	mission._battlefield = battlefield
	mission.objective = {
		"type": "containment", "cell": Vector2i(12, 10),
		"breach_half_width_cells": 3, "breach_steps_per_phase": 1,
	}
	for row in range(8, 14):
		battlefield._blocked.append(Vector2i(13, row))
		battlefield._opaque_cells[Vector2i(13, row)] = true
	battlefield._rebuild_astar()
	mission.enemy_units.append({"hp": 10, "ap": 1, "position": Vector2i(15, 10)})
	for step in range(6):
		mission.enemy_units[0]["ap"] = 1
		mission._enemy_containment_act(0)
	var passed: bool = mission._containment_breached()
	var reserve := {"hp": 10, "ap": 2, "position": Vector2i(15, 10)}
	mission.enemy_units.append(reserve)
	mission.player_units.append({"hp": 10, "position": Vector2i(12, 10)})
	mission._enemy_containment_support(1)
	passed = passed and shots.is_empty() and reserve["ap"] == 0
	reserve["ap"] = 2
	mission.player_units[0]["position"] = Vector2i(26, 10)
	mission._enemy_containment_support(1)
	passed = passed and shots.is_empty()
	reserve["ap"] = 2
	mission.player_units[0]["position"] = Vector2i(17, 10)
	mission._enemy_containment_support(1)
	passed = passed and shots.size() == 1 and reserve["ap"] == 0
	passed = passed and reserve["position"] == Vector2i(15, 10)
	mission.objective = {"type": "defend", "cell": Vector2i(16, 10)}
	mission.enemy_units.clear()
	mission.player_units.clear()
	reserve["position"] = Vector2i(20, 10)
	reserve["ap"] = 2
	mission.enemy_units.append(reserve)
	var advanced: bool = mission._advance_defense_breacher(0)
	passed = passed and advanced and reserve["position"] == Vector2i(18, 10)
	passed = passed and reserve["ap"] == 0 and not mission._defense_zone_breached()
	reserve["ap"] = 2
	advanced = mission._advance_defense_breacher(0)
	passed = passed and advanced and reserve["position"] == Vector2i(17, 10)
	passed = passed and mission._defense_zone_breached()
	print("CONTAINMENT_ROUTE_PASS" if passed else "CONTAINMENT_ROUTE_FAIL")
	mission.free()
	battlefield.free()
	quit(0 if passed else 1)


