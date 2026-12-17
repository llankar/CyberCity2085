extends "res://scripts/wraith_studio.gd"

func _init() -> void:
	chassis_id = "robot01"

func pose(t: float) -> void:
	super.pose(t)
	var lock_on := smoothstep(4.42,6.65,t)
	helmet.rotation.y -= .17 * lock_on
	helmet.rotation.y -= .062*(smoothstep(1.31,1.8,t)-smoothstep(3.13,3.8,t))
	camera.position = camera.position.lerp(Vector3(.19,1.52,.83),lock_on)
	camera.look_at(Vector3(0,lerpf(1.384,1.49,lock_on),.045),Vector3.UP)
	caption.text = "Signal reçu. Secteur sécurisé." if t > 1.92 and t < 4.5 else ""
