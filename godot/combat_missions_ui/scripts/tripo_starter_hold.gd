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

var support := Vector3.ZERO
var pistol_tip := Vector3.ZERO
var holster_bone := -1
var chest_holster := false
var primary_in_hand := false
var sidearm_in_hand := false

static func install_starter(model: Node3D, key: String, loadout: Dictionary, directory: String, layer: int) -> void:
	if not key.begins_with("arcade_tripo_agent_") or model.has_meta("tripo_weapon_hold"):
		return
	if not model.find_children("Equipment*", "Node3D", true, false).is_empty():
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
		hold.sidearm_action = str(loadout.get("sidearm_action", ""))
		hold.primary_prop = primary
		hold.drawn_pistol = secondary
		hold.support = primary.get_meta("support")
		hold.muzzle = primary.get_meta("tip")
		hold.pistol_tip = secondary.get_meta("tip")
		model.add_child(primary)
		model.add_child(secondary)
		rig.add_child(hold)
		model.set_meta("tripo_weapon_hold", hold)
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
		drawn_pistol.global_transform = _blade_frame(rig)
	elif drawn_pistol.visible:
		drawn_pistol.global_transform = _holstered_frame(rig)
	if primary_in_hand:
		primary_prop.global_transform = _blade_frame(rig) if melee_weapon else _long_gun_frame(rig, true)
	elif primary_prop.visible:
		var frame := _stowed_frame(rig)
		frame.origin -= _forward() * 0.06
		primary_prop.global_transform = frame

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
	if use_sidearm:
		return _blade_frame(get_skeleton()) * pistol_tip
	return _long_gun_frame(get_skeleton(), false) * muzzle

func _long_gun_frame(rig: Skeleton3D, apply_pose: bool) -> Transform3D:
	var forward := _forward()
	var basis := Basis(Vector3.UP.cross(forward), Vector3.UP, forward)
	var wrist := rig.to_global(rig.get_bone_global_pose(right_hand).origin)
	var palm := _blade_frame(rig).origin - wrist
	var offset := rig.to_local(wrist + palm + basis * support) - rig.to_local(wrist)
	var target := rig.to_local(wrist - forward * 0.22 - Vector3.UP * 0.10)
	for iteration in 24:
		target = _project_arm(rig, left_hand, target + offset) - offset
		target = _project_arm(rig, right_hand, target)
	if apply_pose:
		_reach(rig, right_hand, target)
		target = rig.get_bone_global_pose(right_hand).origin
		_reach(rig, left_hand, target + offset)
	return Transform3D(basis, rig.to_global(target) + palm)

func _project_arm(rig: Skeleton3D, wrist: int, target: Vector3) -> Vector3:
	var elbow := rig.get_bone_parent(wrist)
	var shoulder := rig.get_bone_parent(elbow)
	var upper := rig.get_bone_global_pose(shoulder).origin
	var joint := rig.get_bone_global_pose(elbow).origin
	var hand := rig.get_bone_global_pose(wrist).origin
	var radius := (upper.distance_to(joint) + joint.distance_to(hand)) * 0.97
	return upper + (target - upper).limit_length(radius)
