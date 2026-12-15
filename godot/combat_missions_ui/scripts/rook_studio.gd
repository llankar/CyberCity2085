extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("rook_studio.glb", Vector2(.512,.758), .355, Color("#34ff94"))

func pose(t: float) -> void:
	var push := smoothstep(.1,6.6,t)
	var look := smoothstep(.78,1.81,t)
	var nod := sin(PI*smoothstep(3.82,4.84,t))
	var breath := sin(t*1.93)
	turn("Chest",Vector3(.013*breath,.19-.12*look,0))
	turn("ArmL",Vector3(-.18,0,-.48))
	turn("ArmR",Vector3(.04,0,.42))
	turn("Neck",Vector3(.04*nod,.025,-.03))
	turn("Head",Vector3(-.01+.08*nod+.016*breath,.26-.46*look+.08*push,.056-.075*look))
	var glance := .08-.19*smoothstep(.57,.74,t)+.07*smoothstep(1.4,1.72,t)
	for eye in ["EyeL","EyeR"]:
		turn(eye,Vector3(.021-.04*nod,glance,0))
	var blink := .15 + .09*nod
	for beat in [.86,3.54,5.91]:
		blink = maxf(blink,1.0-smoothstep(.016,.095 if t < beat else .151,absf(t-beat)))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"),blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"),.19+.44*look-.25*nod)
	articulate(t,[
		Vector3(2.02,.58,.21),Vector3(2.26,.69,.27),Vector3(2.57,.82,.04),
		Vector3(2.86,.47,.70),Vector3(3.16,.52,.16),Vector3(3.89,.63,.95),
		Vector3(4.21,.88,.12),Vector3(4.50,.49,.80),Vector3(4.75,.71,.24)
	])
	caption.text = "Rook  ·  Garde le canal ouvert. On rentre ensemble." if 1.82<t and t<5.24 else ""
	camera.position = Vector3(-.36,1.49,1.405).lerp(Vector3(-.17,1.52,1.04),push)
	camera.look_at(Vector3(0,lerpf(1.421,1.493,push),.062),Vector3.UP)
