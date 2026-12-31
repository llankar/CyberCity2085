extends "res://scripts/tripo_rifle_hold.gd"

# Source-space grip, muzzle and support points for the normalized Tripo exports.
const ITEMS := {
	"katana": [1.02, Vector3(0.31, 0.24, 0), Vector3.ZERO, Vector3.ZERO],
	"sniper_rifle": [1.18, Vector3(0.23, 0.12, 0), Vector3(-0.5, 0.17, 0), Vector3(-0.12, 0.16, 0)],
	"arc_caster": [0.68, Vector3(0.27, 0.21, 0), Vector3(-0.5, 0.33, 0), Vector3(-0.15, 0.20, 0)],
	"heavy_pistol": [0.28, Vector3(0.37, 0.27, 0), Vector3(-0.5, 0.55, 0), Vector3.ZERO],
	"shock_pistol": [0.26, Vector3(0.36, 0.26, 0), Vector3(-0.5, 0.55, 0), Vector3.ZERO],
}

const CHEST_HOLSTER_MODELS := [
	"arcade_tripo_agent_diverse_05_psi_doctor",
	"arcade_tripo_agent_diverse_16_heavy_breacher",
]

var grip_fingers: Array[int] = []
var support := Vector3.ZERO
var pistol_tip := Vector3.ZERO
var holster_bone := -1
var chest_holster := false
var primary_in_hand := false
var sidearm_in_hand := false

static func install_starter(model: Node3D, key: String, loadout: Dictionary, directory: String, layer: int) -> void:
	if not key.begins_with("arcade_tripo_agent_") or model.has_meta("tripo_weapon_hold"):
		return
	var main := str(loadout.get("primary_visual", ""))
	var backup := str(loadout.get("sidearm_visual", ""))
	if main not in ["katana", "sniper_rifle", "arc_caster"] or backup not in ["heavy_pistol", "shock_pistol"]:
		return
	var animation := model.get_meta("animation_player", null) as AnimationPlayer
	if animation == null or not animation.has_animation(&"Shoot") or not animation.has_animation(&"Melee"):
		return
	for rig: Skeleton3D in model.find_children("*", "Skeleton3D", true, false):
		var right := _find_bone(rig, "RightHand")
		var left := _find_bone(rig, "LeftHand")
		var index := _find_bone(rig, "RightHandIndex1")
		var pinky := _find_bone(rig, "RightHandPinky1")
		if mini(mini(right, left), mini(index, pinky)) < 0:
			continue
		var primary := _load_prop(directory, main, layer)
		var secondary := _load_prop(directory, backup, layer)
		if primary == null or secondary == null:
			if primary != null:
				primary.free()
			if secondary != null:
				secondary.free()
			return
		var hold := new()
		hold.actor = model
		hold.player = animation
		hold.right_hand = right
		hold.left_hand = left
		hold.index_knuckle = index
		hold.pinky_knuckle = pinky
		hold.chest_bone = _find_bone(rig, "Spine2")
		hold.chest_holster = key in CHEST_HOLSTER_MODELS and hold.chest_bone >= 0
		hold.holster_bone = hold.chest_bone if hold.chest_holster else _find_bone(rig, "RightUpLeg")
		hold.melee_weapon = main == "katana"
		if hold.melee_weapon:
			for digit in ["Thumb", "Index", "Middle", "Ring", "Pinky"]:
				for segment in [1, 2, 3]:
					var finger := _find_bone(rig, "RightHand%s%d" % [digit, segment])
					if finger >= 0:
						hold.grip_fingers.append(finger)
		hold.sidearm_action = str(loadout.get("sidearm_action", ""))
		hold.primary_prop = primary
		hold.drawn_pistol = secondary
		hold.support = primary.get_meta("support")
		if key == "arcade_tripo_agent_male_49" and main == "sniper_rifle":
			hold.support.y -= 0.035
		hold.muzzle = primary.get_meta("tip")
		hold.pistol_tip = secondary.get_meta("tip")
		model.add_child(primary)
		model.add_child(secondary)
		rig.add_child(hold)
		model.set_meta("tripo_weapon_hold", hold)
		for slot in ["drawn_equipment", "holstered_equipment", "melee_equipment"]:
			for prop: Node3D in model.get_meta(slot, []):
				prop.hide()
			model.set_meta(slot, [])
		return

static func _load_prop(directory: String, item: String, layer: int) -> Node3D:
	var path := directory.path_join(item + ".glb")
	if not FileAccess.file_exists(path):
		return null
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK:
		return null
	var mesh := document.generate_scene(state) as Node3D
	if mesh == null:
		return null
	var mount := Node3D.new()
	mount.name = "TripoStarter_" + item
	var profile: Array = ITEMS[item]
	var basis := Basis(Vector3.FORWARD, Vector3.UP, Vector3.RIGHT).scaled(Vector3.ONE * float(profile[0]))
	var grip: Vector3 = profile[1]
	mesh.transform = Transform3D(basis, -(basis * grip))
	mount.add_child(mesh)
	for part: MeshInstance3D in mesh.find_children("*", "MeshInstance3D", true, false):
		part.layers |= layer
	mount.set_meta("tip", mesh.transform * profile[2])
	mount.set_meta("support", mesh.transform * profile[3])
	mount.hide()
	return mount

