extends SceneTree

func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var field = load("res://scripts/visual_battlefield.gd").new()
	var token = load("res://scripts/unit_visual.gd").new()
	var actor := Node3D.new()
	var player := AnimationPlayer.new()
	root.add_child(actor)
	actor.add_child(player)
	var medical_case := Node3D.new()
	actor.add_child(medical_case)
	actor.set_meta("heal_equipment", [medical_case])
	actor.set_meta("animation_player", player)
	var clips := AnimationLibrary.new()
	clips.add_animation("Hard stand", Animation.new())
	clips.add_animation("MedicalAidPrototype", Animation.new())
	clips.add_animation("DeathStudy", Animation.new())
	clips.add_animation("CoverStudy", Animation.new())
	clips.add_animation("Hit", Animation.new())
	player.add_animation_library("", clips)
	player.animation_finished.connect(field._on_actor_clip_finished.bind(actor))

	token.model_body_visible = false
	token.play_action("heal")
	field._update_actor_clip(actor, token.model_action, true)
	var passed := player.current_animation == "MedicalAidPrototype" and medical_case.visible
	if not passed:
		push_error("Native heal fell back to idle")
	player.advance(2.0)
	if player.current_animation != "Hard stand" or medical_case.visible:
		push_error("Native actor did not return to idle after healing")
		passed = false
	actor.set_meta("combat_token", token)
	token.unit_data = {"hp": 20}
	token.sync_defend_pose(true)
	field._update_actor_clip(actor, token.model_action, true)
	token.play_action("hit")
	field._update_actor_clip(actor, token.model_action, true)
	player.advance(2.0)
	field._update_actor_clip(actor, token.model_action, true)
	if player.current_animation != "CoverStudy":
		push_error("Native actor did not resume cover after an impact")
		passed = false
	token.sync_defend_pose(false)
	field._update_actor_clip(actor, token.model_action, true)
	if player.current_animation != "Hard stand":
		push_error("Native actor remained in cover after defend ended")
		passed = false
	field._update_actor_clip(actor, "death", true)
	player.advance(2.0)
	if player.assigned_animation != "DeathStudy":
		push_error("Native actor lost its terminal death pose")
		passed = false
	field.free()
	token.free()
	actor.free()
	quit(0 if passed else 1)
