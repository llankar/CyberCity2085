extends Node2D
## Actual action effects, scaled in screen pixels so zoom cannot hide a shot.
var quality := 2
var effects: Array[Dictionary] = []
const LIMIT := 64
const BALLISTIC_TRAVEL_TIME := 0.24
const BALLISTIC_TRAIL_TIME := 0.32
const PSI_STRIKE_TRAVEL_TIME := 0.24
const PSI_STRIKE_RING_TIME := 0.32
const SERVO_PUNCH_CONTACT_TIME := 0.317
const SHIELD_BASH_CONTACT_TIME := 0.60
const ROBOT_RECRUIT_MELEE_SPEED := 1.6
const ROBOT_RECRUIT_MELEE_CONTACT := 0.633333 / ROBOT_RECRUIT_MELEE_SPEED
const ENEMY_MELEE_CONTACT_TIMES := {
	"enemy_starver_20_long_claw": 0.30,
	"enemy_mutant_animal_01_sewer_boar": 0.40,
	"enemy_giant_robot_08_claw_demolisher": 0.63,
	"enemy_giant_robot_17_blade_hunter": 0.63,
	"enemy_giant_robot_19_mining_combat": 0.63,
}
const BALLISTIC_KINDS := ["fire", "plasma", "emp", "sensor_lock", "rocket", "flame", "rail", "toxin", "precision", "harpoon"]
const ACTOR_FIRE_EFFECTS := {
	"enemy_giant_robot_03_missile_artillery": "rocket",
	"enemy_giant_robot_18_anti_air": "rocket",
	"enemy_giant_robot_06_flame_unit": "flame",
	"enemy_giant_robot_05_railgun_sniper": "rail",
	"enemy_corp_37_robot_sniper": "rail",
	"enemy_corp_samurai_robot_sniper": "precision",
	"enemy_corp_37_power_armor_sniper": "rail",
	"enemy_corp_samurai_power_armor_sniper": "precision",
	"enemy_raider_16_harpoon_gunner": "harpoon",
}
const THROW_RELEASE_TIME := 0.39
const THROW_FLIGHT_TIME := 0.28
const EXPLOSIVE_THROWER := "enemy_raider_12_explosive_thrower"
const LIGHTING = preload("res://scripts/visual_lighting.gd")
var _glow: Texture2D

func _draw_psi_strike(origin: Vector2, target: Vector2, age: float, px: float, hive: bool) -> void:
	var color := Color(0.47, 1.0, 0.41) if hive else Color(0.78, 0.42, 1.0)
	if age >= PSI_STRIKE_TRAVEL_TIME:
		var phase := (age - PSI_STRIKE_TRAVEL_TIME) / PSI_STRIKE_RING_TIME
		draw_arc(target, lerpf(5.0, 27.0, phase) * px, 0, TAU, 32,
			Color(color, 1.0 - phase), 2.5 * px, true)
		return
	var progress := age / PSI_STRIKE_TRAVEL_TIME
	if hive:
		var heading := (target - origin).angle()
		for ring in range(3):
			draw_arc(origin, (7.0 + ring * 7.0 + progress * 10.0) * px,
				heading - 1.0, heading + 1.0, 16, Color(color, (1.0 - progress) * .8), 1.5 * px, true)
	var normal := (target - origin).normalized().orthogonal()
	var points := PackedVector2Array()
	for index in range(13):
		var position := lerpf(maxf(0.0, progress - 0.44), progress, float(index) / 12.0)
		points.append(origin.lerp(target, position) + normal * sin(position * TAU * 3.0 - age * 22.0)
			* sin(position * PI) * 6.0 * px)
	draw_polyline(points, Color(color, 0.25), 8.0 * px, true)
	draw_polyline(points, color, 2.5 * px, true)
	draw_circle(points[-1], 3.0 * px, Color(.82, 1.0, .78) if hive else Color(.93, .79, 1.0), true)

func _ready() -> void:
	_glow = LIGHTING.glow_texture()
	set_process(false)

