extends SkeletonModifier3D

const STORY_MODEL_KEYS := [
	"arcade_tripo_agent_female_06",
	"arcade_tripo_agent_male_14",
	"arcade_tripo_agent_male_16",
	"arcade_tripo_agent_male_49",
]
const MUZZLES := {
	"pulse_rifle": Vector3(0, 0.064, 0.475),
	"plasma_carbine": Vector3(0, 0.065, 0.426),
}

var actor: Node3D
var player: AnimationPlayer
var primary_prop: Node3D
var right_hand := -1
var left_hand := -1
var thumb_bone := -1
var index_bone := -1
var chest_bone := -1
var muzzle := Vector3.ZERO
var melee_weapon := false
var index_knuckle := -1
var pinky_knuckle := -1
var holstered_pistol: Node3D
var drawn_pistol: Node3D
var sidearm_action := ""
var use_sidearm := false


static func install(model: Node3D, visual_key: String, loadout: Dictionary, light_layer: int) -> void:
	if visual_key not in STORY_MODEL_KEYS:
		return
	var item := str(loadout.get("primary_visual", ""))
	var secondary := str(loadout.get("sidearm_visual", ""))
	var animation := model.get_meta("animation_player", null) as AnimationPlayer
	for skeleton: Skeleton3D in model.find_children("*", "Skeleton3D", true, false):
		var right := _find_bone(skeleton, "RightHand")
		var left := _find_bone(skeleton, "LeftHand")
		if right < 0 or left < 0:
			continue
		var holstered: Node3D
		if secondary == "shock_pistol" and secondary != item:
			holstered = _install_holster(model, skeleton, light_layer)
		var is_blade := item == "monoblade"
		var action := &"Melee" if is_blade else &"Shoot"
		if (not is_blade and not MUZZLES.has(item)) or animation == null or not animation.has_animation(action):
			return
		var hold := new()
		hold.actor = model
		hold.player = animation
		hold.right_hand = right
		hold.left_hand = left
		hold.thumb_bone = _find_bone(skeleton, "RightHandThumb4")
		hold.index_bone = _find_bone(skeleton, "RightHandIndex4")
		hold.chest_bone = _find_bone(skeleton, "Spine2")
		hold.melee_weapon = is_blade
		hold.muzzle = MUZZLES.get(item, Vector3.ZERO)
		if is_blade:
			hold.index_knuckle = _find_bone(skeleton, "RightHandIndex1")
			hold.pinky_knuckle = _find_bone(skeleton, "RightHandPinky1")
			if hold.index_knuckle < 0 or hold.pinky_knuckle < 0:
				hold.free()
				return
		hold.primary_prop = preload("res://scripts/studio_arrival_prop.gd").build(item)
		hold.primary_prop.name = "TripoMonoblade" if is_blade else "TripoRifle"
		if is_blade:
			hold.primary_prop.get_node("ArcShell").rotation = Vector3.ZERO
		hold.primary_prop.hide()
		for mesh: MeshInstance3D in hold.primary_prop.find_children("*", "MeshInstance3D", true, false):
			mesh.layers |= light_layer
		model.add_child(hold.primary_prop)
		hold.holstered_pistol = holstered
		hold.sidearm_action = str(loadout.get("sidearm_action", ""))
		if holstered != null and not hold.sidearm_action.is_empty():
			hold.drawn_pistol = holstered.duplicate() as Node3D
			hold.drawn_pistol.name = "TripoDrawnPistol"
			hold.drawn_pistol.hide()
			model.add_child(hold.drawn_pistol)
		skeleton.add_child(hold)
		model.set_meta("tripo_weapon_hold", hold)
		if not is_blade:
			model.set_meta("tripo_rifle_hold", hold)
		return


static func _install_holster(model: Node3D, skeleton: Skeleton3D, light_layer: int) -> Node3D:
	var thigh := _find_bone(skeleton, "RightUpLeg")
	if thigh < 0:
		return null
	var holster := BoneAttachment3D.new()
	holster.name = "TripoSidearmHolster"
	holster.bone_idx = thigh
	skeleton.add_child(holster)
	var pistol := preload("res://scripts/studio_arrival_prop.gd").build("shock_pistol")
	pistol.name = "TripoSidearm"
	holster.add_child(pistol)
	var rest := skeleton.get_bone_global_rest(thigh)
	var actor_to_skeleton := skeleton.global_transform.affine_inverse() * model.global_transform
	var outward := (actor_to_skeleton.basis * Vector3.BACK).normalized()
	var up := (actor_to_skeleton.basis * Vector3.UP).normalized()
	var forward := (actor_to_skeleton.basis * Vector3.RIGHT).normalized()
	var scale := (actor_to_skeleton.basis * Vector3.UP).length()
	var offset := (outward * 0.095 - up * 0.16 - forward * 0.025) * scale
	pistol.transform = rest.affine_inverse() * Transform3D(Basis(forward, outward, -up).scaled(Vector3.ONE * scale), rest.origin + offset)
	for mesh: MeshInstance3D in pistol.find_children("*", "MeshInstance3D", true, false):
		mesh.layers |= light_layer
	return pistol