func _process_modification() -> void:
	var rig := get_skeleton()
	var shooting := player.assigned_animation in [&"Shoot", &"ShootClose"]
	sidearm_in_hand = shooting and use_sidearm
	primary_in_hand = (player.assigned_animation == &"Melee" if melee_weapon else shooting and not use_sidearm)
	drawn_pistol.visible = sidearm_in_hand or holster_bone >= 0
	primary_prop.visible = primary_in_hand or chest_bone >= 0
	if sidearm_in_hand:
		drawn_pistol.global_transform = _draw_frame(rig, true, true)
	elif drawn_pistol.visible:
		drawn_pistol.global_transform = _holstered_frame(rig)
	if primary_in_hand:
		primary_prop.global_transform = _draw_frame(rig, false, true)
	elif primary_prop.visible:
		primary_prop.global_transform = _back_frame(rig)

func _back_frame(rig: Skeleton3D) -> Transform3D:
	var frame := _stowed_frame(rig)
	frame.origin -= _forward() * 0.06
	return frame

func _draw_frame(rig: Skeleton3D, sidearm: bool, apply_pose: bool) -> Transform3D:
	var blade := _blade_frame(rig)
	var two_handed := not sidearm and not melee_weapon
	var ready := _long_gun_frame(rig) if two_handed else blade
	if sidearm:
		var forward := _forward()
		ready.basis = Basis(Vector3.UP.cross(forward), Vector3.UP, forward)
	var carried := ready
	if sidearm and holster_bone >= 0:
		carried = _holstered_frame(rig)
	elif not sidearm and chest_bone >= 0:
		carried = _back_frame(rig)
	var length := player.current_animation_length
	var elapsed := player.current_animation_position
	var draw_time := minf(0.12, length * 0.24)
	var stow_time := minf(0.16, length * 0.24)
	var grip_weight := smoothstep(0.0, draw_time, elapsed) * (1.0 - smoothstep(length - stow_time, length, elapsed))
	var frame := carried.interpolate_with(ready, grip_weight)
	# Guide the grip around the actor's flank during the transfer.
	var flank := _forward().cross(Vector3.UP)
	var transfer_offset := flank * 0.32
	if sidearm:
		transfer_offset = flank * 0.07 + Vector3.UP * 0.10
	frame.origin += transfer_offset * sin(PI * grip_weight)
	if not apply_pose:
		return frame
	if grip_weight < 1.0 or two_handed:
		var wrist := rig.get_bone_global_pose(right_hand).origin
		var palm_offset := rig.to_local(blade.origin) - wrist
		_reach(rig, right_hand, rig.to_local(frame.origin) - palm_offset)
		var moved_wrist := rig.get_bone_global_pose(right_hand).origin
		var moved_palm := rig.to_local(_blade_frame(rig).origin) - moved_wrist
		_rotate_bone(rig, right_hand, moved_palm, palm_offset)
	if two_handed:
		var left := rig.to_global(rig.get_bone_global_pose(left_hand).origin)
		_reach(rig, left_hand, rig.to_local(left.lerp(frame * support, grip_weight)))
	if melee_weapon and not sidearm and grip_weight > 0.0:
		# Ease the authored finger overcurl while the katana is in the hand.
		for finger in grip_fingers:
			var rest := rig.get_bone_rest(finger).basis.orthonormalized().get_rotation_quaternion()
			var pose := rig.get_bone_pose_rotation(finger)
			rig.set_bone_pose_rotation(finger, pose.slerp(rest, grip_weight * 0.55))
	return frame

func _holstered_frame(rig: Skeleton3D) -> Transform3D:
	var rest := rig.get_bone_global_rest(holster_bone).basis.orthonormalized()
	var pose := rig.get_bone_global_pose(holster_bone)
	var world := rig.global_basis.orthonormalized()
	var motion := world * pose.basis.orthonormalized() * rest.inverse() * world.inverse()
	var forward := _forward()
	var outward := forward.cross(Vector3.UP)
	var basis := Basis(forward, outward, -Vector3.UP)
	var offset := outward * 0.085 - Vector3.UP * 0.13
	if chest_holster:
		offset = outward * 0.105 + forward * 0.135 - Vector3.UP * 0.08
	return Transform3D(motion * basis, rig.to_global(pose.origin) + motion * offset)

func muzzle_at_current_pose() -> Vector3:
	return _draw_frame(get_skeleton(), use_sidearm, false) * (pistol_tip if use_sidearm else muzzle)

func _long_gun_frame(rig: Skeleton3D) -> Transform3D:
	var forward := _forward()
	var basis := Basis(Vector3.UP.cross(forward), Vector3.UP, forward)
	var wrist := rig.to_global(rig.get_bone_global_pose(right_hand).origin)
	var palm := _blade_frame(rig).origin - wrist
	var offset := rig.to_local(wrist + palm + basis * support) - rig.to_local(wrist)
	var target := rig.to_local(wrist - forward * 0.22 - Vector3.UP * 0.10)
	for iteration in 24:
		target = _project_arm(rig, left_hand, target + offset) - offset
		target = _project_arm(rig, right_hand, target)
	return Transform3D(basis, rig.to_global(target) + palm)

func _project_arm(rig: Skeleton3D, wrist: int, target: Vector3) -> Vector3:
	var elbow := rig.get_bone_parent(wrist)
	var shoulder := rig.get_bone_parent(elbow)
	var upper := rig.get_bone_global_pose(shoulder).origin
	var joint := rig.get_bone_global_pose(elbow).origin
	var hand := rig.get_bone_global_pose(wrist).origin
	var radius := (upper.distance_to(joint) + joint.distance_to(hand)) * 0.97
	return upper + (target - upper).limit_length(radius)