func burst(kind: String, origin: Vector2, target: Vector2, delay: float = 0.0,
		flight_time: float = BALLISTIC_TRAVEL_TIME, hits_target: bool = true) -> void:
	if effects.size() >= LIMIT: effects.pop_front()
	var life := 0.65
	if kind == "smoke": life = 2.4
	elif kind in ["psi","heal","explosion"]: life = 1.15
	elif kind in ["psi_strike", "hive_strike"]: life = PSI_STRIKE_TRAVEL_TIME + PSI_STRIKE_RING_TIME
	elif kind in ["psi_fizzle", "hive_fizzle"]: life = PSI_STRIKE_TRAVEL_TIME
	elif kind == "plasma": life = 0.85
	elif kind == "throw": life = THROW_FLIGHT_TIME
	elif kind == "salvo_rocket": life = flight_time
	elif kind == "knife": life = 0.56
	elif kind in ["impact_metal", "impact_organic"]: life = 0.26
	effects.append({"kind":kind,"from":origin,"to":target,"age":-delay,"life":life,
		"hits_target":hits_target, "flight_time":flight_time})
	if kind == "explosion" and quality > 0: burst("smoke",target,target,delay)
	if kind == "throw": burst("explosion", target, target, delay + THROW_FLIGHT_TIME)
	set_process(true)
	queue_redraw()

func _process(delta: float) -> void:
	for effect: Dictionary in effects: effect["age"] += delta
	effects = effects.filter(func(e: Dictionary): return e["age"] < e["life"])
	queue_redraw()
	if effects.is_empty(): set_process(false)

