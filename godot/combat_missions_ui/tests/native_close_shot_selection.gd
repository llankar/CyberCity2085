extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var field = load("res://scripts/visual_battlefield.gd").new()
	var actor := Node3D.new()
	root.add_child(actor)
	var player := AnimationPlayer.new()
	actor.add_child(player)
	var library := AnimationLibrary.new()
	library.add_animation(&"Shoot", Animation.new())
	library.add_animation(&"Idle", Animation.new())
	player.add_animation_library(&"", library)
	actor.set_meta("animation_player", player)
	field._actor_models["e0"] = {"model": actor}

	var passed: bool = field.weapon_animation_action("e0", "", "fire", true) == "fire"
	library.add_animation(&"ShootClose", Animation.new())
	passed = passed and field.weapon_animation_action("e0", "", "fire", false) == "fire"
	passed = passed and field.weapon_animation_action("e0", "", "melee", true) == "melee"
	var close_action: String = field.weapon_animation_action("e0", "", "fire", true)
	passed = passed and close_action == "close_fire"
	field._update_actor_clip(actor, close_action, true)
	passed = passed and player.assigned_animation == &"ShootClose"
	field._update_actor_clip(actor, "fire", true)
	passed = passed and player.assigned_animation == &"Shoot"
	field.free()
	actor.free()
	print("NATIVE_CLOSE_SHOT_SELECTION ", "PASS" if passed else "FAIL")
	quit(0 if passed else 1)