static func _find_bone(skeleton: Skeleton3D, suffix: String) -> int:
	for index in skeleton.get_bone_count():
		if str(skeleton.get_bone_name(index)).ends_with(suffix):
			return index
	return -1


func select_action(action_name: String) -> void:
	use_sidearm = drawn_pistol != null and action_name == sidearm_action


func has_muzzle() -> bool:
	return use_sidearm or not melee_weapon


func _process_modification() -> void:
	var skeleton := get_skeleton()
	var action := &"Melee" if melee_weapon else &"Shoot"
	var pistol_firing := use_sidearm and player.assigned_animation == &"Shoot"
	if drawn_pistol != null:
		drawn_pistol.visible = pistol_firing
		holstered_pistol.visible = not pistol_firing
		if pistol_firing:
			drawn_pistol.global_transform = _pistol_frame(skeleton)
	var wielding := player.assigned_animation == action and not pistol_firing
	primary_prop.visible = wielding or chest_bone >= 0
	if not wielding:
		if primary_prop.visible:
			primary_prop.global_transform = _stowed_frame(skeleton)
		return
	if melee_weapon:
		primary_prop.global_transform = _blade_frame(skeleton)
		return
	var weight := _grip_weight()
	var forward := _forward()
	var right_wrist := skeleton.to_global(skeleton.get_bone_global_pose(right_hand).origin)
	var left_wrist := skeleton.to_global(skeleton.get_bone_global_pose(left_hand).origin)
	_reach(skeleton, right_hand, skeleton.to_local(right_wrist - forward * 0.24 * weight))
	right_wrist = skeleton.to_global(skeleton.get_bone_global_pose(right_hand).origin)
	var support := left_wrist.lerp(right_wrist + forward * 0.225, weight)
	_reach(skeleton, left_hand, skeleton.to_local(support))
	primary_prop.global_transform = _rifle_frame(right_wrist, forward)
	_align_trigger_hand(skeleton, right_hand, primary_prop, weight)


func _blade_frame(skeleton: Skeleton3D) -> Transform3D:
	var wrist := skeleton.to_global(skeleton.get_bone_global_pose(right_hand).origin)
	var index := skeleton.to_global(skeleton.get_bone_global_pose(index_knuckle).origin)
	var pinky := skeleton.to_global(skeleton.get_bone_global_pose(pinky_knuckle).origin)
	var knuckles := (index + pinky) * 0.5
	var blade_axis := (index - pinky).normalized()
	var depth := (knuckles - wrist).slide(blade_axis).normalized()
	var across := depth.cross(blade_axis)
	return Transform3D(Basis(depth, -across, blade_axis), wrist.lerp(knuckles, 0.65))


func _stowed_frame(skeleton: Skeleton3D) -> Transform3D:
	var chest_pose := skeleton.get_bone_global_pose(chest_bone)
	var chest_rest := skeleton.get_bone_global_rest(chest_bone)
	var model_basis := skeleton.global_basis.orthonormalized()
	var chest_rotation := chest_pose.basis.orthonormalized() * chest_rest.basis.orthonormalized().inverse()
	var motion := model_basis * chest_rotation * model_basis.inverse()
	var forward := _forward()
	var side := Vector3.UP.cross(forward).normalized()
	var barrel := motion * (side * 0.6 - Vector3.UP * 0.8)
	var back := motion * -forward
	var crosswise := back.cross(barrel).normalized()
	var basis := Basis(crosswise, barrel.cross(crosswise), barrel)
	var offset := motion * (-forward * 0.185 + Vector3.UP * 0.08 - side * 0.075)
	return Transform3D(basis, skeleton.to_global(chest_pose.origin) + offset)


func _pistol_frame(skeleton: Skeleton3D) -> Transform3D:
	var hand := skeleton.to_global(skeleton.get_bone_global_pose(right_hand).origin)
	return _rifle_frame(hand, _forward())


func muzzle_at_current_pose() -> Vector3:
	var skeleton := get_skeleton()
	if use_sidearm:
		return _pistol_frame(skeleton) * Vector3(0, 0.075, 0.182)
	var forward := _forward()
	var hand := skeleton.get_bone_global_pose(right_hand).origin
	var forearm := skeleton.get_bone_parent(right_hand)
	var elbow := skeleton.get_bone_global_pose(forearm).origin
	var shoulder := skeleton.get_bone_global_pose(skeleton.get_bone_parent(forearm)).origin
	var target := skeleton.to_local(skeleton.to_global(hand) - forward * 0.24 * _grip_weight())
	var wrist := _reachable_wrist(shoulder, elbow, hand, target)
	return _rifle_frame(skeleton.to_global(wrist), forward) * muzzle


