extends SceneTree

class TestToken extends Node2D:
	var animation := ""
	var aim := Vector2.ZERO

	func play_action(kind: String, toward := Vector2.ZERO) -> void:
		animation = kind
		aim = toward

class TestEffects extends RefCounted:
	var bursts: Array = []

	func burst(kind: String, origin: Vector2, destination: Vector2) -> void:
		bursts.append([kind, origin, destination])

func _initialize() -> void:
	var mission = load("res://scripts/combat_mission_ui.gd").new()
	var medic := TestToken.new()
	var patient := TestToken.new()
	medic.position = Vector2(90, 110)
	patient.position = Vector2(130, 150)
	var effects := TestEffects.new()
	mission.active_player_index = 0
	mission._unit_tokens = {"p0": medic, "p1": patient}
	mission._visual_fx = effects
	mission._visual_player_effect("heal", 1)
	var passed := medic.animation == "heal" and medic.aim == patient.position
	passed = passed and patient.animation.is_empty()
	passed = passed and effects.bursts == [["heal", patient.position, patient.position]]
	mission._visual_self_effect("heal")
	passed = passed and medic.aim == Vector2.ZERO
	passed = passed and effects.bursts.back() == ["heal", medic.position, medic.position]
	mission._visual_self_effect("cover")
	passed = passed and medic.animation == "cover" and effects.bursts.size() == 2
	mission.free()
	medic.free()
	patient.free()
	print("First Aid recipient effect: ", "PASS" if passed else "FAIL")
	quit(0 if passed else 1)
