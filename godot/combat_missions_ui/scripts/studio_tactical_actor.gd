extends Node
## Map catalogue motion onto the connected studio body. Keep studio bone
## lengths, including the neck. Copying joint positions stretches the skin.
const Legs = preload("res://scripts/studio_stride.gd")
const Human = preload("res://scripts/studio_human.gd")
const PROFILES := {
	"longshot": ["agent_diverse_04_trench_sniper", Vector2(.5,.706), .295],
	"rook": ["agent_samurai", Vector2(.512,.758), .355],
	"oracle": ["agent_psi", Vector2(.5,.727), .367],
	"male25": ["agent_psi", Vector2(.5,.765), .385],
	"male20": ["agent_psi", Vector2(.5,.761), .385],
	"male07": ["agent_psi", Vector2(.5,.764), .385],
	"male42": ["agent_psi", Vector2(.504,.576), .385],
	"male43": ["agent_psi", Vector2(.508,.562), .385],
	"male44": ["agent_psi", Vector2(.508,.613), .385],
	"male45": ["agent_psi", Vector2(.504,.598), .373],
	"male46": ["agent_psi", Vector2(.509,.640), .399],
	"male48": ["agent_psi", Vector2(.509,.637), .409],
	"male50": ["agent_psi", Vector2(.507,.637), .394],
	"male41": ["agent_psi", Vector2(.504,.563), .385],
	"male40": ["agent_psi", Vector2(.504,.560), .385],
	"male39": ["agent_psi", Vector2(.504,.582), .385],
	"male38": ["agent_psi", Vector2(.504,.549), .385],
	"male37": ["agent_psi", Vector2(.504,.576), .385],
	"male36": ["agent_psi", Vector2(.504,.560), .385],
	"male35": ["agent_psi", Vector2(.504,.560), .385],
	"male34": ["agent_psi", Vector2(.503,.537), .385],
	"male33": ["agent_psi", Vector2(.504,.550), .385],
	"male32": ["agent_psi", Vector2(.504,.550), .385],
	"male31": ["agent_psi", Vector2(.505,.610), .385],
	"male30": ["agent_psi", Vector2(.502,.605), .385],
	"male29": ["agent_psi", Vector2(.503,.604), .385],
	"male28": ["agent_psi", Vector2(.503,.580), .385],
	"male27": ["agent_psi", Vector2(.503,.545), .385],
	"male26": ["agent_psi", Vector2(.502,.601), .385],
	"male24": ["agent_psi", Vector2(.506,.579), .385],
	"male23": ["agent_psi", Vector2(.503,.645), .385],
	"male22": ["agent_psi", Vector2(.516,.626), .385],
	"male21": ["agent_psi", Vector2(.502,.669), .385],
	"male19": ["agent_psi", Vector2(.502,.638), .385],
	"male18": ["agent_psi", Vector2(.502,.627), .385],
	"male17": ["agent_psi", Vector2(.502,.628), .385],
	"male15": ["agent_psi", Vector2(.502,.644), .385],
	"male13": ["agent_psi", Vector2(.502,.621), .385],
	"male12": ["agent_psi", Vector2(.502,.662), .385],
	"male11": ["agent_psi", Vector2(.502,.662), .385],
	"male10": ["agent_psi", Vector2(.502,.650), .385],
	"male09": ["agent_psi", Vector2(.502,.643), .385],
	"male08": ["agent_psi", Vector2(.502,.650), .385],
	"male06": ["agent_psi", Vector2(.502,.663), .385],
	"male05": ["agent_psi", Vector2(.502,.619), .385],
	"male04": ["agent_psi", Vector2(.502,.605), .385],
	"male03": ["agent_psi", Vector2(.502,.631), .385],
	"male02": ["agent_psi", Vector2(.502,.632), .385],
	"male01": ["agent_psi", Vector2(.502,.690), .385],
	"male47": ["agent_psi", Vector2(.5,.744), .385],
	"female28": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female30": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female31": ["agent_diverse_24_hooded_psion", Vector2(.5,.709), .385],
	"female32": ["agent_diverse_24_hooded_psion", Vector2(.502,.734), .385],
	"female33": ["agent_diverse_24_hooded_psion", Vector2(.502,.700), .385],
	"female34": ["agent_diverse_24_hooded_psion", Vector2(.502,.599), .385],
	"female35": ["agent_diverse_24_hooded_psion", Vector2(.502,.654), .385],
	"female36": ["agent_diverse_24_hooded_psion", Vector2(.502,.598), .385],
	"female37": ["agent_diverse_24_hooded_psion", Vector2(.502,.631), .385],
	"female38": ["agent_diverse_24_hooded_psion", Vector2(.502,.647), .385],
	"female40": ["agent_diverse_24_hooded_psion", Vector2(.502,.671), .385],
	"female41": ["agent_diverse_24_hooded_psion", Vector2(.502,.671), .385],
	"female42": ["agent_diverse_24_hooded_psion", Vector2(.502,.697), .385],
	"female43": ["agent_diverse_24_hooded_psion", Vector2(.518,.643), .385],
	"female45": ["agent_diverse_24_hooded_psion", Vector2(.502,.669), .385],
	"female46": ["agent_diverse_24_hooded_psion", Vector2(.512,.626), .385],
	"female47": ["agent_diverse_24_hooded_psion", Vector2(.502,.651), .385],
	"female48": ["agent_diverse_24_hooded_psion", Vector2(.502,.658), .385],
	"female49": ["agent_diverse_24_hooded_psion", Vector2(.502,.634), .385],
	"female50": ["agent_diverse_24_hooded_psion", Vector2(.502,.634), .385],
	"female27": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female26": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female25": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female24": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female23": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female22": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female21": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female20": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female19": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female18": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female17": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female16": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female15": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female14": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female13": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female12": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female11": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female09": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female05": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female03": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female01": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female10": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female07": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female04": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female02": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female39": ["agent_diverse_24_hooded_psion", Vector2(.5,.763), .385],
	"female44": ["agent_diverse_24_hooded_psion", Vector2(.5,.762), .385],
	"female29": ["agent_diverse_24_hooded_psion", Vector2(.5,.759), .385],
	"female08": ["agent_diverse_24_hooded_psion", Vector2(.5,.768), .385],
	"null": ["agent_diverse_24_hooded_psion", Vector2(.514,.78), .385],
}
var player: AnimationPlayer
const BODY_SCALE := 1.09
var studio_model: Node3D
var face: MeshInstance3D
var blink_index := -1
var fringe: Array[MeshInstance3D] = []
var source: Skeleton3D
var target: Skeleton3D
var joints := {}
var rigify := false
var catalogue_root: Node3D
var root_rest: Vector3
var cover_lead := 1.
var stance := Legs.new()
var upright := {}
# Lateral load, hip drop, shoulder yaw and forward pitch in metres/radians.
const POSTURES := {
	"longshot": Vector4(.048,-.018,-.22,.025),
	"rook": Vector4(-.033,-.032,.16,.074),
	"oracle": Vector4(.019,-.012,.075,-.036),
	"male25": Vector4(.031,-.023,.13,.028),
	"male20": Vector4(.023,-.019,.087,-.005),
	"male07": Vector4(.028,-.022,.15,-.015),
	"male42": Vector4(.024,-.027,.13,-.014),
	"male43": Vector4(.024,-.027,.13,-.014),
	"male44": Vector4(.024,-.027,.13,-.014),
	"male45": Vector4(.027,-.021,.116,-.013),
	"male46": Vector4(.031,-.024,.125,-.019),
	"male48": Vector4(.021,-.021,.096,-.012),
	"male50": Vector4(.029,-.028,.137,-.017),
	"male41": Vector4(.024,-.027,.13,-.014),
	"male40": Vector4(.024,-.027,.13,-.014),
	"male39": Vector4(.024,-.027,.13,-.014),
	"male38": Vector4(.024,-.027,.13,-.014),
	"male37": Vector4(.024,-.027,.13,-.014),
	"male36": Vector4(.024,-.027,.13,-.014),
	"male35": Vector4(.024,-.027,.13,-.014),
	"male34": Vector4(.024,-.027,.13,-.014),
	"male33": Vector4(.024,-.027,.13,-.014),
	"male32": Vector4(.024,-.027,.13,-.014),
	"male31": Vector4(.024,-.027,.13,-.014),
	"male30": Vector4(.024,-.027,.13,-.014),
	"male29": Vector4(.024,-.027,.13,-.014),
	"male28": Vector4(.024,-.027,.13,-.014),
	"male27": Vector4(.024,-.027,.13,-.014),
	"male26": Vector4(.024,-.027,.13,-.014),
	"male24": Vector4(.024,-.027,.13,-.014),
	"male23": Vector4(.024,-.027,.13,-.014),
	"male22": Vector4(.024,-.027,.13,-.014),
	"male21": Vector4(.024,-.027,.13,-.014),
	"male19": Vector4(.024,-.027,.13,-.014),
	"male18": Vector4(.024,-.027,.13,-.014),
	"male17": Vector4(.024,-.027,.13,-.014),
	"male15": Vector4(.024,-.027,.13,-.014),
	"male13": Vector4(.024,-.027,.13,-.014),
	"male12": Vector4(.024,-.027,.13,-.014),
	"male11": Vector4(.024,-.027,.13,-.014),
	"male10": Vector4(.024,-.027,.13,-.014),
	"male09": Vector4(.024,-.027,.13,-.014),
	"male08": Vector4(.024,-.027,.13,-.014),
	"male06": Vector4(.024,-.027,.13,-.014),
	"male05": Vector4(.024,-.027,.13,-.014),
	"male04": Vector4(.024,-.027,.13,-.014),
	"male03": Vector4(.024,-.027,.13,-.014),
	"male02": Vector4(.024,-.027,.13,-.014),
	"male01": Vector4(.024,-.027,.13,-.014),
	"male47": Vector4(.022,-.016,.098,-.042),
	"female28": Vector4(-.033,-.027,-.13,.052),
	"female30": Vector4(-.033,-.027,-.13,.052),
	"female31": Vector4(-.033,-.027,-.13,.052),
	"female32": Vector4(-.033,-.027,-.13,.052),
	"female33": Vector4(-.033,-.027,-.13,.052),
	"female34": Vector4(-.033,-.027,-.13,.052),
	"female35": Vector4(-.033,-.027,-.13,.052),
	"female36": Vector4(-.033,-.027,-.13,.052),
	"female37": Vector4(-.033,-.027,-.13,.052),
	"female38": Vector4(-.033,-.027,-.13,.052),
	"female40": Vector4(-.033,-.027,-.13,.052),
	"female41": Vector4(-.033,-.027,-.13,.052),
	"female42": Vector4(-.033,-.027,-.13,.052),
	"female43": Vector4(-.033,-.027,-.13,.052),
	"female45": Vector4(-.033,-.027,-.13,.052),
	"female46": Vector4(-.033,-.027,-.13,.052),
	"female47": Vector4(-.033,-.027,-.13,.052),
	"female48": Vector4(-.033,-.027,-.13,.052),
	"female49": Vector4(-.033,-.027,-.13,.052),
	"female50": Vector4(-.033,-.027,-.13,.052),
	"female27": Vector4(-.033,-.027,-.13,.052),
	"female26": Vector4(-.033,-.027,-.13,.052),
	"female25": Vector4(-.033,-.027,-.13,.052),
	"female24": Vector4(-.033,-.027,-.13,.052),
	"female23": Vector4(-.033,-.027,-.13,.052),
	"female22": Vector4(-.033,-.027,-.13,.052),
	"female21": Vector4(-.033,-.027,-.13,.052),
	"female20": Vector4(-.033,-.027,-.13,.052),
	"female19": Vector4(-.033,-.027,-.13,.052),
	"female18": Vector4(-.033,-.027,-.13,.052),
	"female17": Vector4(-.033,-.027,-.13,.052),
	"female16": Vector4(-.033,-.027,-.13,.052),
	"female15": Vector4(-.033,-.027,-.13,.052),
	"female14": Vector4(-.033,-.027,-.13,.052),
	"female13": Vector4(-.033,-.027,-.13,.052),
	"female12": Vector4(-.033,-.027,-.13,.052),
	"female11": Vector4(-.033,-.027,-.13,.052),
	"female09": Vector4(-.033,-.027,-.13,.052),
	"female05": Vector4(-.033,-.027,-.13,.052),
	"female03": Vector4(-.033,-.027,-.13,.052),
	"female01": Vector4(-.033,-.027,-.13,.052),
	"female10": Vector4(-.033,-.027,-.13,.052),
	"female07": Vector4(-.033,-.027,-.13,.052),
	"female04": Vector4(-.033,-.027,-.13,.052),
	"female02": Vector4(-.033,-.027,-.13,.052),
	"female39": Vector4(-.04,-.019,-.16,.037),
	"female44": Vector4(-.033,-.027,-.13,.052),
	"female29": Vector4(-.036,-.02,-.18,.041),
	"female08": Vector4(-.042,-.021,-.15,.048),
	"null": Vector4(-.058,-.024,-.19,.058),
}
# Lateral and fore-aft offset of the left boot from the support centre.
# Mirror on the other side so the centre of support stays on the cell.
const FOOTPRINTS := {
	"longshot": Vector2(.198,.074),
	"rook": Vector2(.226,-.036),
	"oracle": Vector2(.157,-.059),
	"male25": Vector2(.170,-.032),
	"male20": Vector2(.166,.031),
	"male07": Vector2(.174,-.042),
	"male42": Vector2(.174,-.042),
	"male43": Vector2(.174,-.042),
	"male44": Vector2(.174,-.042),
	"male45": Vector2(.167,.051),
	"male46": Vector2(.176,-.041),
	"male48": Vector2(.170,-.038),
	"male50": Vector2(.182,-.049),
	"male41": Vector2(.174,-.042),
	"male40": Vector2(.174,-.042),
	"male39": Vector2(.174,-.042),
	"male38": Vector2(.174,-.042),
	"male37": Vector2(.174,-.042),
	"male36": Vector2(.174,-.042),
	"male35": Vector2(.174,-.042),
	"male34": Vector2(.174,-.042),
	"male33": Vector2(.174,-.042),
	"male32": Vector2(.174,-.042),
	"male31": Vector2(.174,-.042),
	"male30": Vector2(.174,-.042),
	"male29": Vector2(.174,-.042),
	"male28": Vector2(.174,-.042),
	"male27": Vector2(.174,-.042),
	"male26": Vector2(.174,-.042),
	"male24": Vector2(.174,-.042),
	"male23": Vector2(.174,-.042),
	"male22": Vector2(.174,-.042),
	"male21": Vector2(.174,-.042),
	"male19": Vector2(.174,-.042),
	"male18": Vector2(.174,-.042),
	"male17": Vector2(.174,-.042),
	"male15": Vector2(.174,-.042),
	"male13": Vector2(.174,-.042),
	"male12": Vector2(.174,-.042),
	"male11": Vector2(.174,-.042),
	"male10": Vector2(.174,-.042),
	"male09": Vector2(.174,-.042),
	"male08": Vector2(.174,-.042),
	"male06": Vector2(.174,-.042),
	"male05": Vector2(.174,-.042),
	"male04": Vector2(.174,-.042),
	"male03": Vector2(.174,-.042),
	"male02": Vector2(.174,-.042),
	"male01": Vector2(.174,-.042),
	"male47": Vector2(.162,-.061),
	"female28": Vector2(.153,.076),
	"female30": Vector2(.153,.076),
	"female31": Vector2(.153,.076),
	"female32": Vector2(.153,.076),
	"female33": Vector2(.153,.076),
	"female34": Vector2(.153,.076),
	"female35": Vector2(.153,.076),
	"female36": Vector2(.153,.076),
	"female37": Vector2(.153,.076),
	"female38": Vector2(.153,.076),
	"female40": Vector2(.153,.076),
	"female41": Vector2(.153,.076),
	"female42": Vector2(.153,.076),
	"female43": Vector2(.153,.076),
	"female45": Vector2(.153,.076),
	"female46": Vector2(.153,.076),
	"female47": Vector2(.153,.076),
	"female48": Vector2(.153,.076),
	"female49": Vector2(.153,.076),
	"female50": Vector2(.153,.076),
	"female27": Vector2(.153,.076),
	"female26": Vector2(.153,.076),
	"female25": Vector2(.153,.076),
	"female24": Vector2(.153,.076),
	"female23": Vector2(.153,.076),
	"female22": Vector2(.153,.076),
	"female21": Vector2(.153,.076),
	"female20": Vector2(.153,.076),
	"female19": Vector2(.153,.076),
	"female18": Vector2(.153,.076),
	"female17": Vector2(.153,.076),
	"female16": Vector2(.153,.076),
	"female15": Vector2(.153,.076),
	"female14": Vector2(.153,.076),
	"female13": Vector2(.153,.076),
	"female12": Vector2(.153,.076),
	"female11": Vector2(.153,.076),
	"female09": Vector2(.153,.076),
	"female05": Vector2(.153,.076),
	"female03": Vector2(.153,.076),
	"female01": Vector2(.153,.076),
	"female10": Vector2(.153,.076),
	"female07": Vector2(.153,.076),
	"female04": Vector2(.153,.076),
	"female02": Vector2(.153,.076),
	"female39": Vector2(.14,.078),
	"female44": Vector2(.153,.076),
	"female29": Vector2(.147,.082),
	"female08": Vector2(.148,.072),
	"null": Vector2(.139,.086),
}
var footprint: Vector2
var posture: Vector4
var rest_shift := Vector3.ZERO
var departure_pose := {}
var departure_hips := Vector3.ZERO
var landing_pose := {}
var landing_hips := Vector3.ZERO
var hand_props: Node3D
var carry: Node3D
const SHARED_ITEMS := ["plasma_carbine","sniper_rifle","gravity_lance","pulse_rifle","arc_caster","flamethrower","combat_shotgun"]
const SWAP_SECONDS := .20
var swap_start := {}
var swap_frame := Basis.IDENTITY
var sleeve_reach := .37
var swap_reach := .37
var swap_time := 0.
var holding := false
var action_visual := false
var arrival := false
var arrival_transform := Transform3D.IDENTITY
var props_were_visible := false
var curl_meshes: Array[MeshInstance3D] = []
var coat_folds: Dictionary[MeshInstance3D, int] = {}
var shoulders := {}
var last_fold := 0.

