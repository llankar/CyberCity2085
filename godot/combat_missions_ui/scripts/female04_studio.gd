extends "res://scripts/studio_human.gd"

func _ready() -> void:
	var rim := OmniLight3D.new()
	rim.position = Vector3(-.25,1.78,-.01)
	rim.light_color = Color("#3dfacb")
	rim.light_energy = 2. if "--clay" in OS.get_cmdline_user_args() else 9.
	rim.omni_range = .39
	add_child(rim)
	light(Vector3(.52,1.66,.08),Color("#ccf08c"),2.1)
	setup_human("female04_studio.glb",Vector2(.5,.763),.385,Color("#69ba30"))

func pose(t: float) -> void:
	var lift := smoothstep(.38,1.56,t)
	var delay := maxf(0,t-.65)
	var swing := sin(4.4*delay)*exp(-1.32*delay)
	sway(fringe,.25+.82*swing,.31+.57*swing+.09*sin(t*3.1))
	var listen := accent(t,2.4,3.16,4.03)
	var decision := smoothstep(4.38,5.69,t)
	var breath := sin(t*1.6)
	var nod := accent(t,4.47,4.87,5.41)
	turn("Chest",Vector3(.024*breath,-.18+.12*lift,.061*listen))
	turn("ArmL",Vector3(-.18-.08*listen,0,-.42))
	turn("ArmR",Vector3(-.10-.09*decision,0,.43))
	gather_shoulders(skeleton,shoulders)
	turn("Neck",Vector3(.06*(1.-lift),.036,-.018*decision))
	turn("Head",Vector3(.145-.133*lift+.018*breath+.071*nod,
			.23-.41*lift+.11*listen+.08*decision,-.05+.087*listen))
	var look := smoothstep(.27,.42,t)
	var check := accent(t,2.62,2.78,3.18)
	for eye in ["EyeL","EyeR"]:
		var converge := -.021 if eye=="EyeL" else .021
		turn(eye,Vector3(.068-.12*look+.068*lift-.045*nod,
				.025+.14*look-.20*lift-.12*check+converge,0))
	expression(t,[.46,2.88,5.22],.15+.12*decision,.1+.62*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),.39*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),.66*decision+.45*(1.-lift))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.5*accent(t,3.56,3.81,4.03))
	articulate(t,[
		Vector3(1.63,.32,.55),Vector3(1.89,.52,.2),Vector3(2.13,.77,.11),
		Vector3(3.45,.48,.12),Vector3(3.72,.63,.1),Vector3(4.02,.49,.55),
		Vector3(4.32,.81,.21),Vector3(4.56,.36,.78)
	])
	caption.position.y = get_viewport().get_visible_rect().size.y-caption.size.y-12.
	caption.text = "Je garde le passage." if 1.45<t and t<4.75 else ""
	var push := smoothstep(.2,6.6,t)
	camera.position = Vector3(.45,1.57,1.52).lerp(Vector3(.13,1.59,1.20),push)
	camera.look_at(Vector3(0,1.436+.063*push,.056),Vector3.UP)
