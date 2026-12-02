extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 1, "Expected a portable actor directory")
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var field = load("res://scripts/visual_battlefield.gd").new()
	field._actor_root = args[0]
	field._environment_view = SubViewport.new()
	field.add_child(field._environment_view)
	root.add_child(field)
	var count := 0
	var intact_count := 0
	for file in DirAccess.get_files_at(args[0].path_join("individual")):
		if not file.begins_with("vehicle_aerial_") or not file.ends_with(".glb"):
			continue
		var key := file.get_basename()
		var wreck := key.ends_with("_crashed")
		var actor: Node3D = field._instantiate_actor_model("vehicle", key)
		assert(actor != null and field._actor_scenes.has("individual/" + key), key)
		assert(actor.has_meta("animation_player") == not wreck, key)
		var body := actor.get_child(0) as Node3D
		assert(body.scale.is_equal_approx(Vector3.ONE * 2.2), key)
		if not wreck:
			var animation := actor.get_meta("animation_player") as AnimationPlayer
			assert(animation.current_animation in ["Idle", "Rotor_Spin"], key)
			actor.free()
			intact_count += 1
			continue
		var meshes := actor.find_children("*", "MeshInstance3D", true, false)
		assert(not meshes.is_empty(), key)
		var bounds := AABB()
		for mesh: MeshInstance3D in meshes:
			bounds = bounds.merge(mesh.global_transform * mesh.get_aabb())
		assert(absf(bounds.position.y) < 0.001 and bounds.size.y > 0.0, key)
		actor.free()
		count += 1
	assert(count == 20, str(count))
	assert(intact_count == 20, str(intact_count))
	assert(field._instantiate_actor_model("vehicle", "vehicle_aerial_missing_crashed") == null)
	field.free()
	print("PORTABLE_WRECKS_PASS ", count, " intact=", intact_count)
	quit()
