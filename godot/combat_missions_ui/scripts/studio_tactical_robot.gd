extends Node
## Rigid armour follows the mechanical catalogue rig without skin stretching.
const Legs = preload("res://scripts/studio_stride.gd")
const Studio = preload("res://scripts/wraith_studio.gd")
const SHARED_ITEMS = preload("res://scripts/studio_arrival_prop.gd").SHARED_ITEMS
const SCALE := 1.25
const GRIP_REACH := .452
var player: AnimationPlayer
var studio_model: Node3D
var source: Skeleton3D
var carry: Node3D
var holding := false
var action_visual := false
var arrival := false
var arrival_transform := Transform3D.IDENTITY
var parts := {}
var joints := {}
var hinges := {}
var stance := Legs.new()
var rest_phase := 0.
var upright := {}
var departure_pose := {}
var landing_pose := {}
var back_support := {}

func floor_lift(pivot: Node3D) -> float:
	# Only rigid, rear-facing plates can touch the ground in this clip.
	# Cache their vertices on first use and project onto local vertical.
	if not back_support.has(pivot):
		var points := PackedVector3Array()
		for panel: MeshInstance3D in pivot.find_children("*","MeshInstance3D",false,false):
			if panel.name.begins_with("Lumbar") or panel.name.begins_with("Sacral") or panel.name.begins_with("Dorsal") or panel.name.begins_with("Scapula"):
				points.append_array(panel.transform * panel.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX])
		back_support[pivot] = points
	var vertical := pivot.transform.basis.transposed()*Vector3.UP
	var bottom := 0.
	for p: Vector3 in back_support[pivot]:
		bottom = minf(bottom,vertical.dot(p))
	return -bottom-pivot.position.y

func start_walk() -> void:
	stance.departure = 0.
	for key in ["Pelvis","Chassis","Helmet","ArmL","ArmR","ForearmL","ForearmR"]:
		departure_pose[key] = parts[key].transform
	landing_pose = departure_pose.duplicate()
	if stance.crouch > 0.:
		landing_pose.merge(upright,true)
		landing_pose.Pelvis = Transform3D(Basis.IDENTITY,Vector3(0,.8,0))

func remember_upper_body() -> void:
	for key in ["Chassis","Helmet","ArmL","ArmR","ForearmL","ForearmR"]:
		upright[key] = parts[key].transform

const MODELS := {"wraith-7":"wraith","robot01":"robot01","robot02":"robot02",
	"robot03":"robot03","robot04":"robot04","robot05":"robot05",
	"robot06":"robot06","robot07":"robot07","robot08":"robot08","robot09":"robot09",
	"robot10":"robot10","robot11":"robot11","robot12":"robot12","robot13":"robot13",
	"robot14":"robot14","robot15":"robot15","robot16":"robot16",
	"robot17":"robot17","robot18":"robot18","robot19":"robot19"}

func bind(actor: Node3D, profile := "wraith-7") -> bool:
	if actor.get_meta("catalogue_model_key","") != "individual/robot_combat":
		return false
	var rigs := actor.find_children("*","Skeleton3D",true,false)
	if rigs.size() != 1:
		return false
	source = rigs[0]
	player = actor.get_meta("animation_player",null)
	if not player:
		return false
	if not MODELS.has(profile):
		return false
	var state := GLTFState.new()
	var doc := GLTFDocument.new()
	if doc.append_from_file(ProjectSettings.globalize_path("res://cinematics/%s_studio.glb"%MODELS[profile]),state) != OK:
		return false
	var model := doc.generate_scene(state) as Node3D
	if not model:
		return false
	var labels := {"Pelvis":"pelvis","Chassis":"chest","Helmet":"head"}
	for side in ["L","R"]:
		for part: String in ["Arm","Forearm","Thigh","Shin","Foot"]:
			labels[part+side] = ("upper_arm" if part=="Arm" else part.to_lower())+"."+side
	for label: String in labels:
		var joint := source.find_bone(labels[label])
		var pivot := model.find_child(label,true,false) as Node3D
		if joint < 0 or not pivot:
			model.free()
			return false
		joints[label] = joint
		parts[label] = pivot
	for side in ["L","R"]:
		for label in ["Digit0","Digit1","Digit2","Digit3","Tip0","Tip1","Tip2","Tip3","Thumb"]:
			var hinge := parts["Forearm"+side].find_child(label+side,true,false) as Node3D
			if not hinge:
				model.free()
				return false
			hinges[label+side] = hinge
	var optics: Array[StandardMaterial3D] = []
	var reactor := Studio.coat(model,optics,true,MODELS[profile])
	if reactor:
		reactor.emission_energy_multiplier = 1.6
	for optic in optics:
		optic.emission_energy_multiplier = 1.55
	preload("res://scripts/studio_robot_panels.gd").combine(model)
	for mesh: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if mesh.name == "geometry_0" or mesh.name.begins_with("MechanicalHinge"):
			mesh.hide()
	model.scale = Vector3.ONE*SCALE
	studio_model = model
	source.add_child(model)
	process_priority = 10
	actor.add_child(self)
	sync_pose()
	return true

