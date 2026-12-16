extends RefCounted

var crouch := 0.
var cover_start := 0.
var previous: StringName
var departure := INF
var remaining := INF
var route_phase := INF
var corner_offset := Vector3.ZERO
var corner_yaw := 0.
var corner_weight := 0.
var track_yaw := 0.

func foot_frame(sign_x: float) -> Basis:
	return Basis(Vector3.UP,corner_yaw*corner_weight if sign_x > 0. else track_yaw)

func walk_weight() -> float:
	return smoothstep(0.,.25,minf(departure,remaining))

# Enter the distance-driven cycle at mid-stance. The left foot stays
# planted until the right lands. Only change track width in the air.
func first_step(phase: float, sign_x: float, distance: float, width: float,
		height: float, standing_width: float, pivot := Vector3.ZERO, stagger := 0.) -> Vector3:
	var foot := ankle_at(phase,sign_x,distance,width,height)
	if sign_x > 0. and departure < .75:
		foot.x = lerpf(standing_width,width,smoothstep(.25,.75,departure))
	elif sign_x < 0. and departure < .25:
		var rise := departure*4.
		foot.x = -lerpf(standing_width,width,smoothstep(0.,1.,rise))
		foot.z = distance*(.5*smoothstep(0.,1.,rise)-departure)
		foot.y = height+.068*pow(sin(PI*rise),2)
	# Reverse the opening half-step on the last cell. The supporting
	# boot widens during its preceding swing, before it takes weight.
	if sign_x > 0. and remaining < .75:
		var spread := 1.-smoothstep(.25,.75,remaining)
		foot.x = lerpf(foot.x,standing_width,spread)
	elif sign_x < 0. and remaining < .25:
		var fall := remaining*4.
		foot.x = -lerpf(standing_width,width,smoothstep(0.,1.,fall))
		foot.z = distance*(remaining-.5*smoothstep(0.,1.,fall))
		foot.y = height+.068*pow(sin(PI*fall),2)
	# Keep the standing lead throughout support, releasing it only in
	# swing. Reapply on the final swing before the last plant.
	if stagger != 0.:
		var lift_at := .25 if sign_x > 0. else 0.
		var land_at := .75 if sign_x > 0. else .25
		var centred := minf(1.,minf(departure,remaining))
		foot.z += sign_x*stagger*(1.-smoothstep(lift_at,land_at,centred))
	# Resolve the ankle and toe direction in the corner's fixed frame.
	# Enter and leave the constraint during swing, before load transfer.
	if sign_x > 0. and corner_weight > 0.:
		var lock := corner_offset*distance + Basis(Vector3.UP,corner_yaw)*Vector3.RIGHT*width
		lock += Basis(Vector3.UP,corner_yaw)*pivot-pivot
		lock.y = foot.y
		foot = foot.lerp(lock,corner_weight)
	elif sign_x < 0. and track_yaw != 0.:
		foot = foot_frame(sign_x)*(foot+pivot)-pivot
	return foot

static func impact(player: AnimationPlayer) -> float:
	if player.assigned_animation != "Hit":
		return 0.
	var t := player.current_animation_position/player.get_animation("Hit").length
	return smoothstep(0.,.21,t)*(1.-smoothstep(.21,.89,t))

func cover_weight(player: AnimationPlayer, delta: float) -> float:
	if player.assigned_animation != "Walk":
		departure = INF
		remaining = INF
		route_phase = INF
		corner_weight = 0.
		track_yaw = 0.
	if player.assigned_animation == "CoverStudy":
		if previous != "CoverStudy":
			cover_start = crouch if previous == "Hit" else 0.
		var length := player.get_animation("CoverStudy").length
		crouch = lerpf(cover_start,1.,minf(1.,player.current_animation_position/minf(.42,length)))
	elif player.assigned_animation == "Idle":
		crouch = maxf(0.,crouch-delta/.3)
	elif player.assigned_animation != "Hit":
		crouch = 0.
	previous = player.assigned_animation
	return smoothstep(0.,1.,crouch)

static func ankle_at(phase: float, sign_x: float, distance: float, width: float, height: float) -> Vector3:
	var t := fposmod(phase/TAU + (0.0 if sign_x > 0 else .5),1.0)
	var z := (.25-t+smoothstep(.5,1.0,t))*distance
	var lift := .085*pow(sin(TAU*maxf(0.0,t-.5)),2)
	return Vector3(width*sign_x,height+lift,z)

static func knee_at(axis: Vector3, a: float, b: float, sign_x: float) -> Vector3:
	var d := axis.length()
	var along := (a*a-b*b+d*d)/(2.0*d)
	var pole := Vector3(sign_x*.09,0,1).slide(axis.normalized()).normalized()
	return axis.normalized()*along + pole*sqrt(maxf(0,a*a-along*along))