func bind(actor: Node3D, identity: String) -> bool:
	if not PROFILES.has(identity):
		return false
	var profile: Array = PROFILES[identity]
	posture = POSTURES[identity]
	footprint = FOOTPRINTS[identity]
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
	if rigify:
		catalogue_root = actor.find_child("rig",true,false) as Node3D
		if catalogue_root:
			root_rest = catalogue_root.position
	cover_lead = -1. if identity in ["rook","null","female08"] else 1.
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
	face = Human.dress(model,filename,ShaderMaterial.new(),profile[1],profile[2])
	if skeletons.size() != 1 or not face:
		model.free()
		return false
	blink_index = face.find_blend_shape_by_name("Blink")
	target = skeletons[0]
	fringe = Human.moving_locks(model)
	shoulders = Human.shoulder_panels(model)
	for label: String in labels + ["EyeL","EyeR"]:
		if not label.begins_with("Hand") and target.find_bone(label) < 0:
			model.free()
			return false
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if mesh.name in ["geometry_0","Character","ActualCopperQuiff148"] or mesh.name.begins_with("EquippedPistol_"):
			mesh.hide()
	model.scale = Vector3.ONE * BODY_SCALE
	actor.set_meta("walk_facing_offset",0.0)
	studio_model = model
	source.add_child(model)
	for part: MeshInstance3D in model.find_children("*","MeshInstance3D",true,false):
		var fold := part.find_blend_shape_by_name("CoverFold") if part.get_blend_shape_count() else -1
		if fold >= 0:
			coat_folds[part] = fold
		if part.get_blend_shape_count() and part.find_blend_shape_by_name("Curl") >= 0:
			curl_meshes.append(part)
	if rigify:
		# Keep the original action visibility switches on the rigid props.
		hand_props = Node3D.new()
		hand_props.name = "StudioHandProps"
		source.add_child(hand_props)
		for group in ["drawn_equipment","carbine_equipment","knife_equipment","melee_equipment"]:
			for prop: Node3D in actor.get_meta(group,[]):
				if prop.get_parent() is BoneAttachment3D:
					prop.reparent(hand_props,false)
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

