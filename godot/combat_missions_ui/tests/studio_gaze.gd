extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var shot = load("res://scenes/longshot_studio.tscn").instantiate()
	root.add_child(shot)
	shot.set_process(false)
	var rig: Skeleton3D = shot.skeleton
	var left := rig.find_bone("EyeL")
	var right := rig.find_bone("EyeR")
	var previous := Vector3.ZERO
	var blink: int = shot.face.find_blend_shape_by_name("Blink")
	var closed := 0
	for frame in 168:
		shot.pose(frame/24.0)
		var a := rig.get_bone_global_pose(left)
		var b := rig.get_bone_global_pose(right)
		# Bone axes in the imported rest pose differ from model space.
		var gaze_l := (a.basis * rig.get_bone_global_rest(left).basis.inverse()).z.normalized()
		var gaze_r := (b.basis * rig.get_bone_global_rest(right).basis.inverse()).z.normalized()
		var span := a.origin.distance_to(b.origin)
		var focus := (a.origin+gaze_l*1.48).distance_to(b.origin+gaze_r*1.48)
		if focus > span*.12 or (frame > 0 and previous.angle_to(gaze_l) > .052):
			push_error("Gaze at frame %d, separation %.5f, step %.5f" % [frame,focus,previous.angle_to(gaze_l)])
			quit(1)
			return
		previous = gaze_l
		if shot.face.get_blend_shape_value(blink) > .98:
			closed += 1
	print("GAZE_CHECKED 168 ",closed)
	quit(0 if closed >= 2 else 1)
