extends SceneTree
## Sample the actual pose timeline, including the silent listening beat.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	var args := OS.get_cmdline_user_args()
	if not args.is_empty():
		root.size = Vector2i(1920,1080)
		var rook = load("res://scenes/rook_studio.tscn").instantiate()
		root.add_child(rook)
		rook.set_process(false)
		for frame in [49,76]:
			rook.pose(frame/24.)
			await RenderingServer.frame_post_draw
			if root.get_texture().get_image().save_png(args[0]+str(frame)+".png") != OK:
				quit(1)
				return
		rook.free()
	for actor in ["null","rook","oracle"]:
		if not check_shot(actor):
			push_error("Unexpected expression for "+actor)
			quit(1)
			return
	print("QUESTION_POSES_OK 168 x 3")
	quit()

func check_shot(actor: String) -> bool:
	var stage = load("res://scenes/"+actor+"_studio.tscn").instantiate()
	root.add_child(stage)
	stage.set_process(false)
	var face: MeshInstance3D = stage.face
	var panels_by_actor := {"null":["Raised collar"], "oracle":["Raised collar","Rain liner"],
			"rook":["Storm padding","Storm collar","Jacket lining"]}
	for label: String in panels_by_actor[actor]:
		var lining: Array = stage.find_children(label+"*", "MeshInstance3D", true, false).filter(
			func(piece): return str(piece.name).rstrip("0123456789._") == label)
		if lining.size() != 2:
			return false
		for panel: MeshInstance3D in lining:
			var material := panel.material_override as ShaderMaterial
			if not material or not material.get_shader_parameter("quilt_lining") or (
					material.get_shader_parameter("surface_data") != preload("res://scripts/studio_materials.gd").texture_for("twill")):
				return false
	var poses := {}
	for frame in range(168):
		stage.pose(frame/24.0)
		var pose := {}
		for control in ["Speak", "Round", "Spread", "Question", "Focus", "Blink"]:
			var index := face.find_blend_shape_by_name(control)
			if index < 0:
				return false
			var weight := face.get_blend_shape_value(index)
			if not is_finite(weight) or weight < 0 or weight > 1:
				return false
			pose[control] = weight
		if stage.enamel.size() != 6:
			return false
		pose.exposure = stage.enamel[0].albedo_color.r
		# A hard switch between neighbouring vowel peaks reversed jaw
		# velocity by up to 0.44 in a single frame at 24 fps.
		if frame >= 2:
			var change: float = pose.Speak - 2.*poses[frame-1].Speak + poses[frame-2].Speak
			if absf(change) > .18:
				push_error("Abrupt jaw motion on %s at frame %d" % [actor, frame-1])
				return false
		var rig: Skeleton3D = stage.skeleton
		pose.eye = rig.get_bone_pose_rotation(rig.find_bone("EyeL"))
		var targets := []
		for label in ["EyeL","EyeR"]:
			var i := rig.find_bone(label)
			var eye := rig.get_bone_global_pose(i)
			var gaze := (eye.basis*rig.get_bone_global_rest(i).basis.inverse()).z.normalized()
			targets.append(eye.origin+gaze*1.48)
		if targets[0].distance_to(targets[1]) > .008:
			return false
		if actor in ["rook","oracle","null"]:
			for side in ["L","R"]:
				if not stage.shoulders.has(side):
					return false
				var panels: Array = stage.shoulders[side]
				if panels.size() != (2 if actor == "rook" else 1):
					return false
				var value := -1.
				for panel: MeshInstance3D in panels:
					if actor == "rook":
						var back := panel.find_blend_shape_by_name("Backswing"+side)
						if back < 0:
							return false
						var load_back := panel.get_blend_shape_value(back)
						if pose.has("back"+side) and not is_equal_approx(pose["back"+side],load_back):
							return false
						if not is_finite(load_back) or load_back < 0 or load_back > 1:
							return false
						if frame > 0 and absf(poses[frame-1]["back"+side]-load_back) > .12:
							return false
						pose["back"+side] = load_back
					var weight := panel.get_blend_shape_value(panel.find_blend_shape_by_name("Reach"+side))
					if value != -1. and not is_equal_approx(value,weight):
						return false
					value = weight
				if not is_finite(value) or value < 0 or value > 1:
					return false
				if frame > 0 and absf(poses[frame-1][side]-value) > .12:
					return false
				pose[side] = value
		poses[frame] = pose
	stage.free()
	if actor == "oracle" and (poses[75].L-poses[0].L < .18 or poses[0].R-poses[107].R < .18):
		return false
	if actor == "null" and (poses[48].L-poses[0].L < .18 or poses[119].R-poses[0].R < .18):
		return false
	if actor == "rook":
		if poses[120].Speak > .005 or poses[123].Speak < .12 or poses[126].Speak > .005:
			return false
		if poses[0].backR-poses[49].backR < .3 or poses[0].backL > .01:
			return false
		# Measure the glance relative to the head, not the camera push.
		var before: Quaternion = poses[123].eye
		if before.angle_to(poses[128].eye) < .06 or before.angle_to(poses[140].eye) > .005:
			return false
		if poses[128].Speak > .01 or poses[128].Blink > .31 or poses[155].Focus < .7:
			return false
		if poses[49].R-poses[0].R < .3 or poses[97].L-poses[0].L < .18:
			return false
		if absf(poses[49].L-poses[0].L) > .01 or absf(poses[97].R-poses[0].R) > .01:
			return false
		return (poses[49].Focus > .8 and poses[76].Spread > .6
				and poses[85].Speak == 0 and poses[85].exposure < .25
				and poses[97].Question > .5 and poses[101].exposure > .8
				and poses[160].Focus > .5)
	if actor == "oracle":
		return (poses[46].Focus > .6 and poses[75].Question > .8 and poses[75].Speak == 0
				and poses[75].exposure < .25 and poses[95].Spread > .5
				and poses[105].Round > .9 and poses[110].exposure > .85
				and poses[150].Focus > .75)
	return (poses[46].Round > .8 and poses[46].Speak < .35
			and poses[52].Speak > .75 and poses[52].Round < .1
			and poses[52].exposure > .9 and poses[46].exposure < .45
			and poses[79].Focus > .5 and poses[79].Speak == 0 and poses[79].exposure < .25
			and poses[81].Blink > .9 and poses[88].Blink < .3
			and poses[111].Spread > .7 and poses[111].Question > .6
			and poses[111].Round == 0 and poses[150].Question == 0)