# The battlefield seeks Walk by distance. During stance subtract exactly
# that distance so the planted boot stays still in world space.
func start_walk() -> void:
	stance.departure = 0.
	var pelvis := target.find_bone("Pelvis")
	departure_hips = target.get_bone_pose_position(pelvis)
	for label in ["Pelvis","Spine","Chest","Neck","Head","ArmL","ArmR","ForearmL","ForearmR"]:
		var index := target.find_bone(label)
		departure_pose[index] = target.get_bone_pose_rotation(index)
	landing_pose = departure_pose.duplicate()
	landing_hips = departure_hips
	if stance.crouch > 0.:
		landing_pose.merge(upright,true)
		landing_pose[pelvis] = target.get_bone_rest(pelvis).basis.get_rotation_quaternion()
		landing_hips = target.get_bone_rest(pelvis).origin+rest_shift

func swing_arm(side: String, sign_x: float, phase: float) -> void:
	var swing := sign_x*cos(phase)
	var chest := delta_basis("Chest")
	aim("Arm"+side,Vector3(.123*sign_x,-.176,.003),chest*Vector3(.27*sign_x,-1,-.38*swing-.16),chest)
	# Clear the coat hem on the backswing. Ease the hand back towards
	# the chest as it comes forward, without changing arm length.
	var quilted := face.name in ["NullBody","Female08Body","Female29Body","Female44Body","Female39Body","Female02Body","Female04Body","Female07Body","Female10Body","Female01Body","Female03Body","Female05Body","Female09Body","Female11Body","Female12Body","Female13Body","Female14Body","Female15Body","Female16Body","Female17Body","Female18Body","Female19Body","Female20Body","Female21Body","Female22Body","Female23Body","Female24Body","Female25Body","Female26Body","Female27Body","Female28Body","Female30Body","Female31Body","Female32Body","Female33Body","Female34Body","Female35Body","Female36Body","Female37Body","Female38Body","Female40Body","Female41Body","Female42Body","Female43Body","Female45Body","Female46Body","Female47Body","Female48Body","Female49Body","Female50Body","Male01Body","Male11Body","Male21Body"]
	var lateral := lerpf(.23 if quilted else .18,0. if quilted else -.045,smoothstep(.16,1.,-swing))
	lateral = lerpf(lateral,.115,smoothstep(.55,1.,swing))
	aim("Forearm"+side,Vector3(.118*sign_x,-.104,.163),chest*Vector3(lateral*sign_x,-.82,.4-.48*swing),chest)

