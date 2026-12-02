extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Expected map GLB and actor directory")
		quit(1)
		return
	OS.set_environment("CYBERCITY_3D_INDIVIDUAL_MODELS", "1")
	var battlefield = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(battlefield)
	if not battlefield.load_environment_model(args[0]):
		quit(1)
		return
	battlefield._actor_root = args[1]
	var blocked_cell := Vector2i(3, 3)
	var covers: Array[Dictionary] = [{"cell": blocked_cell, "solid": true, "high": true}]
	battlefield.configure(Vector2(1920, 1080), null, covers, Vector2i(8, 8))
	battlefield._u_axis = Vector2(400, 140)
	battlefield._v_axis = Vector2(-280, 98)
	var token = load("res://scripts/unit_visual.gd").new()
	root.add_child(token)
	token.visual_key = "robot_support"
	token.unit_data = {"hp": 30, "max_hp": 30}
	var tokens := {"p0": token}
	battlefield.sync_environment_actors(tokens, "p0")
	var actor: Node3D = battlefield._actor_models.get("p0", {}).get("model")
	if actor == null or not actor.has_meta("animation_player"):
		quit(1)
		return
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var body := actor.get_child(0) as Node3D
	assert(body.scale.is_equal_approx(Vector3.ONE * 1.35) and is_equal_approx(body.position.y, 0.18))
	var camera: Camera3D = battlefield._environment_view.get_camera_3d()
	var focus := actor.position + Vector3.UP * 0.28
	var origin := camera.project_ray_origin(camera.unproject_position(focus))
	var obstruction := origin.lerp(focus, 0.95) + camera.global_basis.x * 0.38
	var wall := Node3D.new()
	battlefield._environment_view.add_child(wall)
	battlefield._occluders.append({
		"group": wall, "bounds": [AABB(obstruction - Vector3.ONE * 0.05, Vector3.ONE * 0.1)],
	})
	battlefield._update_environment_cutaway(focus)
	assert(wall.visible, "The central sightline misses the edge obstruction")
	var from := blocked_cell + Vector2i.LEFT
	var to := blocked_cell + Vector2i.RIGHT
	var route: Array[Vector2i] = battlefield.find_path(from, to)
	assert(not route.is_empty() and not route.has(blocked_cell))
	battlefield.sync_environment_actors(tokens, "p0")
	assert(not wall.visible, "The selected drone clears its lateral obstruction")
	assert(battlefield.is_wall(blocked_cell) and not battlefield.has_los(from, to))
	assert(battlefield.find_path(from, to) == route, "The hidden wall keeps its tactical route")
	battlefield.sync_environment_actors(tokens, "")
	assert(wall.visible, "Deselecting the drone restores the wall")
	var treatment := actor.find_child("TreatmentFlight", true, false) as Node3D
	var rotors := actor.find_children("TaxiRotor_*", "Node3D", true, false)
	var passed := player.current_animation == "Rotor_Spin" and treatment != null and rotors.size() == 4
	token.play_action("heal")
	battlefield.sync_environment_actors(tokens, "p0")
	passed = passed and player.current_animation == "MedicalAid"
	if passed:
		player.seek(0.0, true)
		var level := treatment.transform
		var initial_rotors: Array[Transform3D] = []
		for rotor: Node3D in rotors:
			initial_rotors.append(rotor.transform)
		player.seek(0.3, true)
		passed = treatment.position.y < level.origin.y and not treatment.basis.is_equal_approx(level.basis)
		for i in rotors.size():
			var rotor := rotors[i] as Node3D
			passed = passed and rotor.position.is_equal_approx(initial_rotors[i].origin)
			passed = passed and not rotor.basis.is_equal_approx(initial_rotors[i].basis)
		player.advance(1.0)
		passed = passed and player.current_animation == "Rotor_Spin" and treatment.transform.is_equal_approx(level)
	if passed:
		token.play_action("fire", token.position + Vector2.RIGHT)
		assert(battlefield.weapon_muzzle_position("p0", {"p0": token, "p1": token}).is_finite())
		assert(player.current_animation == "Shoot")
		assert(actor.has_meta("weapon_muzzle_socket"))
		assert(not battlefield._actor_models.has("p1"), "Muzzle sampling only synchronizes the shooter")
		assert(battlefield.weapon_muzzle_position("p0", {}) == Vector2.INF,
			"A removed token cannot supply a muzzle position from its old actor")
		player.seek(0.0, true)
		var before := treatment.transform
		player.advance(0.18)
		assert(not treatment.transform.is_equal_approx(before))
		player.advance(1.0)
		assert(player.current_animation == "Rotor_Spin")
		token.play_death()
		battlefield.sync_environment_actors(tokens, "p0")
		passed = player.current_animation == "Death"
		if passed:
			player.advance(1.2)
			passed = player.assigned_animation == "Death" and treatment.position.y < -0.15
	print("Support drone treatment and loss of lift: ", "PASS" if passed else "FAIL")
	quit(0 if passed else 1)
