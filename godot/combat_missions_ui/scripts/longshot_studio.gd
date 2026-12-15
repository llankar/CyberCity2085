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
	turn("Head", Vector3(0.12 * (1-lift) + 0.008 * breath + 0.038 * sin(PI*smoothstep(3.3,4.7,t)), lerpf(-0.11, 0.14, lift), -0.035))
	var glance := lerpf(-0.04, 0.024, smoothstep(0.6,0.8,t))
	glance += 0.052 * (smoothstep(3.21,3.32,t) - smoothstep(4.91,5.08,t))
	for eye in ["EyeL", "EyeR"]:
		turn(eye, Vector3(0.047, glance, 0))
	var blink := 0.12 + 0.065 * smoothstep(3.9,5.3,t)
	for beat in [1.32, 4.93]:
		blink = maxf(blink, 1.0-smoothstep(0.015,0.085 if t < beat else 0.155,absf(t-beat)))
	face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"), blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"), lift * (0.41 + 0.45 * smoothstep(3.8, 5.2, t)))
	articulate(t, [
		Vector3(2.42, .62, .08), Vector3(2.76, .86, .14), Vector3(3.08, .68, .68),
		Vector3(3.43, .56, .94), Vector3(3.74, .94, .05), Vector3(3.96, .72, .12),
		Vector3(4.23, .42, .98), Vector3(4.56, .86, .06)
	])
	caption.text = "Longshot  ·  J’ai encore son canal ouvert." if t > 2.2 and t < 4.9 else ""
	camera.position = Vector3(-0.115,1.515,1.32).lerp(Vector3(0.165,1.51,1.025),push)
	camera.look_at(Vector3(0,lerpf(1.449,1.494,push),0.065),Vector3.UP)