func standing_ankle(s: float) -> Vector3:
	return Vector3(footprint.x*s,.071,footprint.y*s)

func plant(side: String, sign_x: float, ankle: Vector3) -> void:
	var hip := target.get_bone_global_pose(target.find_bone("Thigh"+side)).origin
	var thigh := target.get_bone_global_rest(target.find_bone("Thigh"+side)).origin
	var shin := target.get_bone_global_rest(target.find_bone("Shin"+side)).origin
	var foot := target.get_bone_global_rest(target.find_bone("Foot"+side)).origin
	var axis := ankle-hip
	var a := shin.distance_to(thigh)
	var b := foot.distance_to(shin)
	var knee := Legs.knee_at(axis,a,b,sign_x)
	aim("Thigh"+side,shin-thigh,knee,Basis.IDENTITY)
	aim("Shin"+side,foot-shin,axis-knee,Basis.IDENTITY)
	rotate_joint("Foot"+side,stance.foot_frame(sign_x))

func roll_sleeve(lower: Vector3) -> void:
	var arm := target.find_bone("ForearmR")
	var frame := target.get_bone_global_pose(arm).basis * target.get_bone_global_rest(arm).basis.inverse()
	rotate_joint("ForearmR",Basis(lower.normalized(),1.42)*frame)

