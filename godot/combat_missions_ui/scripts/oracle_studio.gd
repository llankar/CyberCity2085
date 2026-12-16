extends "res://scripts/studio_human.gd"

func _ready() -> void:
	# Cool overhead spill on the raised tips. Keep the amber key on
	# the cheek and the jacket below the light's falloff.
	var rim := OmniLight3D.new()
	rim.position = Vector3(.12,1.907,.048)
	rim.light_color = Color("#98dafa")
	rim.light_energy = 2.4 if "--clay" in OS.get_cmdline_user_args() else 9.4
	rim.omni_range = .37
	add_child(rim)
	var edge := SpotLight3D.new()
	edge.position = Vector3(-.34,1.754,-.134)
	edge.light_color = Color("#98e6ff")
	edge.light_energy = .41 if "--clay" in OS.get_cmdline_user_args() else 5.4
	edge.spot_range = .84
	edge.spot_angle = 25.
	edge.spot_angle_attenuation = .9
	add_child(edge)
	edge.look_at(Vector3(-.092,1.65,.116),Vector3.UP)
	# A narrow reflection along the waxed collar, below the cheek.
	if "--clay" not in OS.get_cmdline_user_args():
		var bounce := SpotLight3D.new()
		bounce.position = Vector3(.35,1.52,.29)
		bounce.light_color = Color("#9adbeb")
		bounce.light_energy = 1.26
		bounce.spot_range = .48
		bounce.spot_angle = 20.
		bounce.spot_angle_attenuation = .86
		add_child(bounce)
		bounce.look_at(Vector3(.117,1.394,.129),Vector3.UP)
	setup_human("oracle_studio.glb", Vector2(.5,.727), .367, Color("#ffb553"))
	skin.set_shader_parameter("socket_shade",1.)
	# The wider portrait UVs put the lip corners beyond the default shadow.
	skin.set_shader_parameter("lip_shadow_span",Vector2(.14,.014))

func pose(t: float) -> void:
	settle_curl(t,1.26,4.53)
	var push := smoothstep(.3,6.8,t)
	var glance := smoothstep(1.09,1.27,t)
	var turn_in := smoothstep(1.26,2.38,t)
	var listen := smoothstep(4.53,5.63,t)
	var hearing := accent(t,2.57,3.14,3.76)
	var recognise := accent(t,3.6,4.45,5.35)
	var breath := sin(t*1.52)
	# The raised collar follows the listening shoulder a beat after the gaze.
	var recoil := accent(t,1.58,2.95,4.98)
	var lead := -.112*recoil+.012*recognise
	turn("Chest",Vector3(.013*breath-.024*recoil,-.11+.073*turn_in-lead,-.051*recoil))
	turn("ArmL",Vector3(-.12-.14*hearing,0,-.44))
	turn("ArmR",Vector3(-.21+.15*recognise,0,.4))
	gather_shoulders(skeleton,shoulders)
	turn("Neck",Vector3(.04*listen,-.038+.48*lead,.017+.024*recoil))
	turn("Head",Vector3(.09-.08*turn_in+.02*breath-.044*hearing,
			-.23+.36*turn_in-.12*listen-.04*hearing+.4*lead,.056*listen+.07*hearing+.018*recoil))
	var dart := accent(t,2.73,2.89,3.54)
	for eye in ["EyeL","EyeR"]:
		var converge := -.021 if eye=="EyeL" else .021
		turn(eye,Vector3(.066-.063*glance+.025*hearing,-.056+.15*glance-.081*turn_in-.095*dart+converge,0))
	expression(t,[1.34,4.89],.19-.11*glance+.12*listen+.07*hearing,.18+.66*recognise)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),.86*hearing+.31*recognise)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),.65*accent(t,.91,1.92,2.9)+.79*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.58*accent(t,3.69,3.96,4.19))
	articulate(t,[
		Vector3(2.28,.6,.23),Vector3(2.56,.43,.84),Vector3(2.86,.75,.44),
		Vector3(3.43,.59,.78),Vector3(3.67,.82,.16),Vector3(3.94,.37,.11),
		Vector3(4.18,.88,.06),Vector3(4.39,.26,.95),Vector3(4.59,.78,.09)
	])
	caption.text = "Oracle  ·  Attends… J’entends sa voix." if 2.03<t and t<4.96 else ""
	# Approach from the scar side, keeping the far eye visible as he turns.
	camera.position = Vector3(.365,1.625,1.319).lerp(Vector3(.326,1.636,.982),push)
	camera.look_at(Vector3(0,lerpf(1.435,1.49,push),.062),Vector3.UP)