func _draw() -> void:
	var zoom := maxf(0.05,get_global_transform_with_canvas().get_scale().x)
	var px := clampf(get_viewport_rect().size.y/1080.0,0.85,2.5)/zoom
	for e: Dictionary in effects:
		var age: float = e["age"]
		if age < 0: continue
		var t: float = age/float(e["life"])
		var a: Vector2 = e["from"]
		var b: Vector2 = e["to"]
		var kind: String = e["kind"]
		var hits_target: bool = e.get("hits_target", true)
		if not hits_target and kind in BALLISTIC_KINDS:
			var miss_offset := Vector2(36.0, 0.0) if kind == "rocket" else (b - a).normalized().orthogonal() * 18.0
			b += miss_offset * px
		if kind in ["psi_strike", "psi_fizzle", "hive_strike", "hive_fizzle"]:
			_draw_psi_strike(a, b, age, px, kind.begins_with("hive_"))
			continue
		if kind == "precision_warning":
			var warning := Color(1.0, 0.36, 0.29, (1.0 - t) * 0.85)
			draw_dashed_line(a, b, warning, 1.5 * px, 7.0 * px, true, true)
			draw_arc(b, lerpf(15.0, 6.0, t) * px, 0, TAU, 24, warning, 1.5 * px, true)
			continue
		if kind in ["impact_metal", "impact_organic"]:
			_draw_body_impact(b, t, px, kind == "impact_metal")
			continue
		var col := Color(1,0.72,0.22,1-t)
		if kind in ["psi","heal"]: col = Color(0.7,0.35,1,1-t) if kind == "psi" else Color(0.1,1,0.65,1-t)
		elif kind == "plasma": col = Color(0.15,0.85,1,1-t)
		elif kind == "emp": col = Color(0.2,0.75,1,1-t)
		elif kind == "sensor_lock": col = Color(0.95,0.36,0.85,1-t)
		elif kind == "rail": col = Color(0.52,0.88,1.0,1-t)
		elif kind == "precision": col = Color(1.0,0.87,0.62,1-t)
		elif kind == "flame": col = Color(1.0,0.43,0.12,1-t)
		elif kind == "toxin": col = Color(0.55,0.96,0.20,1-t)
		if quality > 0 and kind not in ["smoke", "throw", "salvo_rocket", "toxin", "harpoon", "sensor_lock"]:
			_draw_flash(a,b,kind,age,t,col,px)
		if kind == "smoke":
			for i in range(5):
				var drift := Vector2(sin(float(i)*2.4)*t*20,-t*(22+float(i)*8))*px
				draw_circle(b+drift,(5+t*(12+float(i)*3))*px,Color(0.12,0.15,0.18,(1-t)*0.22))
		elif kind == "throw":
			var tip := a.lerp(b, t) - Vector2(0, sin(t * PI) * 55 * px)
			draw_circle(tip, 4.0 * px, Color(0.55, 1.0, 0.25))
			draw_circle(tip, 2.0 * px, Color(1.0, 0.75, 0.3))
		elif kind == "salvo_rocket":
			_draw_rocket(a, b, t, age, px)
			if age < 0.09:
				var flash := 1.0 - age / 0.09
				draw_circle(a, (3.0 + 5.0 * flash) * px, Color(1.0, 0.58, 0.17, flash), true)
		elif kind in BALLISTIC_KINDS:
			var flight: float = e.get("flight_time", BALLISTIC_TRAVEL_TIME)
			var trail_time := flight + BALLISTIC_TRAIL_TIME - BALLISTIC_TRAVEL_TIME
			var travel := clampf(age/flight,0,1)
			var tip := a.lerp(b,travel)
			var tail := a.lerp(b,maxf(0,travel-0.20))
			if kind == "harpoon":
				if age < BALLISTIC_TRAIL_TIME and not tip.is_equal_approx(a):
					_draw_harpoon(a, b, tip, clampf(1.0 - age / BALLISTIC_TRAIL_TIME, 0.0, 1.0), px)
			elif kind == "toxin":
				if age < BALLISTIC_TRAVEL_TIME:
					tip -= Vector2(0, sin(travel * PI) * 22.0 * px)
					draw_circle(tip, 6.0 * px, Color(col, 0.30), true)
					draw_circle(tip, 3.0 * px, col, true)
			elif kind == "rocket" and age < BALLISTIC_TRAIL_TIME:
				_draw_rocket(a, b, travel, age, px)
			elif kind == "flame" and age < BALLISTIC_TRAIL_TIME:
				_draw_flame(a, b, travel, age, px)
			elif kind == "rail" and age < BALLISTIC_TRAIL_TIME:
				var afterglow := 1.0 - age / BALLISTIC_TRAIL_TIME
				draw_line(a,tip,Color(col,afterglow*0.25),9*px,true)
				draw_line(a,tip,Color(0.8,0.96,1.0,afterglow),2*px,true)
			elif kind == "precision":
				if age < flight:
					var trace_start := a.lerp(b, maxf(0.0, travel - 0.42))
					draw_line(trace_start, tip, Color(0.10, 0.045, 0.015, col.a * 0.75), 4.5 * px, true)
					draw_line(trace_start, tip, col, 2.0 * px, true)
			elif kind == "sensor_lock":
				if age < BALLISTIC_TRAVEL_TIME and not tip.is_equal_approx(a):
					draw_dashed_line(a, tip, Color(.08, .02, .10, .80), 4.0 * px, 5.0 * px, true, true)
					draw_dashed_line(a, tip, Color(col, .85), 1.8 * px, 5.0 * px, true, true)
					draw_arc(tip, 4.0 * px, 0.0, TAU, 12, col, 1.5 * px, true)
			elif age < trail_time:
				draw_line(tail,tip,Color(col,0.16),12*px,true)
				draw_line(tail,tip,col,(4.0 if kind == "plasma" else 2.8)*px,true)
				draw_circle(tip,(4.5 if kind == "plasma" else 2.5)*px,Color(0.9,1,1,col.a))
			if (hits_target or kind == "rocket") and (quality > 0 or kind == "sensor_lock") and age >= flight:
				var impact_age := age-flight
				if kind == "toxin":
					draw_arc(b, (3.0 + impact_age * 36.0) * px, 0, TAU, 20, col, 2.0 * px, true)
				elif kind == "rocket":
					var fade := maxf(0.0, 1.0 - impact_age / 0.20)
					draw_arc(b, (5.0 + impact_age * 75.0) * px, 0, TAU, 24, Color(1.0, 0.53, 0.19, fade), 2.0 * px, true)
				elif kind == "emp":
					draw_arc(b, (6.0 + impact_age * 42.0) * px, 0, TAU, 20, col, 1.5 * px, true)
				elif kind == "sensor_lock":
					var radius := lerpf(18.0, 12.0, clampf(impact_age / .12, 0.0, 1.0)) * px
					var lock_color := Color(col, 1.0 - smoothstep(.16, .40, impact_age))
					var outline_color := Color(.08, .02, .10, lock_color.a)
					for side: Vector2 in [Vector2(-1, -1), Vector2(1, -1), Vector2(-1, 1), Vector2(1, 1)]:
						var corner := b + side * radius
						var bracket := PackedVector2Array([
							corner - Vector2(side.x, 0.0) * radius * .55,
							corner,
							corner - Vector2(0.0, side.y) * radius * .55,
						])
						draw_polyline(bracket, outline_color, 5.0 * px, true)
						draw_polyline(bracket, lock_color, 2.5 * px, true)
					continue
				var sparks := 9 if quality == 2 else 4
				for index in range(sparks):
					var angle := float(index)*2.39996
					var direction := Vector2(cos(angle),sin(angle)*.65)
					var tip_spark := b+(direction*impact_age*(70+index*9)+Vector2(0,impact_age*impact_age*70))*px
					draw_line(tip_spark,tip_spark-direction*4*px,Color(col,(1-t)*.8),1.4*px,true)
			if age < 0.14 and kind not in ["sensor_lock", "harpoon"]:
				var flash_size := 14.0 if kind == "plasma" else (8.0 if kind == "precision" else 11.0)
				var radius := flash_size * (1.0 - age / 0.14) * px
				var axis := (b - a).normalized() if kind == "precision" else Vector2.RIGHT
				draw_circle(a,radius*1.8,Color(col,0.12))
				draw_circle(a,radius,Color(col,0.7))
				draw_line(a-axis*radius*1.4,a+axis*radius*1.4,Color(1,1,0.8),2*px,true)
		elif kind in ["melee", "knife"]:
			var compact := kind == "knife"
			var radius := (lerpf(9.0, 17.0, t) if compact else lerpf(20.0, 38.0, t)) * px
			var start := (b-a).angle()-1.2+t*1.7
			var end := start + (0.95 if compact else 1.5)
			draw_arc(b,radius,start,end,24,Color(col,0.2),(7.0 if compact else 13.0)*px,true)
			draw_arc(b,radius,start,end,24,col,(2.5 if compact else 4.0)*px,true)
		elif kind == "explosion":
			draw_circle(b,(14+48*t)*px,Color(1,0.2+0.4*t,0.03,(1-t)*0.38))
			draw_arc(b,(10+58*t)*px,0,TAU,48,col,3*px,true)
		elif kind == "psi":
			if a.distance_to(b) > 1:
				var points := PackedVector2Array()
				for i in range(17):
					var f := float(i)/16.0
					points.append(a.lerp(b,f)+Vector2(0,sin(f*TAU*3+age*20)*7*px*sin(f*PI)))
				draw_polyline(points,Color(col,0.17),12*px,true)
				draw_polyline(points,col,3*px,true)
			draw_arc(b,(10+38*t)*px,0,TAU,48,col,3*px,true)
		elif kind == "impact":
			draw_circle(b,(12*(1-t)+2)*px,Color(1,0.65,0.2,(1-t)*0.35))
			draw_arc(b,(4+20*t)*px,0,TAU,32,col,2*px,true)
		elif kind == "heal":
			if age < .30 and a.distance_squared_to(b) > 1.0:
				var pulse := clampf(age / .30, 0.0, 1.0)
				var tip := a.lerp(b, pulse)
				var tail := a.lerp(b, maxf(0.0, pulse - .40))
				draw_line(tail, tip, Color(col, .85), 2.0 * px, true)
				draw_circle(tip, 2.8 * px, Color(.72, 1.0, .86, 1.0), true)
			draw_arc(b,(5+32*t)*px,0,TAU,32,col,3*px,true)
			var arm := 5.5 * px
			var cross_color := Color(0.65, 1.0, 0.83, 1.0 - t)
			draw_line(b - Vector2(arm, 0), b + Vector2(arm, 0), cross_color, 2.2 * px, true)
			draw_line(b - Vector2(0, arm), b + Vector2(0, arm), cross_color, 2.2 * px, true)
		else:
			draw_arc(b,(5+32*t)*px,0,TAU,32,col,3*px,true)
		if quality > 0 and kind not in BALLISTIC_KINDS and kind not in ["smoke", "throw", "salvo_rocket"]:
			var count := 18 if quality == 2 else 8
			for i in range(count):
				var angle := float(i)*2.39996
				var drift := Vector2(cos(angle),sin(angle)*0.65)
				var p := b+(drift*t*(20+float(i%5)*10)+Vector2(0,-18*t+22*t*t))*px
				draw_line(p,p-drift*6*px,col,1.8*px,true)