func cover_pose(t: float, impact: float) -> void:
	# Keep the fitted sleeves in front of the coat while the hips drop.
	var pelvis := target.find_bone("Pelvis")
	var lead := cover_lead
	if not fringe.is_empty():
		Human.sway(fringe,.23+.14*t+.24*impact,.29+.16*t+.17*impact)
	var shift := rest_shift.lerp(Vector3(.064*lead,-.31,-.183),t)
	target.set_bone_pose_position(pelvis,target.get_bone_rest(pelvis).origin+shift)
	var turn := Basis(Vector3.UP,lead*(-.27*t+.24*impact))
	var chest := turn*Basis(Vector3.RIGHT,.095+.51*t-.32*impact)
	rotate_joint("Pelvis",Basis(Vector3.RIGHT,.12*t))
	rotate_joint("Spine",Basis(Vector3.UP,lead*(-.14*t+.12*impact))*Basis(Vector3.RIGHT,.065+.33*t-.19*impact))
	rotate_joint("Chest",chest)
	rotate_joint("Neck",Basis(Vector3.RIGHT,.09+.21*t-.35*impact))
	rotate_joint("Head",Basis(Vector3.UP,.27*impact*lead)*Basis(Vector3.RIGHT,.08+.08*t-.32*impact))
	for side: String in ["L","R"]:
		var s := 1. if side == "L" else -1.
		plant(side,s,standing_ankle(s))
		var elbow := Vector3(.065*s,-.21,.06)
		var wrist := Vector3(-.14*s,.035,.23)
		if s == lead:
			elbow = elbow.lerp(Vector3(.10*s,-.23,-.063),t)
			wrist = wrist.lerp(Vector3(-.08*s,-.118,.22),t)
		else:
			elbow = elbow.lerp(Vector3(.09*s,-.23,.035),t)
			wrist = wrist.lerp(Vector3(-.17*s,.096,.186),t)
		elbow += Vector3(.076*s,.03,.072)*impact
		wrist += Vector3(.04*s,.085,-.012)*impact
		aim("Arm"+side,Vector3(.123*s,-.176,.003),turn*elbow,chest)
		if holding and not action_visual and side == "R":
			wrist = Vector3(.055,.055,.24)
		aim("Forearm"+side,Vector3(.118*s,-.104,.163),turn*wrist,chest)
		if holding and not action_visual and side == "R":
			roll_sleeve(turn*wrist)

func begin_swap(next: Node3D) -> void:
	if not holding or (carry.get_meta("item_id") in SHARED_ITEMS) == (next.get_meta("item_id") in SHARED_ITEMS):
		return
	# Snapshot the displayed pose, including any interrupted blend.
	for label in ["ArmL","ForearmL","ArmR","ForearmR"]:
		var index := target.find_bone(label)
		swap_start[index] = target.get_bone_pose_rotation(index)
	swap_frame = arrival_transform.basis
	swap_reach = sleeve_reach
	swap_time = 0.

