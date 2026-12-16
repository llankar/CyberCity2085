extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("longshot_studio.glb")

func accent(t: float, start: float, peak: float, end: float) -> float:
	return smoothstep(start,peak,t)*(1.-smoothstep(peak,end,t))

func pose(t: float) -> void:
	var push := smoothstep(0.0, 7.0, t)
	var lift := smoothstep(0.8, 2.6, t)
	var breath := sin(t * 1.68)
	var listen := accent(t,.56,1.58,2.95)
	var resolve := smoothstep(4.79,5.57,t)
	turn("Chest", Vector3(0.009 * breath, -0.07, 0))
	turn("ArmL", Vector3(-.08,0,-.36))
	turn("ArmR", Vector3(-.10,0,.39))
	turn("Neck", Vector3(0.05 * (1-lift), 0.035, 0.012))
	var nod := .038*sin(PI*smoothstep(3.3,4.7,t))
	turn("Head", Vector3(.075+.078*(1-lift)+.008*breath+nod-.035*listen+.021*resolve,
			lerpf(-.04,.22,lift),-.035+.054*listen-.016*resolve))
	var glance := lerpf(-0.05, 0.08, smoothstep(0.6,0.8,t)) - .18*lift
	glance += 0.052 * (smoothstep(3.21,3.32,t) - smoothstep(4.91,5.08,t))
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
	# Keep the jaw moving through connected vowels. Narrow for "son" and
	# "ou", close briefly for the V before releasing the final syllable.
	articulate(t, [
		Vector3(2.42,.51,0), Vector3(2.6,.31,.06), Vector3(2.76,.83,.14),
		Vector3(2.96,.21,.35), Vector3(3.08,.67,.67), Vector3(3.26,.16,.29),
		Vector3(3.43,.41,.92), Vector3(3.6,.23,.26), Vector3(3.74,.94,.05),
		Vector3(3.96,.72,.12), Vector3(4.12,.31,.48), Vector3(4.23,.29,.99),
		Vector3(4.56,.81,.02)
	])
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	camera.position = Vector3(-0.115,1.515,1.32).lerp(Vector3(0.165,1.51,1.025),push)
	camera.look_at(Vector3(0,lerpf(1.449,1.494,push),0.065),Vector3.UP)
