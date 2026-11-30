extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2:
		push_error("Expected a portable actor directory and at least one visual key")
		quit(1)
		return
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var field = load("res://scripts/visual_battlefield.gd").new()
	field._actor_root = args[0]
	field._environment_view = SubViewport.new()
	field.add_child(field._environment_view)
	root.add_child(field)
	var passed := true
	for key in args.slice(1):
		var actor: Node3D = field._instantiate_actor_model("vehicle", key)
		if actor == null or not actor.has_meta("animation_player"):
			push_error("Missing native actor animation: " + key)
			passed = false
			continue
		var player := actor.get_meta("animation_player") as AnimationPlayer
		var selected: bool = field._actor_scenes.get("individual/" + key) != null
		if not selected or player.current_animation != "Rotor_Spin":
			push_error("Wrong portable model or idle clip: " + key)
			passed = false
			continue
		var clip := player.get_animation("Rotor_Spin")
		player.advance(clip.length * 1.25)
		if clip.loop_mode != Animation.LOOP_LINEAR or not player.is_playing():
			push_error("Rotor loop stopped: " + key)
			passed = false
		actor.free()
	field.free()
	print("PORTABLE_ROTORCRAFT_PASS" if passed else "PORTABLE_ROTORCRAFT_FAIL")
	quit(0 if passed else 1)