func _grip_weight() -> float:
	var phase := player.current_animation_position / player.current_animation_length
	return smoothstep(0.0, 0.20, phase) * (1.0 - smoothstep(0.80, 1.0, phase))


func _forward() -> Vector3:
	var heading := actor.rotation.y - float(actor.get_meta("facing_offset", 0.0))
	return Vector3(sin(heading), 0.0, cos(heading))


func _rifle_frame(wrist: Vector3, forward: Vector3) -> Transform3D:
	var sideways := Vector3.UP.cross(forward).normalized()
	return Transform3D(Basis(sideways, forward.cross(sideways), forward), wrist + Vector3.UP * 0.035)


func _reachable_wrist(shoulder: Vector3, elbow: Vector3, hand: Vector3, target: Vector3) -> Vector3:
	var a := shoulder.distance_to(elbow)
	var b := elbow.distance_to(hand)
	var ray := target - shoulder
	return shoulder + ray.normalized() * clampf(ray.length(), absf(a - b) + 0.0001, a + b - 0.0001)


func _reach(skeleton: Skeleton3D, wrist: int, target: Vector3) -> void:
	var forearm := skeleton.get_bone_parent(wrist)
	var upper := skeleton.get_bone_parent(forearm)
	var shoulder := skeleton.get_bone_global_pose(upper).origin
	var elbow := skeleton.get_bone_global_pose(forearm).origin
	var hand := skeleton.get_bone_global_pose(wrist).origin
	var a := shoulder.distance_to(elbow)
	var b := elbow.distance_to(hand)
	var direction := (target - shoulder).normalized()
	var wrist_position := _reachable_wrist(shoulder, elbow, hand, target)
	var reach := shoulder.distance_to(wrist_position)
	var along := (a*a - b*b + reach*reach) / (2.0 * reach)
	var pole := (elbow - shoulder).slide(direction).normalized()
	var desired_elbow := shoulder + direction * along + pole * sqrt(maxf(0.0, a*a - along*along))
	_rotate_bone(skeleton, upper, elbow - shoulder, desired_elbow - shoulder)
	elbow = skeleton.get_bone_global_pose(forearm).origin
	hand = skeleton.get_bone_global_pose(wrist).origin
	_rotate_bone(skeleton, forearm, hand - elbow, wrist_position - elbow)

func _rotate_bone(skeleton: Skeleton3D, bone: int, source: Vector3, destination: Vector3) -> void:
	var pose := skeleton.get_bone_global_pose(bone)
	var parent := skeleton.get_bone_global_pose(skeleton.get_bone_parent(bone))
	var turn := Quaternion(source.normalized(), destination.normalized())
	skeleton.set_bone_pose_rotation(bone, (parent.basis.inverse() * Basis(turn) * pose.basis).orthonormalized().get_rotation_quaternion())
	skeleton.force_update_all_bone_transforms()


func _align_trigger_hand(skeleton: Skeleton3D, wrist: int, prop: Node3D, weight: float) -> void:
	var thumb := thumb_bone
	var index := index_bone
	if thumb < 0 or index < 0:
		return
	var palm := skeleton.get_bone_global_pose(wrist)
	var index_ray := skeleton.get_bone_global_pose(index).origin - palm.origin
	var thumb_ray := skeleton.get_bone_global_pose(thumb).origin - palm.origin
	var target_index := skeleton.to_local(prop.to_global(Vector3(0.018, 0.015, 0.045))) - palm.origin
	var target_thumb := skeleton.to_local(prop.to_global(Vector3(-0.02, -0.024, -0.018))) - palm.origin
	var first := Quaternion(index_ray.normalized(), target_index.normalized())
	var axis := target_index.normalized()
	var turned := (first * thumb_ray).slide(axis).normalized()
	var goal := target_thumb.slide(axis).normalized()
	var roll := turned.signed_angle_to(goal, axis)
	var desired := Basis(Quaternion(axis, roll) * first) * palm.basis
	var parent := skeleton.get_bone_global_pose(skeleton.get_bone_parent(wrist))
	var rotation := (parent.basis.inverse() * desired).orthonormalized().get_rotation_quaternion()
	skeleton.set_bone_pose_rotation(wrist, skeleton.get_bone_pose_rotation(wrist).slerp(rotation, weight))
	skeleton.force_update_all_bone_transforms()
