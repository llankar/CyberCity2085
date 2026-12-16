extends RefCounted
## Soft ambient occlusion below the animated soles in the travelling shot.
const Robot = preload("res://scripts/studio_tactical_robot.gd")
var patches: Array[MeshInstance3D] = []
var driver: Node
var robot: bool

func _init(view: SubViewport, performer: Node) -> void:
	driver = performer
	robot = driver is Robot
	var falloff := GradientTexture2D.new()
	falloff.fill = GradientTexture2D.FILL_RADIAL
	falloff.fill_from = Vector2(.5,.5)
	falloff.fill_to = Vector2(1,.5)
	falloff.gradient = Gradient.new()
	falloff.gradient.offsets = PackedFloat32Array([0,.39,.69,1])
	falloff.gradient.colors = PackedColorArray([Color.BLACK,Color(0,0,0,.88),Color(0,0,0,.26),Color(0,0,0,0)])
	var plane := PlaneMesh.new()
	plane.size = Vector2(.49,.72) if robot else Vector2(.38,.62)
	for side in ["L","R"]:
		var patch := MeshInstance3D.new()
		patch.name = "SoleContact"+side
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		patch.mesh = plane
		var surface := StandardMaterial3D.new()
		surface.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		surface.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		surface.albedo_texture = falloff
		patch.material_override = surface
		view.add_child(patch)
		patches.append(patch)

func update(actor: Node3D) -> void:
	for i in 2:
		var label := "FootL" if i == 0 else "FootR"
		var sole: Vector3
		if robot:
			sole = driver.parts[label].to_global(Vector3(0,-.064,.04))
		else:
			var rig: Skeleton3D = driver.target
			var bone := rig.find_bone(label)
			var delta := rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
			sole = rig.to_global(delta*Vector3(.219 if i == 0 else -.219,.00076,.046))
		var height := maxf(0.,sole.y-actor.global_position.y)
		var patch := patches[i]
		patch.position = Vector3(sole.x,actor.global_position.y+.006,sole.z)
		patch.rotation.y = actor.global_rotation.y
		patch.scale = Vector3.ONE*(1.+minf(.45,height*3.))
		patch.material_override.albedo_color = Color(1,1,1,.80/(1.+height*28.))
