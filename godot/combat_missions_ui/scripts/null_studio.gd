extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("null_studio.glb", Vector2(.514,.78), .385, Color("#38d5ff"))

func pose(t: float) -> void:
	var push := smoothstep(.1,6.6,t)
	var lift := smoothstep(.62,1.88,t)
	var resolve := smoothstep(3.28,4.87,t)
	# Follow the turn with a delayed swing and a smaller settling arc.
	var delay := maxf(0,t-.86)
	var swing := sin(5.1*delay)*exp(-1.64*delay)
	var trail := maxf(0,t-.97)
	var settle := maxf(0,t-3.49)
	var return_arc := sin(4.6*settle)*exp(-1.54*settle)
	var drift := .041*sin(3.4*t)*smoothstep(3.34,4.2,t)
	sway(fringe,.23+.88*swing-.19*return_arc+drift,
			.29+1.04*sin(4.45*trail)*exp(-1.27*trail)-.32*return_arc+drift)
	turn("Chest",Vector3(.01*sin(t*1.82),-.23+.12*lift,0))
	turn("ArmL",Vector3(-.12-.13*lift,0,-.43))
	turn("ArmR",Vector3(.07-.18*resolve,0,.39))
	gather_shoulders(skeleton,shoulders)
	turn("Neck",Vector3(.021,0,.035))
	var listen := accent(t,2.84,3.35,4.2)
	var ask := accent(t,3.88,4.79,5.84)
	# Start on Oracle. The eyes leave him first, then the head and
	# camera follow the switch to Wraith during the listening pause.
	var answer := 1.-smoothstep(2.98,3.93,t)
	turn("Head",Vector3(.19-.22*lift+.046*resolve+.031*listen-.041*ask,
			.29-.34*lift+.09*resolve-.046*listen+.255*answer,-.12+.1*resolve+.039*ask))
	var gaze := smoothstep(.41,.56,t)
	var glance := -.08*gaze+.165*smoothstep(2.88,3.08,t)-.085*smoothstep(3.35,3.72,t)
	var refocus := .048*(smoothstep(4.39,4.49,t)-smoothstep(4.72,5.25,t))
	for eye in ["EyeL","EyeR"]:
		var converge := -.021 if eye=="EyeL" else .021
		turn(eye,Vector3(.071-.087*gaze+.05*lift-.024*listen+.028*ask,
				.051-.15*gaze+.11*lift-glance+refocus+converge,0))
	var focus := .63*listen+.51*smoothstep(5.11,5.97,t)
	var question := .51*accent(t,.63,1.48,2.57)+.73*ask
	expression(t,[.79,3.38,5.72],.065+.17*focus,.64*lift-.52*resolve)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),question)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),focus)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.78*accent(t,4.19,4.63,5.02))
	# Tu l'as entendu ... aussi ? Release the rounded /y/ before the pause.
	articulate(t,[
		Vector3(1.94,.27,.87),Vector3(2.17,.82,.04),Vector3(2.39,.53,.28),
		Vector3(2.62,.65,.25),Vector3(2.87,.26,.89),
		Vector3(4.02,.52,.83),Vector3(4.28,.19,.04),Vector3(4.46,.17,.0),Vector3(4.64,.29,.0)
	])
	caption.text = "Null  ·  Tu l’as entendu aussi ?" if 1.77<t and t<5.13 else ""
	camera.position = Vector3(.35,1.52,1.39).lerp(Vector3(.14,1.494,1.025),push)
	camera.position.x -= .30*(1.-smoothstep(2.69,4.35,t))
	camera.look_at(Vector3(0,lerpf(1.437,1.488,push),.062),Vector3.UP)
