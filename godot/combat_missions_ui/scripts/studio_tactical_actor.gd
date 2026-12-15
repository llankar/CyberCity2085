extends Node
## Map catalogue motion onto the connected studio body. Keep studio bone
## lengths, including the neck. Copying joint positions stretches the skin.
const Human = preload("res://scripts/studio_human.gd")
const PROFILES := {
	"longshot": ["agent_diverse_04_trench_sniper", Vector2(.5,.706), .295],
	"rook": ["agent_samurai", Vector2(.512,.758), .355],
	"oracle": ["agent_psi", Vector2(.5,.727), .367],
	"null": ["agent_diverse_24_hooded_psion", Vector2(.514,.78), .385],
}
var player: AnimationPlayer
var source: Skeleton3D
var target: Skeleton3D
var joints := {}
var rigify := false

func bind(actor: Node3D, identity: String) -> bool:
	if not PROFILES.has(identity):
		return false
	var profile: Array = PROFILES[identity]
	if actor.get_meta("catalogue_model_key","") != "individual/" + profile[0]:
		return false
	var rigs := actor.find_children("*","Skeleton3D",true,false)
	if rigs.size() != 1:
		return false
	source = rigs[0]
	player = actor.get_meta("animation_player",null)
	if not player:
		return false
	rigify = identity == "rook"
	var names := ["DEF-spine","DEF-spine.001","DEF-spine.003","DEF-spine.004","DEF-spine.006"] if rigify else ["pelvis","spine_01","spine_03","neck_01","Head"]
	for side: String in ["L","R"]:
		for part: String in (["DEF-upper_arm.","DEF-forearm.","DEF-hand.","DEF-thigh.","DEF-shin.","DEF-foot."] if rigify else ["upperarm_","lowerarm_","hand_","thigh_","calf_","foot_"]):
			names.append(part + (side if rigify else side.to_lower()))
	var labels := ["Pelvis","Spine","Chest","Neck","Head","ArmL","ForearmL","HandL","ThighL","ShinL","FootL","ArmR","ForearmR","HandR","ThighR","ShinR","FootR"]
	for i in names.size():
		var joint := source.find_bone(names[i])
		if joint < 0:
			return false
		joints[labels[i]] = joint
	var filename := identity + "_studio.glb"
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://cinematics/"+filename),state) != OK:
		return false
	var model := doc.generate_scene(state) as Node3D
	if not model:
		return false
	var skeletons := model.find_children("*","Skeleton3D",true,false)
	if skeletons.size() != 1 or not Human.dress(model,filename,ShaderMaterial.new(),profile[1],profile[2]):
		model.free()
		return false
	target = skeletons[0]
	for label: String in labels:
		if not label.begins_with("Hand") and not label.begins_with("Foot") and target.find_bone(label) < 0:
			model.free()
			return false
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if mesh.name in ["geometry_0","Character","ActualCopperQuiff148"]:
			mesh.hide()
	model.scale = Vector3.ONE * 1.09
	source.add_child(model)
	process_priority = 10
	actor.add_child(self)
	sync_pose()
	return true

func point(label: String) -> Vector3:
	return source.get_bone_global_pose(joints[label]).origin

func delta_basis(label: String) -> Basis:
	var i: int = joints[label]
	return (source.get_bone_global_pose(i).basis * source.get_bone_global_rest(i).basis.inverse()).orthonormalized()

func rotate_joint(label: String, delta: Basis) -> void:
	var i := target.find_bone(label)
	var parent := target.get_bone_parent(i)
	var frame := Basis.IDENTITY if parent < 0 else target.get_bone_global_pose(parent).basis.orthonormalized()
	target.set_bone_pose_rotation(i,(frame.inverse()*delta*target.get_bone_global_rest(i).basis).get_rotation_quaternion())

func aim(label: String, rest: Vector3, direction: Vector3, motion: Basis) -> void:
	var axis := (motion * rest).normalized()
	var goal := direction.normalized()
	if goal.is_zero_approx():
		goal = axis
	rotate_joint(label,Basis(Quaternion(axis,goal))*motion)

# The scanned coat walks along X and the other scans use different arm
# corrections. Rebuild the stride along studio +Z on the same animation clock.
func stride(side: String, sign_x: float, phase: float) -> void:
	var swing := sign_x*cos(phase)
	var lift := maxf(0.0,-sign_x*sin(phase))
	var knee := .12+.66*lift
	var hip := .46*swing+knee*.5
	var pelvis := delta_basis("Pelvis")
	var chest := delta_basis("Chest")
	aim("Thigh"+side,Vector3(.074*sign_x,-.433,.032),Vector3(.028*sign_x,-cos(hip),sin(hip)),pelvis)
	aim("Shin"+side,Vector3(.061*sign_x,-.377,-.032),Vector3(.04*sign_x,-cos(hip-knee),sin(hip-knee)),pelvis)
	aim("Arm"+side,Vector3(.123*sign_x,-.176,.003),chest*Vector3(.27*sign_x,-1,-.38*swing-.16),chest)
	aim("Forearm"+side,Vector3(.118*sign_x,-.104,.163),chest*Vector3(-.11*sign_x,-.82,.4-.48*swing),chest)

func sync_pose() -> void:
	var pelvis := target.find_bone("Pelvis")
	var offset := point("Pelvis")-source.get_bone_global_rest(joints.Pelvis).origin
	var walking := not rigify and player.assigned_animation == "Walk"
	var phase := 0.0
	if walking:
		phase = TAU*player.current_animation_position/player.get_animation("Walk").length
		offset = Vector3(.026*sin(phase),.035+.034*cos(2*phase),0)
	target.set_bone_pose_position(pelvis,target.get_bone_rest(pelvis).origin+offset/1.09)
	for label: String in ["Pelvis","Spine","Chest","Neck","Head"]:
		rotate_joint(label,delta_basis(label))
	for side: String in ["L","R"]:
		var sign_x := 1.0 if side == "L" else -1.0
		if walking:
			stride(side,sign_x,phase)
			continue
		var upper := point("Forearm"+side)-point("Arm"+side)
		var lower := point("Hand"+side)-point("Forearm"+side)
		# Scanned agents have a crossed-arm bind correction inside their clips.
		if not rigify:
			var chest := delta_basis("Chest")
			var folded := smoothstep(.08,.22,-sign_x*(chest.inverse()*upper).x)
			upper = upper.lerp(chest*Vector3(.06*sign_x,-.23,.06),folded)
			lower = lower.lerp(chest*Vector3(-.14*sign_x,.035,.23),folded)
		var torso := delta_basis("Chest")
		var base := delta_basis("Pelvis")
		aim("Arm"+side,Vector3(.123*sign_x,-.176,.003),upper,torso)
		aim("Forearm"+side,Vector3(.118*sign_x,-.104,.163),lower,torso)
		aim("Thigh"+side,Vector3(.074*sign_x,-.433,.032),point("Shin"+side)-point("Thigh"+side),base)
		aim("Shin"+side,Vector3(.061*sign_x,-.377,-.032),point("Foot"+side)-point("Shin"+side),base)

func _process(_delta: float) -> void:
	sync_pose()