func sync_pose(delta := 0.) -> void:
	# Rook's catalogue rig additionally translates the entire skeleton.
	# Only the studio solver should move it during planted actions.
	if catalogue_root and player.assigned_animation in ["Idle","CoverStudy","Walk","Hit"]:
		catalogue_root.position = root_rest
	var entering := player.assigned_animation == "CoverStudy" and stance.previous == "Idle"
	var weight := stance.cover_weight(player,delta)
	if carry:
		carry.visible = not arrival and (action_visual or player.assigned_animation in ["Idle","Walk","CoverStudy","Hit"])
	var was_holding := holding
	holding = (arrival and (carry != null or not get_parent().has_meta("studio_item"))) or (carry != null and carry.visible)
	if not swap_start.is_empty():
		swap_time += delta
		if arrival or action_visual or not holding or swap_time >= SWAP_SECONDS:
			swap_start.clear()
	if holding != was_holding:
		for part in curl_meshes:
			part.set_blend_shape_value(part.find_blend_shape_by_name("Curl"),float(holding))
			part.set_blend_shape_value(part.find_blend_shape_by_name("RelaxR"),float(not holding))
	var fold := 0. if arrival else weight
	if not is_equal_approx(last_fold,fold):
		for part in coat_folds:
			part.set_blend_shape_value(coat_folds[part],fold)
		last_fold = fold
	var impact := Legs.impact(player)
	var blink := smoothstep(.46,.93,impact)
	if player.assigned_animation == "Death":
		blink = smoothstep(.24,.49,player.current_animation_position/player.get_animation("Death").length)
	if blink_index >= 0 and not is_equal_approx(face.get_blend_shape_value(blink_index),blink):
		face.set_blend_shape_value(blink_index,blink)
	if (weight > 0. or player.assigned_animation == "CoverStudy") and not arrival:
		# Keep the actual resting arm and head angles through the transition.
		# The legs stay under the foot solver and never interpolate off the floor.
		if player.assigned_animation == "Idle":
			catalogue_pose(impact)
		if entering or player.assigned_animation == "Idle":
			for label in ["Spine","Chest","Neck","Head","ArmL","ArmR","ForearmL","ForearmR"]:
				var index := target.find_bone(label)
				upright[index] = target.get_bone_pose_rotation(index)
		cover_pose(weight,impact)
		if weight < 1.:
			for index: int in upright:
				var start: Quaternion = upright[index]
				target.set_bone_pose_rotation(index,start.slerp(target.get_bone_pose_rotation(index),weight))
		sync_hand_prop()
		return
	upright.clear()
	catalogue_pose(impact)

