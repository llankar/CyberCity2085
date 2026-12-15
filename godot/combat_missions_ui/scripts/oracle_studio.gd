extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("oracle_studio.glb", Vector2(.5,.727), .367, Color("#ffb553"))

func pose(t: float) -> void:
	var push := smoothstep(.3,6.8,t)
	var glance := smoothstep(1.09,1.27,t)
	var turn_in := smoothstep(1.26,2.38,t)
	var listen := smoothstep(4.53,5.63,t)
	var breath := sin(t*1.52)
	turn("Chest",Vector3(.013*breath,-.11+.073*turn_in,0))
	turn("ArmL",Vector3(-.12,0,-.44))
	turn("ArmR",Vector3(-.21,0,.4))
	turn("Neck",Vector3(.04*listen,-.038,.017))
	turn("Head",Vector3(.09-.08*turn_in+.02*breath,-.23+.36*turn_in-.12*listen,.056*listen))
	for eye in ["EyeL","EyeR"]:
		turn(eye,Vector3(.066-.063*glance,-.056+.15*glance-.081*turn_in,0))
	expression(t,[1.34,4.89],.21-.11*glance+.06*listen,.23+.61*turn_in-.42*listen)
	articulate(t,[
		Vector3(2.28,.6,.23),Vector3(2.56,.43,.84),Vector3(2.86,.75,.44),
		Vector3(3.43,.59,.78),Vector3(3.67,.82,.16),Vector3(3.94,.37,.11),
		Vector3(4.22,.91,.08),Vector3(4.48,.46,.74)
	])
	caption.text = "Oracle  ·  Attends… J’entends sa voix." if 2.03<t and t<4.96 else ""
	camera.position = Vector3(.22,1.5,1.36).lerp(Vector3(.11,1.53,1.032),push)
	camera.look_at(Vector3(0,lerpf(1.435,1.49,push),.062),Vector3.UP)
