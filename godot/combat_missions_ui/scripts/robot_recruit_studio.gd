extends "res://scripts/wraith_studio.gd"

# Initial scan, final yaw, acknowledgement pitch, focus distance.
const MOTION := {
    "robot14": Vector4(.21,-.19,.031,.96),
    "robot15": Vector4(-.27,.14,-.024,.88),
    "robot16": Vector4(.18,-.21,.04,.98),
    "robot17": Vector4(-.23,-.27,.034,.89),
    "robot18": Vector4(.22,.19,-.032,.91),
    "robot19": Vector4(-.18,-.25,.04,.90),
    "robot10": Vector4(-.21,-.18,.042,.93),
    "robot11": Vector4(.26,.18,-.026,.85),
    "robot12": Vector4(-.21,-.13,.027,.97),
    "robot13": Vector4(.21,-.29,.041,.88),
    "robot06": Vector4(-.16,-.16,.037,.87),
    "robot07": Vector4(.24,.09,-.022,.88),
    "robot08": Vector4(-.23,-.11,.043,.93),
    "robot09": Vector4(.18,-.21,.021,.91),
    "robot02": Vector4(.09,-.22,.04,.86),
    "robot03": Vector4(-.18,-.07,-.045,.92),
    "robot04": Vector4(.13,.06,.062,.89),
    "robot05": Vector4(-.27,-.18,.023,.82),
}
const LINES := {
    "robot14": "Gardez le canal ouvert.",
    "robot15": "Deux signaux. Au fond.",
    "robot16": "Je tiens le passage.",
    "robot17": "?quipe en place. ? vous.",
    "robot18": "Balise active. Suivez-moi.",
    "robot19": "Je surveille la sortie.",
    "robot10": "Je couvre la porte. Avancez.",
    "robot11": "Signal re?u. Je prends la t?te.",
    "robot12": "Le couloir est libre.",
    "robot13": "Mouvement sur le toit. ? gauche.",
    "robot06": "Position tenue. Rien ne passe.",
    "robot07": "Suivez ma balise. Par ici.",
    "robot08": "Je bloque le sas. Passez.",
    "robot09": "Trois signatures. Droit devant.",
    "robot02": "Transmission reçue. Je prends le relais.",
    "robot03": "Accès ouvert. Avancez.",
    "robot04": "Contact en approche. À couvert.",
    "robot05": "Cible localisée. Je verrouille.",
}

func pose(t: float) -> void:
    super.pose(t)
    var motion: Vector4 = MOTION[chassis_id]
    var focus := smoothstep(4.44,6.65,t)
    var check := smoothstep(.47,1.21,t)-smoothstep(1.21,1.77,t)
    helmet.rotation.y += motion.x*check + motion.y*focus
    helmet.rotation.x += motion.z*(check-focus)
    camera.position = camera.position.lerp(Vector3(.19,1.52,motion.w),focus)
    camera.look_at(Vector3(0,lerpf(1.384,1.49,focus),.045),Vector3.UP)
    caption.text = LINES[chassis_id] if t > 1.92 and t < 4.5 else ""
