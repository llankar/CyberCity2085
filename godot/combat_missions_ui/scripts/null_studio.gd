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
	turn("ArmL",Vector3(-.12,0,-.43))
	turn("ArmR",Vector3(.07,0,.39))
	turn("Neck",Vector3(.021,0,.035))
	turn("Head",Vector3(.19-.22*lift+.046*resolve,.29-.34*lift+.09*resolve,-.12+.1*resolve))
	var gaze := smoothstep(.41,.6,t)
	for eye in ["EyeL","EyeR"]:
		turn(eye,Vector3(.071-.087*gaze+.05*lift,.051-.15*gaze+.11*lift,0))
	expression(t,[.79,3.38,5.72],.085+.093*resolve,.73*lift-.58*resolve)
	articulate(t,[
		Vector3(1.94,.5,.75),Vector3(2.22,.85,.11),Vector3(2.51,.44,.28),
		Vector3(2.75,.71,.83),Vector3(3.71,.48,.21),Vector3(4.03,.86,.54),
		Vector3(4.28,.61,.09),Vector3(4.61,.72,.84)
	])
	caption.text = "Null  ·  Tu l’as entendu aussi ?" if 1.77<t and t<5.13 else ""
	camera.position = Vector3(.35,1.52,1.39).lerp(Vector3(.14,1.494,1.025),push)
	camera.look_at(Vector3(0,lerpf(1.437,1.488,push),.062),Vector3.UP)
