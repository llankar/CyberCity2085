extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() not in [4, 5]:
		push_error("Expected map GLB, actor directory, visual key, wheel count and optional shoe count")
		quit(1)
		return
	if FileAccess.file_exists(args[1].path_join("use_individual_models")):
		OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	else:
		OS.set_environment("CYBERCITY_3D_INDIVIDUAL_MODELS", "1")
	var battlefield = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(battlefield)
	if not battlefield.load_environment_model(args[0]):
		quit(1)
		return
	battlefield._actor_root = args[1]
	battlefield._u_axis = Vector2(400, 140)
	battlefield._v_axis = Vector2(-280, 98)
	var token = load("res://scripts/unit_visual.gd").new()
	token.visual_key = args[2]
	root.add_child(token)
	token.model_action = "move"
	var tokens := {"v1": token}
	battlefield.sync_environment_actors(tokens, "v1")
	var actor: Node3D = battlefield._actor_models.v1.model
	var player := actor.get_meta("animation_player") as AnimationPlayer
	var radius := float(actor.get_meta("wheel_radius", 0.0))
	var passed := radius > 0.0 and not player.is_playing()
	var wheels := actor.find_children("*Wheel_*", "MeshInstance3D", true, false)
	passed = passed and wheels.size() == int(args[3])
	var initial_wheels: Array[Transform3D] = []
	for wheel: MeshInstance3D in wheels:
		initial_wheels.append(wheel.transform)
	var tread_rig: Skeleton3D
	var initial_shoes: Array[Vector3] = []
	if args.size() == 5:
		var rigs := actor.find_children("*", "Skeleton3D", true, false)
		assert(rigs.size() == 1)
		tread_rig = rigs[0] as Skeleton3D
		passed = passed and tread_rig.get_bone_count() == int(args[4])
		assert(actor.find_children("TankTrackShoes", "MeshInstance3D", true, false).size() == 1)
		for i in tread_rig.get_bone_count():
			initial_shoes.append(tread_rig.get_bone_pose_position(i))
	var start := actor.position
	token.position += Vector2(1, .35)
	battlefield.sync_environment_actors(tokens, "v1")
	var length := player.get_animation("Wheel_Roll").length
	var expected := fposmod(start.distance_to(actor.position) * length / (TAU * maxf(radius, .001)), length)
	passed = passed and expected > 0.0 and is_equal_approx(player.current_animation_position, expected)
	for i in initial_shoes.size():
		var position := tread_rig.get_bone_pose_position(i)
		passed = passed and not position.is_equal_approx(initial_shoes[i])
		initial_shoes[i] = position
	var forward := actor.basis.z if args[2] == "enemy_raider_05_bike_scout" else actor.basis.x
	var scanned_road_wheels := args[2] in [
		"vehicle_terrestrial_military_01_battle_tank",
		"vehicle_terrestrial_military_05_railgun_destroyer",
	] and actor.find_child("TankTrackShoes", true, false) != null
	for i in range(wheels.size()):
		var wheel := wheels[i] as MeshInstance3D
		passed = passed and wheel.basis.is_equal_approx(initial_wheels[i].basis) == scanned_road_wheels
		passed = passed and wheel.position.is_equal_approx(initial_wheels[i].origin)
	passed = passed and forward.normalized().dot((actor.position - start).normalized()) > .99
	battlefield.sync_environment_actors(tokens, "v1")
	passed = passed and is_equal_approx(player.current_animation_position, expected)
	for i in initial_shoes.size():
		passed = passed and tread_rig.get_bone_pose_position(i).is_equal_approx(initial_shoes[i])
	token.position += Vector2(1, .35)
	token.model_action = "idle"
	token.model_action_sequence += 1
	battlefield.sync_environment_actors(tokens, "v1")
	if player.has_animation("Idle"):
		passed = passed and player.current_animation == "Idle"
		passed = passed and is_equal_approx(float(actor.get_meta("wheel_phase")), fposmod(expected * 2, length))
	else:
		passed = passed and not player.is_playing()
		passed = passed and is_equal_approx(player.current_animation_position, fposmod(expected * 2, length))
	print("Ground vehicle wheel distance: ", "PASS" if passed else "FAIL", " radius=", radius, " phase=", player.current_animation_position)
	quit(0 if passed else 1)
