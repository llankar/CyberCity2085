extends "res://scripts/studio_human.gd"

func _ready() -> void:
	setup_human("longshot_studio.glb")

func pose(t: float) -> void:
	var push := smoothstep(0.0, 7.0, t)
	var lift := smoothstep(0.8, 2.6, t)
	var breath := sin(t * 1.68)
	turn("Chest", Vector3(0.009 * breath, -0.07, 0))
	turn("ArmL", Vector3(-.08,0,-.36))
	turn("ArmR", Vector3(-.10,0,.39))
	turn("Neck", Vector3(0.05 * (1-lift), 0.035, 0.012))
	turn("Head", Vector3(0.075 + 0.078 * (1-lift) + 0.008 * breath + 0.038 * sin(PI*smoothstep(3.3,4.7,t)), lerpf(-0.04, 0.22, lift), -0.035))
	var glance := lerpf(-0.05, 0.08, smoothstep(0.6,0.8,t)) - .18*lift
	glance += 0.052 * (smoothstep(3.21,3.32,t) - smoothstep(4.91,5.08,t))
	for eye in ["EyeL", "EyeR"]:
		var convergence := -.021 if eye == "EyeL" else .021
		turn(eye, Vector3(-.041 - .018*lift, glance + convergence, 0))
	var blink := 0.225 + 0.033 * smoothstep(3.9,5.3,t) - .064 * sin(PI*lift)
	for beat in [1.32, 4.93]:
		blink = maxf(blink, 1.0-smoothstep(0.022,0.085 if t < beat else 0.155,absf(t-beat)))
	set_blink(blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"), lift * (0.14 + 0.32 * smoothstep(3.8, 5.2, t)))
	articulate(t, [
		Vector3(2.42, .62, .08), Vector3(2.76, .86, .14), Vector3(3.08, .68, .68),
		Vector3(3.43, .56, .94), Vector3(3.74, .94, .05), Vector3(3.96, .72, .12),
		Vector3(4.23, .42, .98), Vector3(4.56, .86, .06)
	])
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	camera.position = Vector3(-0.115,1.515,1.32).lerp(Vector3(0.165,1.51,1.025),push)
	camera.look_at(Vector3(0,lerpf(1.449,1.494,push),0.065),Vector3.UP)