func motion(label: String) -> Transform3D:
	var i: int = joints[label]
	return source.get_bone_global_pose(i)*source.get_bone_global_rest(i).affine_inverse()

func sync_pose(delta := 0.) -> void:
	# Preserve the breathing pose before the catalogue player replaces it.
	if player.assigned_animation == "CoverStudy" and stance.previous == "Idle":
		remember_upper_body()
	var weight := stance.cover_weight(player,delta)
	if carry:
		carry.visible = not arrival and (action_visual or player.assigned_animation in ["Idle","Walk","CoverStudy","Hit"])
	holding = (arrival and (carry != null or not get_parent().has_meta("studio_item"))) or (carry != null and carry.visible)
	# Two top-level pivots. Children inherit translation down their own
	# segment chain, and receive the catalogue rotation in model space.
	parts.Pelvis.position = motion("Pelvis")*Vector3(0,1,0)/SCALE
	parts.Chassis.position = motion("Chassis")*Vector3(0,1.875,0)/SCALE
	for label: String in parts:
		var pivot: Node3D = parts[label]
		pivot.global_basis = source.global_basis*motion(label).basis.orthonormalized()*SCALE

	var walking := player.assigned_animation == "Walk"
	var phase := 0.
	if player.assigned_animation in ["Walk","Idle"]:
		phase = TAU*player.current_animation_position/player.current_animation_length
	if walking:
		walk(phase)
	elif (weight > 0. or player.assigned_animation == "CoverStudy") and not arrival:
		if player.assigned_animation == "Idle":
			remember_upper_body()
		cover_pose(weight,Legs.impact(player))
		if weight < 1.:
			for key: String in upright:
				var rest: Transform3D = upright[key]
				parts[key].transform = rest.interpolate_with(parts[key].transform,weight)
	else:
		upright.clear()
		if player.assigned_animation == "Idle" and not arrival:
			# The donor idles in a staggered stance. Align the mechanical
			# soles with the same two floor contacts as cover entry.
			parts.Pelvis.position = Vector3(0,.8,0)
			for key in ["Pelvis","ThighL","ThighR","ShinL","ShinR","FootL","FootR"]:
				parts[key].global_basis = source.global_basis*SCALE
	if player.assigned_animation == "Idle":
		rest_phase = phase
	pose_hands(phase,walking,weight)
	if player.assigned_animation == "Death":
		var pitch := clampf(-motion("Pelvis").basis.y.z,0.,1.)
		# Heel, rear chassis and tread bear the weight in turn.
		var settle := smoothstep(.91,1.,pitch)
		for side in ["L","R"]:
			var shin: Node3D = parts["Shin"+side]
			var foot: Node3D = parts["Foot"+side]
			var flat := foot.global_basis
			shin.rotate_object_local(Vector3.RIGHT,.193*settle)
			foot.global_basis = flat
		var heel: Vector3 = studio_model.to_local(parts.FootL.to_global(Vector3(0,-.064,-.09)))
		var lift := maxf(-heel.y,floor_lift(parts.Pelvis))
		parts.Pelvis.position.y += lift
		parts.Chassis.position.y += maxf(lift,floor_lift(parts.Chassis))

	if shared_grip():
		brace_rifle(phase,walking)
		carry.transform = arrival_transform
	elif holding and action_visual:
		var hand: Vector3 = source.to_local(parts.ForearmR.to_global(Vector3(0,-.415,0)))
		var pose: Basis = (source.global_basis.inverse()*parts.ForearmR.global_basis).orthonormalized()
		arrival_transform = Transform3D(pose*Basis(Vector3.RIGHT,2.1)*1.58,hand)
		carry.transform = arrival_transform
	elif holding:
		var frame := source.global_basis * SCALE
		parts.ArmR.global_basis = frame * Basis(Vector3.RIGHT,-.21)
		var lift := .035*sin(phase+.6) if walking else 0.
		parts.ForearmR.global_basis = frame * Basis(Vector3.RIGHT,-2.21+lift)
		var hand: Vector3 = source.to_local(parts.ForearmR.to_global(Vector3(0,-.415,0)))
		var mount := Basis(Vector3.RIGHT,lift)
		arrival_transform = Transform3D(mount*Basis(Vector3.RIGHT,-.11)*1.58,hand)
		if carry and carry.visible:
			carry.transform = arrival_transform