func catalogue_pose(impact: float) -> void:
	var pelvis := target.find_bone("Pelvis")
	var offset := point("Pelvis")-source.get_bone_global_rest(joints.Pelvis).origin
	var walking := player.assigned_animation == "Walk"
	var planted := not arrival and player.assigned_animation in ["Idle","Hit"]
	var lean := Basis.IDENTITY
	var phase := 0.0
	if walking:
		phase = TAU*player.current_animation_position/player.get_animation("Walk").length
		offset = Vector3(.022*sin(phase),-.037-.022*cos(2*phase),0)
	elif planted:
		# The donor's stance is much wider on impact than at rest.
		var breath := 0.
		if player.assigned_animation == "Idle":
			var cycle := TAU*player.current_animation_position/player.get_animation("Idle").length
			breath = sin(cycle+posture.z*10.)-sin(posture.z*10.)
		rest_shift = Vector3(posture.x+.003*breath,posture.y-.002*breath,-.24*posture.w)
		offset = rest_shift.lerp(Vector3(-.018*cover_lead,-.04,-.045),impact)*BODY_SCALE
		lean = Basis.from_euler(Vector3(posture.w+.01*breath,posture.z,posture.x*.96)*(1.-impact))
	if not fringe.is_empty():
		Human.sway(fringe,.26+.17*sin(phase-.61)+.055*cos(2*phase) if walking else .23,
				.32+.23*sin(phase-1.11)+.046*cos(2*phase-.6) if walking else .29)
	target.set_bone_pose_position(pelvis,target.get_bone_rest(pelvis).origin+offset/BODY_SCALE)
	for label: String in ["Pelvis","Spine","Chest","Neck","Head"]:
		if planted and label == "Pelvis":
			rotate_joint(label,Basis.IDENTITY)
		else:
			var motion := delta_basis(label)
			if planted:
				# Counterbalance the loaded hip without turning the gaze away.
				var amount := 1. if label == "Chest" else (.63 if label == "Spine" else .28)
				motion = Basis.IDENTITY.slerp(lean,amount)*motion
				if rigify and label in ["Neck","Head"]:
					motion = Basis(Vector3.RIGHT,(-.22 if label == "Head" else -.12)*(1.-impact))*motion
			rotate_joint(label,motion)
	for side: String in ["L","R"]:
		var sign_x := 1.0 if side == "L" else -1.0
		if walking and not rigify and not (holding and side == "R"):
			swing_arm(side,sign_x,phase)
			continue
		var upper := point("Forearm"+side)-point("Arm"+side)
		var lower := point("Hand"+side)-point("Forearm"+side)
		# Scanned agents have a crossed-arm bind correction inside their clips.
		if not rigify:
			var chest := delta_basis("Chest")
			var folded := smoothstep(.08,.22,-sign_x*(chest.inverse()*upper).x)
			upper = upper.lerp(chest*Vector3(.06*sign_x,-.23,.06),folded)
			lower = lower.lerp(chest*Vector3(-.14*sign_x,.035,.23),folded)
		if walking and rigify and not (holding and side == "R"):
			# Preserve Rook's authored swing, opening the elbow by the hem.
			var local := delta_basis("Chest")
			var pass_by := 1.-smoothstep(.42,.91,absf((local.inverse()*lower.normalized()).z))
			lower = lower.normalized()+local*Vector3.RIGHT*.112*sign_x*pass_by
		if holding and not action_visual and side == "R":
			var chest := delta_basis("Chest")
			upper = chest*Vector3(.06*sign_x,-.23,.04)
			lower = chest*Vector3(-.055*sign_x,.055,.24)
		var torso := delta_basis("Chest")
		if planted and not (holding and side == "R"):
			# Let the hand on the weighted side fall past the coat hem.
			# Rook keeps both elbows loose, Oracle keeps one hand up.
			var relaxed := sign_x*posture.x > 0. or rigify
			var arm_rest := 1. if relaxed else (.22 if face.name == "OracleBody" else .64)
			var amount := arm_rest*(1.-impact)
			# Counter the depth change caused by the shoulder turn.
			var shoulder := target.get_bone_global_pose(target.find_bone("Arm"+side)).origin
			var reach := clampf(.031-.58*shoulder.z+.22*posture.w,-.036,.084)
			# Hold Oracle's raised hand just off the raincoat as he breathes.
			if face.name == "OracleBody" and not relaxed:
				upper.z += .018*(1.-impact)
			upper = lean*upper.lerp(Vector3(.085*sign_x,-.23,reach),amount)
			lower = lean*lower.lerp(Vector3(.024*sign_x,-.23,.12+reach),amount)
			torso = lean*torso
		var base := delta_basis("Pelvis")
		aim("Arm"+side,Vector3(.123*sign_x,-.176,.003),upper,torso)
		aim("Forearm"+side,Vector3(.118*sign_x,-.104,.163),lower,torso)
		if holding and not action_visual and side == "R":
			roll_sleeve(lower)
		if walking:
			continue
		if planted:
			plant(side,sign_x,standing_ankle(sign_x))
			continue
		aim("Thigh"+side,Vector3(.074*sign_x,-.433,.032),point("Shin"+side)-point("Thigh"+side),base)
		aim("Shin"+side,Vector3(.061*sign_x,-.377,-.032),point("Foot"+side)-point("Shin"+side),base)
		rotate_joint("Foot"+side,delta_basis("Foot"+side))

	if walking and stance.walk_weight() < 1. and not arrival:
		var mix_weight := stance.walk_weight()
		var ending := stance.remaining < stance.departure
		var hips := landing_hips if ending else departure_hips
		var snapshot := landing_pose if ending else departure_pose
		target.set_bone_pose_position(pelvis,hips.lerp(target.get_bone_pose_position(pelvis),mix_weight))
		for index: int in snapshot:
			var start: Quaternion = snapshot[index]
			target.set_bone_pose_rotation(index,start.slerp(target.get_bone_pose_rotation(index),mix_weight))
	if walking:
		var cycle := float(get_parent().get_meta("walk_cycle_distance",1.0))
		for side in ["L","R"]:
			var s := 1. if side == "L" else -1.
			# Rook's rig is offset from the tile rotation pivot.
			var pivot: Vector3 = get_parent().to_local(target.global_position)/BODY_SCALE
			plant(side,s,stance.first_step(phase,s,cycle/BODY_SCALE,.123,.071,footprint.x,pivot,footprint.y))

	if player.assigned_animation == "Death":
		settle(player.current_animation_position/player.get_animation("Death").length)
		ground_fall()

	sync_hand_prop()

# Solve in studio space after the stance blend so both palms follow the
# same rigid accessory, including on the first and last step.
func pose_arm(side: String, palm: Vector3, pole: Vector3, torso: Basis) -> void:
	var arm := target.find_bone("Arm"+side)
	var elbow := target.find_bone("Forearm"+side)
	var shoulder := target.get_bone_global_pose(arm).origin
	var rest := target.get_bone_global_rest(elbow).origin
	var upper := rest - target.get_bone_global_rest(arm).origin
	var lower := Vector3(.434 if side == "L" else -.434,1.052,.204) - rest
	var ray := palm - shoulder
	var length := clampf(ray.length(),absf(upper.length()-lower.length())+.001,upper.length()+lower.length()-.001)
	var along := (upper.length_squared()-lower.length_squared()+length*length)/(2.*length)
	var axis := ray.normalized()
	var bend := pole.slide(axis).normalized()*sqrt(maxf(0.,upper.length_squared()-along*along))
	var joint := axis*along+bend
	aim("Arm"+side,upper,joint,torso)
	aim("Forearm"+side,lower,axis*length-joint,torso)
	if side == "R":
		roll_sleeve(axis*length-joint)

