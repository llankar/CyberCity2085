extends "res://scripts/studio_human.gd"

# Time, jaw opening and lip rounding. Connected vowels share a continuous
# transition so the jaw does not snap back to rest between syllables.
const LINE := [
	Vector3(2.22,0,0), Vector3(2.42,.51,0), Vector3(2.59,.32,.06),
	Vector3(2.76,.78,.14), Vector3(2.93,.26,.35), Vector3(3.10,.66,.67),
	Vector3(3.26,.17,.35), Vector3(3.43,.41,.92), Vector3(3.59,.19,.26),
	Vector3(3.76,.88,.05), Vector3(3.96,.68,.12), Vector3(4.10,.33,.52),
	Vector3(4.215,.29,.99), Vector3(4.385,.23,.04), Vector3(4.56,.74,.02),
	Vector3(4.78,0,0)
]

func vowel(t: float) -> Vector2:
	for i in range(1,LINE.size()):
		var a: Vector3 = LINE[i-1]
		var b: Vector3 = LINE[i]
		if t >= a.x and t <= b.x:
			var shape := a.lerp(b,smoothstep(a.x,b.x,t))
			return Vector2(shape.y,shape.z)
	return Vector2.ZERO

func speak_line(t: float) -> void:
	# Spread the jaw load over adjacent frames. Sample the curve in time
	# so seeking, the 24 fps movie and live playback give the same pose.
	var lips := vowel(t)
	var jaw := .56*lips.x+.22*(vowel(t-.055).x+vowel(t+.055).x)
	# Anticipate the rounded vowels in "son" and "ouvert". Release the
	# rounding ahead of the V, leaving the labial contact on its beat.
	var lead := .048*accent(t,2.59,3.24,3.64)+.054*accent(t,3.8,4.075,4.29)
	var rounded := .25*lips.y+.75*vowel(t+lead).y
	# Keep the aperture through the nasal vowel and release it before V.
	var vowel_peak := accent(t,3.25,3.43,3.57)+accent(t,4.05,4.20,4.32)
	jaw += .105*vowel_peak
	rounded = minf(1.,rounded+(.065 if t < 3.8 else .10)*vowel_peak)
	apply_speech(jaw,rounded)
	face.set_blend_shape_value(face.find_blend_shape_by_name("RoundedOpen"),jaw*rounded)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Labial"),accent(t,4.22,4.385,4.55))

func _ready() -> void:
	# Graze the crest from above and let the pink city lights spill
	# across the shoulder without washing out the middle of the face.
	# The neutral clay reflects much more light than the dyed leather.
	var clay := "--clay" in OS.get_cmdline_user_args()
	var crown := OmniLight3D.new()
	crown.position = Vector3(.115,1.92,.068)
	crown.light_color = Color("#ffc295")
	crown.light_energy = .68 if clay else 5.3
	crown.omni_range = .42
	add_child(crown)
	var rim := SpotLight3D.new()
	rim.position = Vector3(-.34,1.52,-.26)
	rim.light_color = Color("#fb83f6")
	rim.light_energy = .18 if clay else .51
	rim.spot_range = 1.15
	rim.spot_angle = 31.
	rim.spot_angle_attenuation = 1.15
	add_child(rim)
	rim.look_at(Vector3(-.19,1.49,.045),Vector3.UP)
	light(Vector3(.47,1.71,.41),Color("#d3e6ff"),.32 if clay else 1.12)
	setup_human("longshot_studio.glb")
	if not clay:
		# Two small reflections on the swept locks only. Wider lights also
		# colour the ears and flatten the dark band at the temples.
		for lock in find_children("Lock*","MeshInstance3D",true,false):
			lock.layers |= 128
		hair_light(Vector3(-.174,1.687,-.023), Color("#ff668a"), 2.8, .37)
		hair_light(Vector3(.138,1.775,.24), Color("#ffbb79"), 2.55, .34)

func hair_light(at: Vector3, tint: Color, energy: float, reach: float) -> void:
	var reflection := OmniLight3D.new()
	reflection.position = at
	reflection.light_color = tint
	reflection.light_energy = energy
	reflection.omni_range = reach
	reflection.light_cull_mask = 128
	add_child(reflection)

func pose(t: float) -> void:
	settle_curl(t,.8,3.3)
	var push := smoothstep(0.0, 7.0, t)
	var lift := smoothstep(0.8, 2.6, t)
	var breath := sin(t * 1.68)
	var listen := accent(t,.56,1.58,2.95)
	var resolve := smoothstep(4.79,5.57,t)
	# The tattooed shoulder leads. The eyes pick up the caller first,
	# then the harness settles towards them as the line ends.
	var lead := .265*(1.-smoothstep(1.81,5.55,t))+.044*listen
	var slope := -.067*(1.-smoothstep(1.1,4.87,t))-.024*accent(t,3.54,4.23,5.55)
	turn("Chest", Vector3(.009*breath+.021*listen,-.07+lead,slope))
	# Relax the elbows toward the vest, then open slightly on the reply.
	var release := .023*accent(t,1.9,3.54,5.73)
	turn("ArmL", Vector3(-.08+.014*listen,0,-.42+release))
	turn("ArmR", Vector3(-.10-.012*resolve,0,.45-.8*release))
	turn("Neck", Vector3(.05*(1.-lift),.035-.38*lead,.012+.9*slope))
	var nod := .038*sin(PI*smoothstep(3.3,4.7,t))
	turn("Head", Vector3(.075+.078*(1-lift)+.008*breath+nod-.035*listen+.021*resolve,
			lerpf(-.04,.22,lift)-.47*lead,-.035+.054*listen-.016*resolve-.28*slope))
	var glance := lerpf(-0.05, 0.08, smoothstep(0.6,0.8,t)) - .18*lift
	glance += 0.052 * (smoothstep(3.21,3.32,t) - smoothstep(4.91,5.08,t))
	# Find Oracle during the blink and hold past the cut.
	glance += .16*smoothstep(4.84,5.07,t)
	for eye in ["EyeL", "EyeR"]:
		var convergence := -.021 if eye == "EyeL" else .021
		turn(eye, Vector3(-.041-.018*lift+.022*listen-.019*resolve, glance+convergence, 0))
	var focus := .42*(1.-smoothstep(.42,1.15,t))+.76*accent(t,2.85,3.54,4.38)+.58*resolve
	var blink := .185+.127*focus-.092*listen
	for beat in [1.32, 4.93]:
		blink = maxf(blink, 1.0-smoothstep(0.022,0.085 if t < beat else 0.155,absf(t-beat)))
	set_blink(blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"),.97*listen+.34*accent(t,3.84,4.56,5.43))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Question"),.96*listen+.42*accent(t,3.75,4.37,5.1))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Focus"),focus)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Press"),.51*(1.-smoothstep(.72,2.18,t))+.83*accent(t,4.78,5.45,6.94))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Spread"),.72*accent(t,2.26,2.43,2.68)+.66*accent(t,4.36,4.56,4.82))
	speak_line(t)
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	# Establish the clasp and jersey before tightening on the reply.
	camera.position = Vector3(-0.115,1.515,1.49).lerp(Vector3(0.165,1.51,1.07),push)
	camera.look_at(Vector3(0,lerpf(1.404,1.482,push),0.065),Vector3.UP)
