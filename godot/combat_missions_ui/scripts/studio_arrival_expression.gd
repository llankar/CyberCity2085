extends RefCounted
## Preserve the tactical expression through a full, skipped or interrupted intro.
var face: MeshInstance3D
var rig: Skeleton3D
var eyes := {}
var blink: int
var concern: int
var initial_blink: float
var initial_concern: float
var concentration: int
var initial_concentration: float
var skin: ShaderMaterial
# An unset shader parameter is null even when its shader default is zero.
var initial_lid: Variant

func _init(driver: Node) -> void:
	rig = driver.target
	face = driver.face
	blink = face.find_blend_shape_by_name("Blink")
	concern = face.find_blend_shape_by_name("Concern")
	initial_blink = face.get_blend_shape_value(blink)
	initial_concern = face.get_blend_shape_value(concern)
	concentration = face.find_blend_shape_by_name("Focus")
	if concentration >= 0:
		initial_concentration = face.get_blend_shape_value(concentration)
	skin = face.material_override as ShaderMaterial
	if skin:
		initial_lid = skin.get_shader_parameter("lid_closure")
	for label in ["EyeL","EyeR"]:
		var i := rig.find_bone(label)
		eyes[i] = rig.get_bone_pose_rotation(i)

func pose(time: float, side: float) -> void:
	# Eyes acquire the new focus before the head and ease back as it catches up.
	var glance := .145*smoothstep(2.74,2.88,time)-.119*smoothstep(3.0,3.77,time)
	var focus := Basis(Vector3.UP,side*glance)*Basis(Vector3.RIGHT,-.028*smoothstep(2.9,3.5,time))
	for i: int in eyes:
		var axis := rig.get_bone_global_rest(i).basis.orthonormalized()
		rig.set_bone_pose_rotation(i,eyes[i]*(axis.inverse()*focus*axis).get_rotation_quaternion())
	var closure := 1.0-smoothstep(.018,.096 if time < 2.64 else .142,absf(time-2.64))
	var lid := maxf(closure,.085+.095*smoothstep(2.85,3.63,time))
	face.set_blend_shape_value(blink,lid)
	face.set_blend_shape_value(concern,.12+.31*smoothstep(2.54,3.33,time))
	if concentration >= 0:
		# Contract the brow as the eyes turn, then relax once the head settles.
		var tension := .75*smoothstep(2.66,2.96,time)-.51*smoothstep(3.21,3.96,time)
		face.set_blend_shape_value(concentration,lerpf(initial_concentration,1.0,tension))
	if skin:
		skin.set_shader_parameter("lid_closure",smoothstep(.17,.96,lid))

func restore() -> void:
	for i: int in eyes:
		rig.set_bone_pose_rotation(i,eyes[i])
	face.set_blend_shape_value(blink,initial_blink)
	face.set_blend_shape_value(concern,initial_concern)
	if concentration >= 0:
		face.set_blend_shape_value(concentration,initial_concentration)
	if skin:
		skin.set_shader_parameter("lid_closure",initial_lid)
