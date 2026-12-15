extends RefCounted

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
