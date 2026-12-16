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
	var last := {}
	var peaks := {}
	var spoken := PackedVector2Array()
	if shot.enamel.size() != 6:
		push_error("Missing shaded upper teeth")
		quit(1)
		return
	for frame in 168:
		shot.pose(frame/24.0)
		for label in ["Question","Focus","Press","Spread","Round","Speak","Labial"]:
			var value: float = shot.face.get_blend_shape_value(shot.face.find_blend_shape_by_name(label))
			if value < 0. or value > 1. or absf(value-last.get(label,value)) > .38:
				push_error("Discontinuous %s at frame %d" % [label,frame])
				quit(1)
				return
			last[label] = value
			if value > peaks.get(label,-1.):
				peaks[label] = value
				peaks[label+"Frame"] = frame
		spoken.append(Vector2(last.Speak,last.Round))
		if frame == 105 and (last.Labial < .9 or last.Speak > .27 or last.Round > .1):
			push_error("Lower lip missed V in ouvert")
			quit(1)
			return
		if frame >= 58 and frame <= 109 and last.Speak < .14:
			push_error("Jaw snapped shut between vowels")
			quit(1)
			return
		if last.Press*last.Speak > .01 or last.Spread*last.Round > .08:
			push_error("Conflicting lip shapes at frame %d" % frame)
			quit(1)
			return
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
	# Check the lead into "ouvert" and verify that the temporal blend
	# does not depend on frame order or carry over across a seek.
	if spoken[97].y < .47 or spoken[90].x < .79:
		push_error("Missing lip preparation or stressed vowel")
		quit(1)
		return
	var peak_change := 0.
	for i in range(1,spoken.size()-1):
		peak_change = maxf(peak_change,absf(spoken[i-1].x-2.*spoken[i].x+spoken[i+1].x))
	print("JAW_CHANGE ",peak_change)
	if peak_change > .11:
		push_error("Abrupt change in jaw speed")
		quit(1)
		return
	for i in range(167,-1,-1):
		shot.speak_line(i/24.)
		var speak: float = shot.face.get_blend_shape_value(shot.face.find_blend_shape_by_name("Speak"))
		var rounded: float = shot.face.get_blend_shape_value(shot.face.find_blend_shape_by_name("Round"))
		if not Vector2(speak,rounded).is_equal_approx(spoken[i]):
			quit(1)
			return
	print("SPEECH_REPLAY ",spoken.size())
	print("GAZE_CHECKED 168 ",closed)
	print("EXPRESSION_PEAKS ",peaks)
	var timed: bool = peaks.QuestionFrame < peaks.SpreadFrame and peaks.SpreadFrame < peaks.FocusFrame \
			and peaks.FocusFrame < peaks.RoundFrame and peaks.RoundFrame < peaks.PressFrame
	quit(0 if closed >= 2 and timed and peaks.Press > .75 and peaks.Question > .75 and peaks.Focus > .7 else 1)
