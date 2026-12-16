extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("rook_studio.glb", Vector2(.512,.758), .355, Color("#34ff94"))

func pose(t: float) -> void:
	settle_curl(t,.78,3.82)
	var push := smoothstep(.1,6.6,t)
	var look := smoothstep(.78,1.81,t)
	var nod := sin(PI*smoothstep(3.82,4.84,t))
	var command := accent(t,1.31,2.06,3.37)
	var reassure := accent(t,3.38,4.03,5.62)
	var watch := smoothstep(5.58,6.42,t)
	var breath := sin(t*1.93)
	turn("Chest",Vector3(.013*breath,.19-.12*look,0))
	turn("ArmL",Vector3(-.18-.13*reassure,0,-.48))
	turn("ArmR",Vector3(.04-.17*command,0,.42))
	gather_shoulders(skeleton,shoulders)
	turn("Neck",Vector3(.04*nod,.025,-.03))
	turn("Head",Vector3(-.01+.08*nod+.016*breath+.031*command,.26-.46*look+.08*push,
			.056-.075*look-.043*reassure))
	var glance := .08-.19*smoothstep(.57,.74,t)+.07*smoothstep(1.4,1.72,t)
	# Check the other speaker's reaction after the last word. The eyes
	# return before the brow tightens and the head settles.
	var listen := accent(t,5.16,5.31,5.82)
	glance -= .074*listen
	for eye in ["EyeL","EyeR"]:
		var converge := -.021 if eye=="EyeL" else .021
		turn(eye,Vector3(.021-.04*nod-.023*command,glance+converge+.046*accent(t,3.22,3.42,3.78),0))
	var blink := .19+.145*command-.045*reassure+.12*watch+.066*listen
	for beat in [.86,3.54,5.91]:
		blink = maxf(blink,1.0-smoothstep(.022,.095 if t < beat else .151,absf(t-beat)))
	set_blink(blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"),.09+.68*reassure+.17*listen)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),.48*accent(t,.43,1.06,1.76)+.57*reassure)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),.95*command+.77*watch)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.68*accent(t,3.01,3.17,3.38)+.48*accent(t,4.61,4.76,5.12))
	# Let the lips meet on the /b/ of "ensemble", then release the /l/.
	var release := .14*accent(t,5.,5.12,5.24)
	articulate(t,[
		Vector3(2.02,.58,.21),Vector3(2.26,.69,.27),Vector3(2.57,.82,.04),
		Vector3(2.86,.34,.92),Vector3(3.16,.57,.03),Vector3(3.89,.48,.95),
		Vector3(4.21,.88,.12),Vector3(4.50,.49,.80),Vector3(4.75,.61,.09)
	],release)
	caption.text = "Rook  ·  Garde le canal ouvert. On rentre ensemble." if 1.82<t and t<5.24 else ""
	camera.position = Vector3(-.36,1.46,1.57).lerp(Vector3(-.17,1.52,1.04),push)
	camera.look_at(Vector3(0,lerpf(1.378,1.493,push),.062),Vector3.UP)
