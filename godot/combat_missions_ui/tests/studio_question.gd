extends SceneTree
## Sample the actual pose timeline, including the silent listening beat.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var stage = load("res://scenes/null_studio.tscn").instantiate()
	root.add_child(stage)
	stage.set_process(false)
	var face: MeshInstance3D = stage.face
	var poses := {}
	for frame in range(168):
		stage.pose(frame/24.0)
		var pose := {}
		for control in ["Speak", "Round", "Spread", "Question", "Focus", "Blink"]:
			var index := face.find_blend_shape_by_name(control)
			if index < 0:
				quit(1)
				return
			var weight := face.get_blend_shape_value(index)
			if not is_finite(weight) or weight < 0 or weight > 1:
				quit(1)
				return
			pose[control] = weight
		poses[frame] = pose
	if not (poses[46].Round > .8 and poses[46].Speak < .35
			and poses[52].Speak > .75 and poses[52].Round < .1
			and poses[79].Focus > .5 and poses[79].Speak == 0
			and poses[81].Blink > .9 and poses[88].Blink < .3
			and poses[111].Spread > .7 and poses[111].Question > .6
			and poses[111].Round == 0 and poses[150].Question == 0):
		push_error("Unexpected expression during Null's question")
		quit(1)
		return
	print("QUESTION_POSES_OK ", poses.size())
	quit()
