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
	actor.set_meta("animation_player", player)
	var clips := AnimationLibrary.new()
	clips.add_animation("Hard stand", Animation.new())
	clips.add_animation("MedicalAidPrototype", Animation.new())
	player.add_animation_library("", clips)

	token.model_body_visible = false
	token.play_action("heal")
	field._update_actor_clip(actor, token.model_action, true)
	var passed := player.current_animation == "MedicalAidPrototype"
	if not passed:
		push_error("Native heal fell back to idle")
	field.free()
	token.free()
	actor.free()
	quit(0 if passed else 1)