func _draw_body_impact(center: Vector2, progress: float, px: float, metal: bool) -> void:
	var fade := 1.0 - progress
	if metal:
		draw_circle(center, maxf(1.0, 4.0 * fade) * px, Color(1.0, 0.92, 0.66, fade), true)
		var count := 7 if quality > 0 else 3
		for i in range(count):
			var angle := float(i) * TAU / count
			var direction := Vector2(cos(angle), sin(angle) * 0.75)
			var spark := center + direction * (5.0 + progress * (15.0 + float(i % 3) * 6.0)) * px
			draw_line(spark, spark - direction * (6.0 * fade) * px, Color(1.0, 0.66, 0.24, fade), 1.7 * px, true)
	else:
		var radius := (5.0 + 13.0 * progress) * px
		draw_arc(center, radius, 0, TAU, 20, Color(0.13, 0.025, 0.035, fade * 0.85), 4.0 * px, true)
		draw_arc(center, radius, 0, TAU, 20, Color(1.0, 0.46, 0.40, fade), 2.0 * px, true)
		draw_circle(center, 8.0 * fade * px, Color(1.0, 0.63, 0.51, 0.35 * fade), true)


func _draw_rocket(origin: Vector2, target: Vector2, travel: float, age: float, px: float) -> void:
	if quality > 0:
		for i in range(7):
			var fraction := travel - float(i + 1) * 0.045
			if fraction < 0.0: break
			var drift := Vector2(sin(float(i) * 2.4) * i * 0.7, -float(i)) * px
			var fade := maxf(0.0, 1.0 - age / BALLISTIC_TRAIL_TIME)
			draw_circle(origin.lerp(target, fraction) + drift, (3.0 + i * 0.8) * px, Color(0.67, 0.59, 0.51, fade * 0.55), true)
	if travel >= 1.0: return
	var tip := origin.lerp(target, travel)
	var exhaust := tip - (target - origin).normalized() * 11.0 * px
	draw_line(exhaust, tip, Color(1.0, 0.38, 0.08), 5.0 * px, true)
	draw_circle(tip, 3.2 * px, Color(1.0, 0.91, 0.67), true)

