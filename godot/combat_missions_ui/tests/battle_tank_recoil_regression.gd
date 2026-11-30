extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Expected a portable actor directory")
		quit(1)
		return
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var field = load("res://scripts/visual_battlefield.gd").new()
	field._actor_root = args[0]
	field._environment_view = SubViewport.new()
	field.add_child(field._environment_view)
	root.add_child(field)
	var actor: Node3D = field._instantiate_actor_model("", "vehicle_terrestrial_military_01_battle_tank")
	assert(actor != null and actor.has_meta("animation_player"))
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var hull := actor.find_child("TankHull", true, false) as Node3D
	var turret := actor.find_child("TankTurret", true, false) as Node3D
	assert(hull != null and turret != null)
	var hull_transform := hull.transform
	field._update_actor_clip(actor, "fire", true)
	assert(player.current_animation == "Shoot")
	player.seek(0.0, true)
	var rest := turret.position
	player.seek(0.1, true)
	assert(turret.position.distance_to(rest) > 0.02 and hull.transform.is_equal_approx(hull_transform))
	player.advance(1.0)
	assert(turret.position.is_equal_approx(rest) and hull.transform.is_equal_approx(hull_transform))
	field.free()
	print("BATTLE_TANK_RECOIL_PASS")
	quit()
