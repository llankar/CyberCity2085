extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var board = load("res://scripts/visual_battlefield.gd").new()
	var actor := Node3D.new()
	var player := AnimationPlayer.new()
	var tablet := Node3D.new()
	var medical_case := Node3D.new()
	root.add_child(actor)
	actor.add_child(player)
	actor.add_child(tablet)
	actor.add_child(medical_case)
	var library := AnimationLibrary.new()
	for clip in ["Idle", "Walk", "CoverStudy", "Shoot", "MedicalAid"]:
		library.add_animation(clip, Animation.new())
	player.add_animation_library("", library)
	actor.set_meta("animation_player", player)
	actor.set_meta("carry_equipment", [tablet])
	actor.set_meta("heal_equipment", [medical_case])
	var passed := true
	for step in [
		["idle", true, false], ["move", true, false], ["cover", false, false],
		["fire", false, false], ["heal", false, true], ["idle", true, false],
	]:
		board._update_actor_clip(actor, step[0])
		if tablet.visible != step[1] or medical_case.visible != step[2]:
			push_error("Unexpected Street Medic equipment visibility in " + step[0])
			passed = false
	board.free()
	actor.free()
	print("CARRY_EQUIPMENT_VISIBILITY_PASS" if passed else "CARRY_EQUIPMENT_VISIBILITY_FAIL")
	quit(0 if passed else 1)