func shared_pose() -> Basis:
	var left := target.get_bone_global_pose(target.find_bone("ArmL")).origin
	var right := target.get_bone_global_pose(target.find_bone("ArmR")).origin
	var torso := Basis(Vector3.UP,atan2(right.z-left.z,left.x-right.x))
	var frame := torso*Basis(Vector3.UP,1.12)*Basis(Vector3.RIGHT,.16)
	var palm := (left+right)*.5+torso*Vector3(-.095,-.214,.245)
	if player.assigned_animation == "Walk":
		var phase := TAU*player.current_animation_position/player.get_animation("Walk").length
		palm += torso*Vector3(.012*sin(phase),.009*sin(2.*phase),.012*sin(phase))
	pose_arm("R",palm,torso*Vector3(-.65,-1.,0.),torso)
	pose_arm("L",palm+frame.z*.225/BODY_SCALE,torso*Vector3(.65,-1.,0.),torso)
	return frame

func sync_hand_prop() -> void:
	sleeve_reach = .37
	if hand_props or holding:
		var frame := source.get_bone_global_pose(joints.HandR).basis.orthonormalized()
		if holding and not action_visual:
			frame = Basis(Vector3.RIGHT,.08)
			if carry and carry.get_meta("item_id") in SHARED_ITEMS:
				frame = shared_pose()
				sleeve_reach = .84
			if not swap_start.is_empty():
				var weight := smoothstep(0.,SWAP_SECONDS,swap_time)
				for index: int in swap_start:
					var start: Quaternion = swap_start[index]
					target.set_bone_pose_rotation(index,start.slerp(target.get_bone_pose_rotation(index),weight))
				frame = swap_frame.slerp(frame,weight)
				sleeve_reach = lerpf(swap_reach,sleeve_reach,weight)
		var arm := target.find_bone("ForearmR")
		var deformation := target.get_bone_global_pose(arm)*target.get_bone_global_rest(arm).affine_inverse()
		var palm := deformation * Vector3(-.434,1.052,.204)
		arrival_transform = Transform3D(frame,palm*BODY_SCALE)
		if carry and carry.visible:
			carry.transform = arrival_transform
		if hand_props:
			hand_props.transform = arrival_transform
	# Both elbows stay forward. Leave room for the cloth to flex in stride.
	Human.gather_shoulders(target,shoulders,sleeve_reach)

func settle(phase: float) -> void:
	# Retain the donor fall, then let the shoulders and hands come to rest.
	var t := smoothstep(.28,.65,phase)
	var pelvis := target.find_bone("Pelvis")
	if t <= 0.:
		return
	var original: Array[Quaternion] = []
	if t < 1.:
		for index in target.get_bone_count():
			original.append(target.get_bone_pose_rotation(index))
	var point_now := target.get_bone_pose_position(pelvis)
	var rest_height := .143 if not rigify else .088
	point_now.y = lerpf(point_now.y,rest_height,t)
	target.set_bone_pose_position(pelvis,point_now)
	var back := Basis(Vector3.RIGHT,-PI*.5)
	rotate_joint("Pelvis",back)
	var slope := -.064 if face.name == "LongshotBody" else (.03 if face.name == "OracleBody" else .0)
	for label in ["Spine","Chest"]:
		rotate_joint(label,back*Basis(Vector3.RIGHT,slope))
	rotate_joint("Neck",back*Basis(Vector3.RIGHT,-.24 if slope < 0. else -.51))
	rotate_joint("Head",back*Basis(Vector3.RIGHT,-.35)*Basis(Vector3.UP,.52*cover_lead))
	for side in ["L","R"]:
		var s := 1. if side == "L" else -1.
		var spread := .13 if s == cover_lead else .065
		aim("Arm"+side,Vector3(.123*s,-.176,.003),Vector3(spread*s,-.067-.425*slope,.18),back)
		aim("Forearm"+side,Vector3(.118*s,-.104,.163),Vector3(.04*s,-.005,.22),back)
		var bend := .13 if s == cover_lead else .045
		aim("Thigh"+side,Vector3(.074*s,-.433,.032),Vector3(.102*s,bend,.41),back)
		aim("Shin"+side,Vector3(.061*s,-.377,-.032),Vector3(.05*s,-bend-.073,.36),back)
		rotate_joint("Foot"+side,back*Basis(Vector3.UP,.38*s))
	for index in original.size():
		var from: Quaternion = original[index]
		target.set_bone_pose_rotation(index,from.slerp(target.get_bone_pose_rotation(index),t))

func ground_fall() -> void:
	# Plant the shoes after blending. As the legs lift, support the back of
	# the padded coat instead. All sample points are in studio bind space.
	var pelvis := target.find_bone("Pelvis")
	var back := target.get_bone_global_pose(pelvis)*target.get_bone_global_rest(pelvis).affine_inverse()
	var padding := .132 if rigify else (.118 if face.name == "LongshotBody" else .127)
	var lowest := (back*Vector3(0,.82,-padding)).y
	for side in ["L","R"]:
		var index := target.find_bone("Foot"+side)
		var shoe := target.get_bone_global_pose(index)*target.get_bone_global_rest(index).affine_inverse()
		var x := .223 if side == "L" else -.223
		for edge in [-.029,.029]:
			for depth in [-.063,.202]:
				lowest = minf(lowest,(shoe*Vector3(x+edge,.00076,depth)).y)
	var p := target.get_bone_pose_position(pelvis)
	p.y -= get_parent().to_local(target.to_global(Vector3.UP*lowest)).y/BODY_SCALE
	target.set_bone_pose_position(pelvis,p)

func set_arrival(enabled: bool) -> void:
	if arrival == enabled:
		return
	arrival = enabled
	if hand_props:
		if enabled:
			props_were_visible = hand_props.visible
			hand_props.hide()
		else:
			hand_props.visible = props_were_visible
	sync_pose()

func _process(delta: float) -> void:
	sync_pose(delta)
