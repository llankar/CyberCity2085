extends SceneTree

func _initialize() -> void:
	call_deferred("run")

func run() -> void:
	var mission = load("res://scripts/combat_mission_ui.gd").new()
	var battlefield = load("res://scripts/battlefield.gd").new()
	mission._battlefield = battlefield
	mission.objective = {
		"type": "containment", "cell": Vector2i(12, 10),
		"breach_half_width_cells": 3, "breach_steps_per_phase": 1,
	}
	for row in range(8, 14):
		battlefield._blocked.append(Vector2i(13, row))
	battlefield._rebuild_astar()
	mission.enemy_units.append({"hp": 10, "ap": 1, "position": Vector2i(15, 10)})
	for step in range(6):
		mission.enemy_units[0]["ap"] = 1
		mission._enemy_containment_act(0)
	var passed: bool = mission._containment_breached()
	print("CONTAINMENT_ROUTE_PASS" if passed else "CONTAINMENT_ROUTE_FAIL")
	mission.free()
	battlefield.free()
	quit(0 if passed else 1)