func shared_grip() -> bool:
	return holding and carry != null and carry.get_meta("item_id") in SHARED_ITEMS and (
		not action_visual or player.assigned_animation in ["Shoot","CarbineFire"])

func brace_rifle(phase: float, walking: bool) -> void:
	# Solve in chassis space. Both hands follow the same rigid prop even
	# when the body leans into cover or the walking clip is sampled directly.
	var chassis: Node3D = parts.Chassis
	var frame := Basis(Vector3.UP,1.29)*Basis(Vector3.RIGHT,.22)
	var palm := Vector3(-.133,-.46,.368)
	if action_visual:
		# Match the clip's release at 0.22 seconds. Leave the torso and
		# lower-body animation on the original catalogue tracks.
		var t := player.current_animation_position
		var release := minf(.42,player.current_animation_length*.72)
		var aim := smoothstep(0.,.20,t)*(1.-smoothstep(release,player.current_animation_length,t))
		var kick := smoothstep(.22,.26,t)-smoothstep(.26,.39,t)
		var forward := (chassis.global_basis.inverse()*source.global_basis).orthonormalized()
		frame = frame.slerp(forward*Basis(Vector3.RIGHT,-.062*kick),aim)
		palm = palm.lerp(Vector3(-.017,-.29,.418-.018*kick),aim)
	if walking:
		palm += Vector3(.012*sin(phase),.009*sin(2.*phase),.012*cos(phase))
	var size := 1.58
	for side in ["R","L"]:
		var arm: Node3D = parts["Arm"+side]
		var forearm: Node3D = parts["Forearm"+side]
		var left: bool = side == "L"
		var goal := palm + frame.z*(.225*size/SCALE if left else 0.)
		var ray := goal-arm.position
		var axis := ray.normalized()
		var upper := forearm.position.length()
		var along := (upper*upper-GRIP_REACH*GRIP_REACH+ray.length_squared())/(2.*ray.length())
		var pole := Vector3(.7 if left else -.7,-1.,-.12)
		var elbow := axis*along+pole.slide(axis).normalized()*sqrt(maxf(0.,upper*upper-along*along))
		arm.global_basis = chassis.global_basis*Basis(Quaternion(Vector3.DOWN,elbow.normalized()))
		var wrist_y := (elbow-ray).normalized()
		var wrist_x := wrist_y.cross(frame.y).normalized()
		forearm.global_basis = chassis.global_basis*Basis(wrist_x,wrist_y,wrist_x.cross(wrist_y))
	var local := source.global_transform.affine_inverse()*chassis.global_transform
	arrival_transform = Transform3D(local.basis.orthonormalized()*frame*size,local*palm)

func pose_hands(phase: float, walking: bool, weight: float) -> void:
	# Resolve each hinge from the sampled clip time so a seek or a skipped
	# arrival restores the same pose without accumulating rotations.
	for side: String in ["L","R"]:
		var sign_x := 1. if side == "L" else -1.
		var beat := phase + (PI if side == "R" else 0.)
		var held := holding and (side == "R" or shared_grip())
		var relax := .0
		if shared_grip():
			relax = 1.22
		if not held:
			if walking:
				relax = .68+.16*sin(beat-.35)
			elif player.assigned_animation in ["Idle","CoverStudy"]:
				relax = (.54+sign_x*.07*sin(rest_phase))*(1.-weight)
			elif player.assigned_animation == "Hit":
				relax = (.54+sign_x*.07*sin(rest_phase))*(1.-weight)*(1.-Legs.impact(player))
		for i in 4:
			var angle := sign_x*relax*(.78+.086*i)
			hinges["Digit%d%s"%[i,side]].rotation.z = angle
			hinges["Tip%d%s"%[i,side]].rotation.z = angle*.87
		hinges["Thumb"+side].rotation.z = -sign_x*.56*relax

