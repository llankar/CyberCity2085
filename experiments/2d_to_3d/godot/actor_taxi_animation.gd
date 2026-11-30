extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var importer := GLTFDocument.new()
	var state := GLTFState.new()
	if importer.append_from_file(OS.get_cmdline_user_args()[0], state) != OK:
		quit(1)
		return
	var actor := importer.generate_scene(state)
	root.add_child(actor)
	var rotors := actor.find_children("TaxiRotor_*", "MeshInstance3D", true, false)
	var hull := actor.find_child("TaxiHull", true, false) as Node3D
	var player := actor.find_children("*", "AnimationPlayer", true, false)[0] as AnimationPlayer
	var clip := player.get_animation_list()[0]
	player.play(clip)
	player.seek(0.0, true)
	var bases: Array[Basis] = []
	var centers: Array[Vector3] = []
	for rotor: Node3D in rotors:
		bases.append(rotor.basis)
		centers.append(rotor.position)
	var original_hull := hull.transform
	player.seek(player.get_animation(clip).length / 4.0, true)
	var passed := rotors.size() == 4 and hull.transform.is_equal_approx(original_hull)
	for i in rotors.size():
		passed = passed and not bases[i].is_equal_approx(rotors[i].basis)
		passed = passed and centers[i].is_equal_approx(rotors[i].position)
	print("Taxi ", clip, ": ", rotors.size(), " rotors, fixed centers and hull: ", passed)
	quit(0 if passed else 1)