func _draw_flame(origin: Vector2, target: Vector2, travel: float, age: float, px: float) -> void:
	var fade := 1.0 - age / BALLISTIC_TRAIL_TIME
	var side := (target - origin).normalized().orthogonal()
	var count := 12 if quality > 0 else 6
	for i in range(count):
		var fraction := travel * float(i + 1) / count
		var width := lerpf(3.0, 13.0, fraction) * px
		var center := origin.lerp(target, fraction)
		center += side * sin(float(i) * 2.4 + age * 32.0) * width * 0.6
		draw_circle(center, width, Color(1.0, 0.32, 0.07, fade * 0.48), true)
		draw_circle(center, width * 0.48, Color(1.0, 0.8, 0.3, fade * 0.85), true)

func _draw_harpoon(origin: Vector2, target: Vector2, tip: Vector2, fade: float, px: float) -> void:
	var axis := origin.direction_to(target)
	var flank := axis.orthogonal()
	var shaft := tip - axis * minf(14.0 * px, origin.distance_to(tip))
	var barbs := tip - axis * minf(6.0 * px, origin.distance_to(tip))
	draw_line(origin, shaft, Color(0.06, 0.07, 0.08, fade), 3.2 * px, true)
	draw_line(origin, shaft, Color(0.74, 0.63, 0.42, fade), 1.3 * px, true)
	draw_line(shaft, tip, Color(0.78, 0.87, 0.92, fade), 2.5 * px, true)
	draw_colored_polygon(PackedVector2Array([tip, barbs + flank * 3.2 * px, barbs - flank * 3.2 * px]),
		Color(0.9, 0.96, 1.0, fade))

func _draw_flash(origin: Vector2, target: Vector2, kind: String, age: float, t: float, color: Color, px: float) -> void:
	if _glow == null: return
	var center := target
	var radius := 35.0
	var alpha := (1-t)*.55
	if kind in BALLISTIC_KINDS:
		center = origin if age < .14 else target
		var since_impact := age - BALLISTIC_TRAVEL_TIME
		alpha = maxf(0,1-age/.14)*1.3 if age < .14 else (maxf(0,1-since_impact/.15)*.7 if since_impact >= 0.0 else 0.0)
		radius = 46 if kind == "plasma" else 34
	elif kind == "explosion":
		radius = 85+45*t
		alpha = pow(1-t,2)*1.3
	elif kind in ["heal","psi"]:
		radius = 38+18*sin(t*PI)
		alpha = sin(t*PI)*.65
		if kind == "heal":
			for i in range(3 if quality == 2 else 1):
				var point := target+Vector2(sin(float(i)*2.4+t*4)*16,-t*55-i*10)*px
				draw_line(point-Vector2(4,0)*px,point+Vector2(4,0)*px,Color(color,1-t),2*px,true)
				draw_line(point-Vector2(0,4)*px,point+Vector2(0,4)*px,Color(color,1-t),2*px,true)
	# Reuse the same cached soft texture as the environment pools.
	draw_texture_rect(_glow,Rect2(center-Vector2(radius,radius*.65)*px,Vector2(radius*2,radius*1.3)*px),false,Color(color,alpha))
