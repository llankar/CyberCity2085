extends "res://scripts/studio_human.gd"

func _ready() -> void:
	var rim := OmniLight3D.new()
	rim.position = Vector3(-.26,1.62,.023)
	rim.light_color = Color("#71eaff")
	rim.light_energy = 2. if "--clay" in OS.get_cmdline_user_args() else 5.1
	rim.omni_range = .39
	add_child(rim)
	light(Vector3(.25,1.55,-.095),Color("#51edff"),2.35)
	light(Vector3(-.4,1.76,.46),Color("#ffc361"),.66)
	setup_human("male44_studio.glb",Vector2(.508,.613),.385,Color("#087662"))

func pose(t: float) -> void:
	var lift := smoothstep(.40,1.60,t)
	settle_curl(t,.4,4.2)
	var listen := accent(t,2.4,3.16,4.03)
	var decision := smoothstep(4.38,5.69,t)
	var breath := sin(t*1.6)
	var nod := accent(t,4.47,4.87,5.41)
	turn("Chest",Vector3(.024*breath,-.24+.08*lift,-.048*listen))
	turn("ArmL",Vector3(-.18-.08*listen,0,-.42))
	turn("ArmR",Vector3(-.10-.09*decision,0,.43))
	gather_shoulders(skeleton,shoulders)
	turn("Neck",Vector3(.06*(1.-lift),.036,-.018*decision))
	turn("Head",Vector3(.145-.133*lift+.018*breath+.071*nod,
			.42-.55*lift+.21*listen+.15*decision,-.053+.063*listen))
	var look := smoothstep(.51,.68,t)
	var check := accent(t,2.62,2.78,3.18)
	for eye in ["EyeL","EyeR"]:
		var converge := -.021 if eye=="EyeL" else .021
		turn(eye,Vector3(.068-.12*look+.068*lift-.045*nod,
				-.084-.08*look+.26*lift-.091*check+converge,0))
	expression(t,[.91,3.23,6.12],.23+.09*decision,.06+.38*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),.59*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),.66*decision+.45*(1.-lift))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.5*accent(t,3.56,3.81,4.03))
	articulate(t,[
		Vector3(1.91,.54,.67),Vector3(2.18,.19,.05),Vector3(2.41,.56,.58),
		Vector3(3.70,.30,.11),Vector3(3.89,.74,.08),Vector3(4.08,.03,.02),
		Vector3(4.32,.84,.05),Vector3(4.52,.40,.04)
	])
	caption.text = "Le passage est libre." if 1.76<t and t<4.96 else ""
	var push := smoothstep(.2,6.6,t)
	camera.position = Vector3(.41,1.53,1.72).lerp(Vector3(.048,1.56,1.34),push)
	camera.position.y += .041*smoothstep(4.7,6.45,t)
	camera.look_at(Vector3(0,1.39+.083*push,.056),Vector3.UP)
