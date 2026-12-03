extends SceneTree

class TestToken extends Node2D:
	var animation := ""
	var aim := Vector2.ZERO
	var feedback: Array[String] = []

	func play_action(kind: String, toward := Vector2.ZERO) -> void:
		animation = kind
		aim = toward

	func _spawn_float_text(message: String, _color: Color) -> void:
		feedback.append(message)

	func update_data(_data: Dictionary) -> void:
		pass

class TestEffects extends RefCounted:
	var bursts: Array = []

	func burst(kind: String, origin: Vector2, destination: Vector2) -> void:
		bursts.append([kind, origin, destination])

class TestBanner extends RefCounted:
	var phase := ""

	func show_banner(side: String, _turn: int) -> void:
		phase = side

class TestBattlefield extends RefCounted:
	var centers := {"p0": Vector2(90, 92), "p1": Vector2(130, 132)}

	func actor_body_center(key: String) -> Vector2:
		return centers.get(key, Vector2.INF)

func _initialize() -> void:
	var mission = load("res://scripts/combat_mission_ui.gd").new()
	var medic := TestToken.new()
	var patient := TestToken.new()
	var calm := TestToken.new()
	var downed := TestToken.new()
	medic.position = Vector2(90, 110)
	patient.position = Vector2(130, 150)
	var effects := TestEffects.new()
	mission.active_player_index = 0
	mission._unit_tokens = {"p0": medic, "p1": patient, "p2": calm, "p3": downed}
	mission._visual_fx = effects
	mission._visual_player_effect("heal", 1)
	var passed := medic.animation == "heal" and medic.aim == patient.position
	passed = passed and patient.animation.is_empty()
	passed = passed and effects.bursts == [["heal", medic.position, patient.position]]
	effects.bursts.clear()
	mission.handoff = {"accessibility": {"reduced_motion": true}}
	mission._visual_player_effect("heal", 1)
	passed = passed and effects.bursts == [["heal", patient.position, patient.position]]
	mission.handoff.clear()
	mission._visual_self_effect("heal")
	passed = passed and medic.aim == Vector2.ZERO
	passed = passed and effects.bursts.back() == ["heal", medic.position, medic.position]
	mission._visual_self_effect("cover")
	passed = passed and medic.animation == "cover" and effects.bursts.size() == 2
	var battlefield := TestBattlefield.new()
	mission._battlefield = battlefield
	mission._visual_player_effect("heal", 1)
	passed = passed and effects.bursts.back() == ["heal", battlefield.centers.p0, battlefield.centers.p1]
	battlefield.centers.erase("p0")
	mission._visual_player_effect("heal", 1)
	passed = passed and effects.bursts.back() == ["heal", medic.position, battlefield.centers.p1]
	mission.handoff = {"accessibility": {"reduced_motion": true}}
	mission._visual_player_effect("heal", 1)
	passed = passed and effects.bursts.back() == ["heal", battlefield.centers.p1, battlefield.centers.p1]
	mission.active_player_index = 1
	mission._visual_self_effect("heal")
	passed = passed and effects.bursts.back() == ["heal", battlefield.centers.p1, battlefield.centers.p1]
	patient.animation = ""
	mission.active_player_index = 0
	mission.handoff.clear()
	mission._battlefield = null
	effects.bursts.clear()
	mission.battle_ended = true # Skip HUD refresh in this isolated effect check.
	mission.player_units.assign([
		{"name": "Medic", "hp": 10, "ap": 2, "position": Vector2i.ZERO, "available_actions": ["First Aid"]},
		{"name": "Patient", "hp": 8, "max_hp": 10, "position": Vector2i.RIGHT, "status_effects": ["bleeding"]},
	])
	mission._apply_first_aid(1)
	passed = passed and patient.feedback == ["+2 HP", "BLEEDING STOPPED"]
	passed = passed and mission.player_units[1].hp == 10 and mission.player_units[1].status_effects.is_empty()
	passed = passed and mission.player_units[0].ap == 1
	patient.feedback.clear()
	effects.bursts.clear()
	mission.player_units.assign([
		{"name": "Oracle", "hp": 10, "ap": 3, "stress": 12, "available_actions": ["Psi Focus"]},
		{"name": "Patient", "hp": 7, "stress": 33},
		{"name": "Calm", "hp": 10, "stress": 0},
		{"name": "Down", "hp": 0, "stress": 9},
	])
	mission._apply_psi_focus()
	passed = passed and medic.animation == "psi" and patient.animation.is_empty()
	passed = passed and effects.bursts == [
		["psi", medic.position, medic.position],
		["psi", patient.position, patient.position],
	]
	passed = passed and mission.player_units[0].ap == 2
	passed = passed and mission.player_units[0].stress == 0 and mission.player_units[1].stress == 8
	passed = passed and mission.player_units[3].stress == 9
	passed = passed and medic.feedback.size() == 1 and patient.feedback.size() == 1
	passed = passed and calm.feedback.is_empty() and downed.feedback.is_empty()
	effects.bursts.clear()
	mission._apply_psi_focus()
	passed = passed and mission.player_units[1].stress == 0 and mission.player_units[0].ap == 1
	passed = passed and effects.bursts == [
		["psi", medic.position, medic.position],
		["psi", patient.position, patient.position],
	]
	mission._apply_psi_focus()
	passed = passed and effects.bursts.size() == 2 and mission.player_units[0].ap == 1
	mission.player_units[1].position = Vector2i(25, 20)
	mission.player_units[1].stress = 18
	mission.player_units[1].ap = 2
	mission._apply_psi_focus()
	passed = passed and mission.active_player_index == 1 and mission.player_units[0].ap == 0
	passed = passed and mission.player_units[1].stress == 0
	passed = passed and mission.status_line == "Oracle: Psi Focus relieved 18 stress from 1 squad member."
	var banner := TestBanner.new()
	mission._banner = banner
	mission.active_player_index = 0
	mission.player_units[0].ap = 1
	mission.player_units[1].ap = 0
	mission.player_units[1].stress = 18
	mission._apply_psi_focus()
	passed = passed and mission.turn_side == "enemy" and banner.phase == "enemy"
	passed = passed and mission.player_units[0].ap == 0 and mission.player_units[1].stress == 0
	passed = passed and mission.status_line == "Oracle: Psi Focus relieved 18 stress from 1 squad member."
	mission.player_units.assign([
		{"name": "Medic", "hp": 8, "max_hp": 10, "ap": 1, "position": Vector2i.ZERO,
			"available_actions": ["First Aid", "Trauma Patch"]},
		{"name": "Patient", "hp": 8, "max_hp": 10, "ap": 0, "position": Vector2i.RIGHT,
			"status_effects": ["bleeding"]},
	])
	mission.turn_side = "player"
	mission._apply_first_aid(1)
	passed = passed and mission.turn_side == "enemy" and mission.enemy_turn_timer == mission.enemy_turn_duration
	passed = passed and mission.status_line == "Medic restores 2 HP to Patient and stops bleeding."
	mission.turn_side = "player"
	mission.player_units[0].ap = 1
	mission._apply_medical_utility("Trauma Patch")
	passed = passed and mission.turn_side == "enemy"
	passed = passed and mission.status_line == "Medic: Trauma Patch +2 HP."
	var defender = load("res://scripts/unit_visual.gd").new()
	defender.model_body_visible = false
	defender.unit_data = {"hp": 10}
	defender.sync_defend_pose(true)
	passed = passed and defender.model_action == "cover"
	var sequence: int = defender.model_action_sequence
	defender.sync_defend_pose(true)
	passed = passed and defender.model_action_sequence == sequence
	defender.sync_defend_pose(false)
	passed = passed and defender.model_action == "idle"
	defender.sync_defend_pose(true)
	defender.play_action("hit")
	defender.sync_defend_pose(false)
	passed = passed and defender.model_action == "hit"
	defender.free()
	mission.free()
	medic.free()
	patient.free()
	calm.free()
	downed.free()
	print("First Aid, Psi Focus and Defend visual feedback: ", "PASS" if passed else "FAIL")
	quit(0 if passed else 1)
