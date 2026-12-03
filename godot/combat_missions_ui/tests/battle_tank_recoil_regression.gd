extends SceneTree


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() not in [1, 2]:
		push_error("Expected a portable actor directory and optional tank visual ID")
		quit(1)
		return
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var field = load("res://scripts/visual_battlefield.gd").new()
	field._actor_root = args[0]
	field._environment_view = SubViewport.new()
	field._environment_view.size = Vector2i(640, 480)
	var camera := Camera3D.new()
	camera.position = Vector3(0, 0, 5)
	field._environment_view.add_child(camera)
	field._environment_uvs = PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN])
	field.add_child(field._environment_view)
	root.add_child(field)
	field._u_axis = Vector2(400, 140)
	field._v_axis = Vector2(-280, 98)
	var token = load("res://scripts/unit_visual.gd").new()
	token.visual_key = args[1] if args.size() == 2 else "vehicle_terrestrial_military_01_battle_tank"
	token.unit_data = {"role": "vehicle", "hp": 30}
	root.add_child(token)
	var tokens := {"e0": token}
	field.sync_environment_actors(tokens, "e0")
	var actor: Node3D = field._actor_models.e0.model
	assert(actor != null and actor.has_meta("animation_player"))
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var hull := actor.find_child("TankHull", true, false) as Node3D
	var turret := actor.find_child("TankTurret", true, false) as Node3D
	assert(hull != null and turret != null)
	var bounds := AABB()
	for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		bounds = bounds.merge(mesh.global_transform * mesh.get_aabb())
	assert(absf(bounds.position.y) < 0.001 and bounds.size.x > 2.0,
		"The tank tracks meet the ground and the model spans about two cells")
	var hull_transform := hull.transform
	token.play_action("fire", token.position + field._v_axis)
	field.sync_environment_actors(tokens, "e0")
	assert(actor.basis.x.normalized().dot(Vector3.BACK) > 0.99, "Tank barrel aims along the target direction")
	assert(player.current_animation == "Shoot")
	player.seek(0.0, true)
	var rest := turret.position
	var socket := turret.find_child("WeaponMuzzle", false, false) as Node3D
	if token.visual_key == "vehicle_terrestrial_military_05_railgun_destroyer":
		assert(socket != null and actor.get_meta("weapon_muzzle_socket") == socket)
		assert((socket.global_position - turret.global_position).dot(Vector3.BACK) > 0.1)
	var muzzle_at_rest := socket.global_position if socket != null else Vector3.ZERO
	player.seek(0.1, true)
	assert(turret.position.distance_to(rest) > 0.02 and hull.transform.is_equal_approx(hull_transform))
	if socket != null:
		assert((socket.global_position - muzzle_at_rest).dot(Vector3.BACK) < -0.02)
	player.advance(1.0)
	assert(turret.position.is_equal_approx(rest) and hull.transform.is_equal_approx(hull_transform))
	field.sync_environment_actors({}, "")
	var legacy_vehicles := {
		"vehicle_enemy_corp_37": "vehicle_terrestrial_military_03_apc",
		"vehicle_enemy_corp_samurai": "vehicle_terrestrial_military_01_battle_tank",
		"vehicle_enemy_raider": "vehicle_terrestrial_civil_07_cargo_hauler",
	}
	for legacy_key: String in legacy_vehicles:
		token.unit_data["vehicle_key"] = legacy_key
		token.visual_key = legacy_key
		token.model_body_visible = true
		field.sync_environment_actors(tokens, "e0")
		var legacy_actor: Node3D = field._actor_models.get("e0", {}).get("model")
		if not is_instance_valid(legacy_actor) or token.model_body_visible \
				or legacy_actor.get_meta("catalogue_model_key") != "individual/" + legacy_vehicles[legacy_key]:
			push_error("Missing native legacy vehicle for " + legacy_key)
			quit(1)
			return
		print("NATIVE_LEGACY_VEHICLE ", legacy_key, " ", legacy_actor.get_meta("catalogue_model_key"))
		field.sync_environment_actors({}, "")
	field.free()
	token.free()
	print("BATTLE_TANK_RECOIL_PASS")
	quit()
