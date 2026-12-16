extends RefCounted

var crouch := 0.

func cover_weight(player: AnimationPlayer, delta: float) -> float:
	if player.assigned_animation == "CoverStudy":
		var length := player.get_animation("CoverStudy").length
		crouch = minf(1.,player.current_animation_position/minf(.42,length))
	elif player.assigned_animation == "Idle":
		crouch = maxf(0.,crouch-delta/.3)
	else:
		crouch = 0.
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