func set_arrival(enabled: bool) -> void:
	arrival = enabled
	sync_pose()

func cover_pose(t: float, impact: float) -> void:
	var shift := Vector3(0,-.235*t,-.12*t)
	var frame := source.global_basis*SCALE
	parts.Pelvis.position = Vector3(0,.8,0)+shift
	var pitch := .31*t-.21*impact
	parts.Chassis.position = parts.Pelvis.position+Basis(Vector3.RIGHT,pitch)*Vector3(0,.70,0)
	parts.Pelvis.global_basis = frame
	parts.Chassis.global_basis = frame*Basis(Vector3.RIGHT,pitch)*Basis(Vector3.UP,.17*impact)
	parts.Helmet.global_basis = frame*Basis(Vector3.UP,.29*impact)*Basis(Vector3.RIGHT,.08*t-.16*impact)
	for side: String in ["L","R"]:
		var s := 1. if side == "L" else -1.
		var axis := Vector3(0,-.736,0)-shift
		var knee := Legs.knee_at(axis,.376,.36,s)
		parts["Thigh"+side].global_basis = frame*Basis(Quaternion(Vector3.DOWN,knee.normalized()))
		parts["Shin"+side].global_basis = frame*Basis(Quaternion(Vector3.DOWN,(axis-knee).normalized()))
		parts["Foot"+side].global_basis = frame
		parts["Arm"+side].global_basis = frame*Basis(Vector3.BACK,.24*s*impact)*Basis(Vector3.RIGHT,-(.18-.19*s)*t)
		parts["Forearm"+side].global_basis = frame*Basis(Vector3.UP,-.32*s*t)*Basis(Vector3.RIGHT,-(1.44-.49*s)*t-.32*impact)

func walk(phase: float) -> void:
	var shift := Vector3(.028*sin(phase),-.037-.022*cos(2*phase),0)
	parts.Pelvis.position += shift
	parts.Chassis.position += shift
	if stance.walk_weight() < 1. and not arrival:
		var mix_weight := stance.walk_weight()
		var snapshot := landing_pose if stance.remaining < stance.departure else departure_pose
		for key: String in snapshot:
			var start: Transform3D = snapshot[key]
			parts[key].transform = start.interpolate_with(parts[key].transform,mix_weight)
	var actor := get_parent() as Node3D
	var cycle := float(actor.get_meta("walk_cycle_distance",1.0))
	# Distance is accumulated in battlefield tiles. The catalogue scales
	# the donor skeleton, so the model's nominal scale alone is insufficient.
	var stride_scale := SCALE if arrival else (actor.global_basis.inverse()*studio_model.global_basis).z.length()
	var goals := {
		"L": stance.first_step(phase,1.0,cycle/stride_scale,.15,.064,.15),
		"R": stance.first_step(phase,-1.0,cycle/stride_scale,.15,.064,.15),
	}
	const REACH := .376 + .36
	var drop := 0.0
	for side: String in goals:
		var offset: Vector3 = studio_model.to_local(parts["Thigh"+side].global_position) - goals[side]
		var max_height := sqrt(maxf(0.0, REACH * REACH - offset.x * offset.x - offset.z * offset.z))
		drop = maxf(drop, offset.y - max_height)
	parts.Pelvis.position.y -= drop
	parts.Chassis.position.y -= drop
	for side: String in goals:
		var sign_x := 1.0 if side == "L" else -1.0
		var goal: Vector3 = goals[side]
		var hip := studio_model.to_local(parts["Thigh"+side].global_position)
		var axis := goal-hip
		var knee := Legs.knee_at(axis,.376,.36,sign_x)
		var frame := source.global_basis*SCALE
		parts["Thigh"+side].global_basis = frame*Basis(Quaternion(Vector3.DOWN,knee.normalized()))
		parts["Shin"+side].global_basis = frame*Basis(Quaternion(Vector3.DOWN,(axis-knee).normalized()))
		parts["Foot"+side].global_basis = frame*stance.foot_frame(sign_x)


func _process(delta: float) -> void:
	sync_pose(delta)
