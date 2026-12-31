extends Node
const Robot = preload("res://scripts/studio_tactical_robot.gd")
const Field = preload("res://scripts/visual_battlefield.gd")
const Adapter = preload("res://scripts/studio_tactical_actor.gd")
const BattleCast = preload("res://scripts/studio_battle_cast.gd")

func battle_driver(actor: Node3D, identity: String) -> Node:
	var unit := {"name":identity, "role":BattleCast.ROLES[identity]}
	if not actor or not BattleCast.install(actor,unit,Field.ACTOR_LIGHT_LAYER,Field.NATIVE_FOG_PRIORITY+1):
		return null
	print("BATTLE_MATERIALS ",identity)
	return actor.get_meta("studio_driver")

func _ready() -> void:
	call_deferred("review")

func prepare_clip(player: AnimationPlayer, driver: Node, clip: String) -> void:
	if clip == "Hit" and "--from-cover" in OS.get_cmdline_user_args():
		player.play("CoverStudy")
		player.pause()
		player.seek(player.current_animation_length,true)
		driver.sync_pose()
	player.play(clip)
	player.pause()

func review() -> void:
	var field := Field.new()
	var shot := ""
	var clip := "Idle"
	var sample := .35
	var tailor := ""
	var check_profile := ""
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--check-profile="):
			check_profile = arg.trim_prefix("--check-profile=")
			if not Adapter.PROFILES.has(check_profile):
				push_error("Unknown review profile "+check_profile)
				get_tree().quit(1)
				return
		if arg.begins_with("--tailoring="):
			tailor = arg.trim_prefix("--tailoring=")
			if tailor != "wraith-7" and not Adapter.PROFILES.has(tailor):
				push_error("Unknown tailoring subject " + tailor)
				get_tree().quit(1)
				return
		if arg.begins_with("--catalogue="):
			field._actor_root = arg.trim_prefix("--catalogue=").path_join("actors_3d")
		if arg.begins_with("--capture="):
			shot = arg.trim_prefix("--capture=")
		if arg.begins_with("--sample="):
			sample = clampf(arg.trim_prefix("--sample=").to_float(),0,1)
		if arg.begins_with("--clip="):
			clip = arg.trim_prefix("--clip=")
	var cycle := "--cycle" in OS.get_cmdline_user_args()
	var battle := "--battle-materials" in OS.get_cmdline_user_args()
	if "--release" in OS.get_cmdline_user_args() and (not cycle or tailor == "wraith-7" or clip != "CoverStudy"):
		push_error("Coat release requires a human CoverStudy cycle")
		get_tree().quit(1)
		return
	var reel := "--impact-reel" in OS.get_cmdline_user_args()
	var floor_check := "--floor-review" in OS.get_cmdline_user_args()
	if floor_check and (shot.is_empty() or cycle or reel or not tailor.is_empty()):
		push_error("Floor review requires --capture and all five agents")
		get_tree().quit(1)
		return
	if reel and (shot.is_empty() or cycle or not tailor.is_empty() or "--arrival" in OS.get_cmdline_user_args()):
		push_error("An impact reel requires --capture and the full tactical cast")
		get_tree().quit(1)
		return
	var cast: Array[Node] = []
	if cycle and (tailor.is_empty() or shot.is_empty()):
		push_error("A cycle requires --tailoring and --capture")
		get_tree().quit(1)
		return
	var stage := SubViewport.new()
	stage.size = Vector2i(2000,800)
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(stage)
	field._environment_view = stage
	var camera := Camera3D.new()
	stage.add_child(camera)
	camera.position = Vector3(0,1.48,6.6)
	camera.look_at(Vector3(0,1.04,0))
	camera.fov = 22
	var light := DirectionalLight3D.new()
	stage.add_child(light)
	light.rotation_degrees = Vector3(-35,32,0)
	light.light_energy = 2.4
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#405060")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#becbe0")
	env.ambient_light_energy = .64
	camera.environment = env
	var count := 0
	# The departure, floor and impact reviews are staged for exactly
	# four named humans and Wraith. Recruits have their own clip review.
	var subjects := ["longshot", "rook", "oracle", "null"]
	if not check_profile.is_empty():
		if not shot.is_empty() or battle or not tailor.is_empty():
			push_error("Use --check-profile alone with the catalogue")
			get_tree().quit(1)
			return
		subjects = [check_profile]
	elif not tailor.is_empty() and tailor != "wraith-7" and not subjects.has(tailor):
		subjects = [tailor]
	for identity: String in subjects:
		if cycle and identity != tailor:
			continue
		var actor := field._instantiate_actor_model("agent",Adapter.PROFILES[identity][0])
		var driver := (battle_driver(actor,identity) as Adapter) if battle else Adapter.new()
		if not battle and actor and driver.bind(actor,"unknown"):
			get_tree().quit(1)
			return
		if not actor or not driver or (not battle and not driver.bind(actor,identity)):
			push_error("Cannot retarget " + identity)
			get_tree().quit(1)
			return
		if "--quarter" in OS.get_cmdline_user_args():
			actor.rotation.y = .93
		if "--arrival" in OS.get_cmdline_user_args():
			driver.set_arrival(true)
		actor.position.x = (count-2.0)*1.12
		if identity == tailor:
			camera.position = Vector3(actor.position.x,1.30,3.8)
			camera.look_at(Vector3(actor.position.x,1.21,0))
			camera.fov = 8
			if "--hands" in OS.get_cmdline_user_args():
				camera.position = Vector3(actor.position.x,1.05,3.8)
				camera.look_at(Vector3(actor.position.x,.84,0))
			if "--legs" in OS.get_cmdline_user_args():
				camera.position = Vector3(actor.position.x,.61,3.8)
				camera.look_at(Vector3(actor.position.x,.415,0))
				camera.fov = 14
		var player: AnimationPlayer = actor.get_meta("animation_player")
		cast.append(driver)
		if shot.is_empty() and not check_clips(player,driver,identity):
			push_error("Invalid motion for " + identity)
			get_tree().quit(1)
			return
		if not check_profile.is_empty():
			print("PROFILE_CHECKED ",identity)
			field.free()
			get_tree().quit()
			return
		prepare_clip(player,driver,clip)
		if cycle:
			var result := await capture_cycle(stage,camera,actor,driver,player,shot)
			field.free()
			get_tree().quit(result)
			return
		player.seek(sample*player.current_animation_length,true)
		driver.sync_pose()
		show_arrival_prop(driver)
		print("RETARGET ",identity," ",clip," ",driver.target.get_bone_count())
		count += 1
	var robot := field._instantiate_actor_model("robot","robot_combat")
	var robot_driver := (battle_driver(robot,"wraith-7") as Robot) if battle else Robot.new()
	if not robot or not robot_driver or (not battle and not robot_driver.bind(robot)):
		push_error("Cannot retarget Wraith-7")
		get_tree().quit(1)
		return
	robot.position.x = 2.45
	if tailor == "wraith-7":
		camera.position = Vector3(robot.position.x,1.35,3.8)
		camera.look_at(Vector3(robot.position.x,1.14,0))
		camera.fov = 14
	if "--quarter" in OS.get_cmdline_user_args():
		robot.rotation.y = .93
	if "--rear" in OS.get_cmdline_user_args():
		robot.rotation.y += PI
		if tailor == "wraith-7":
			camera.position = Vector3(robot.position.x,1.66,3.8)
			camera.look_at(Vector3(robot.position.x,1.50,0))
			camera.fov = 23
	var motion: AnimationPlayer = robot.get_meta("animation_player")
	if reel:
		cast.append(robot_driver)
		var code := await impact_reel(stage,camera,cast,shot)
		field.free()
		get_tree().quit(code)
		return
	if shot.is_empty():
		if not check_robot_entry(robot_driver,motion):
			get_tree().quit(1)
			return
		for action in motion.get_animation_list():
			motion.stop()
			robot_driver.source.reset_bone_poses()
			motion.play(action)
			motion.pause()
			var steps := 32 if action in ["Walk","CoverStudy"] else 8
			var finger_range := Vector2(INF,-INF)
			for i in steps+1:
				motion.seek(motion.current_animation_length*i/steps,true)
				robot_driver.sync_pose()
				if action == "CoverStudy":
					for side in ["L","R"]:
						var foot: Node3D = robot_driver.parts["Foot"+side]
						var sole := robot_driver.source.to_local(foot.to_global(Vector3(0,-.064,0)))
						if sole.distance_to(Vector3(.1875 if side=="L" else -.1875,0,0)) > .002:
							push_error("Mechanical cover drift "+str(sole))
							get_tree().quit(1)
							return
					if i == steps and robot_driver.parts.Pelvis.position.y > .6:
						get_tree().quit(1)
						return
				if action == "Walk":
					if not check_robot_hands(robot_driver):
						push_error("Mechanical finger pose failed at sample "+str(i))
						get_tree().quit(1)
						return
					var bend: float = robot_driver.hinges.Digit3L.rotation.z
					finger_range.x = minf(finger_range.x,bend)
					finger_range.y = maxf(finger_range.y,bend)
					for side in ["L","R"]:
						var foot: Node3D = robot_driver.parts["Foot"+side]
						var sole := robot_driver.source.to_local(foot.to_global(Vector3(0,-.064,0)))
						var t := fposmod(float(i)/steps+(.5 if side=="R" else 0.0),1.0)
						if sole.y < -.002 or (t <= .5 and (absf(sole.y) > .002 or absf(sole.z+t-.25) > .002)):
							push_error("Mechanical foot contact failed %s %s %s" % [side,t,sole])
							get_tree().quit(1)
							return
				for pivot: Node3D in robot_driver.parts.values():
					if not pivot.global_transform.is_finite() or not pivot.global_basis.get_scale().is_equal_approx(Vector3.ONE*Robot.SCALE):
						push_error("Bad robot pivot " + pivot.name)
						get_tree().quit(1)
						return
			if action == "Walk" and finger_range.y-finger_range.x > .2:
				print("ROBOT_HANDS ",steps+1)
			if action == "CoverStudy":
				print("COVER_CHECKED robot ",steps+1)
		print("ROBOT_CLIPS ",motion.get_animation_list().size())
	prepare_clip(motion,robot_driver,clip)
	if "--arrival" in OS.get_cmdline_user_args():
		robot_driver.set_arrival(true)
	if cycle:
		var result := await capture_cycle(stage,camera,robot,robot_driver,motion,shot)
		field.free()
		get_tree().quit(result)
		return
	motion.seek(sample*motion.current_animation_length,true)
	robot_driver.sync_pose()
	show_arrival_prop(robot_driver)
	print("RETARGET wraith-7 ",clip," ",robot_driver.parts.size())
	if shot.is_empty() or "--departure" in OS.get_cmdline_user_args():
		cast.append(robot_driver)
		var result := await departure(field,stage,cast,shot,"--from-cover" in OS.get_cmdline_user_args())
		if shot.is_empty() and result == 0:
			result = await departure(field,stage,cast,shot,true)
		field.free()
		get_tree().quit(result)
		return
	if "--turntable" in OS.get_cmdline_user_args() and not shot.is_empty():
		cast.append(robot_driver)
		var code := await turntable(stage,camera,cast,shot)
		field.free()
		get_tree().quit(code)
		return
	if floor_check:
		cast.append(robot_driver)
		var code := await floor_sheet(stage,camera,cast,shot)
		field.free()
		get_tree().quit(code)
		return
	if not shot.is_empty():
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		if stage.get_texture().get_image().save_png(shot) != OK:
			get_tree().quit(1)
			return
	field.free()
	get_tree().quit()

func contact_point(driver: Node, side: String) -> Vector3:
	if driver is Robot:
		return driver.source.to_local(driver.parts["Foot"+side].to_global(Vector3(0,-.064,0)))
	var index: int = driver.target.find_bone("Foot"+side)
	var delta: Transform3D = driver.target.get_bone_global_pose(index)*driver.target.get_bone_global_rest(index).affine_inverse()
	return (delta*Vector3(.219 if side=="L" else -.219,.00076,0))*Adapter.BODY_SCALE

func departure(field: Node, stage: SubViewport, cast: Array[Node], path: String, from_cover: bool) -> int:
	var points := {}
	var peak := 0.
	var jump := 0.
	var landing := 0.
	for driver in cast:
		driver.set_process(false)
		var actor := driver.get_parent()
		if "--rear" in OS.get_cmdline_user_args():
			actor.rotation.y = PI
		actor.set_meta("studio_driver",driver)
		actor.set_meta("walk_phase",0.)
		driver.source.reset_bone_poses()
		driver.player.play("Idle")
		driver.player.pause()
		driver.player.seek(.1,true)
		driver.sync_pose(.4)
		if from_cover:
			driver.player.play("CoverStudy")
			driver.player.pause()
			driver.player.seek(driver.player.current_animation_length,true)
			driver.sync_pose()
			driver.source.reset_bone_poses()
		points[driver] = [contact_point(driver,"L"),contact_point(driver,"R")]
		driver.player.play("Walk")
	for i in 49:
		for driver in cast:
			driver.stance.remaining = 1.-i/48.
			field._seek_distance_cycle(driver.get_parent(),driver.player,"Walk","walk_phase",0. if i==0 else 1./48.,1.)
			driver.sync_pose()
			var left := contact_point(driver,"L")+Vector3.BACK*(i/48.)
			var right := contact_point(driver,"R")+Vector3.BACK*(i/48.)
			if i==0:
				jump = maxf(jump,left.distance_to(points[driver][0]))
				jump = maxf(jump,right.distance_to(points[driver][1]))
			if i == 12:
				points[driver][1] = right
			if i == 36:
				points[driver][0] = left
			if i <= 12 or i >= 36:
				peak = maxf(peak,left.distance_to(points[driver][0]))
			if i >= 12 and i <= 36:
				peak = maxf(peak,right.distance_to(points[driver][1]))
			if minf(left.y,right.y) < -.002 or (i == 6 and right.y < .05):
				print("STEP_HEIGHT ",i," ",left," ",right)
				return 1
			if i == 48:
				var before: Vector3 = driver.parts.Helmet.global_position if driver is Robot else driver.target.get_bone_global_pose(driver.target.find_bone("Head")).origin
				driver.source.reset_bone_poses()
				driver.player.play("Idle")
				driver.player.pause()
				driver.player.seek(.1,true)
				driver.sync_pose()
				var after: Vector3 = driver.parts.Helmet.global_position if driver is Robot else driver.target.get_bone_global_pose(driver.target.find_bone("Head")).origin
				if before.distance_to(after) > .01:
					print("STOP_POP ",cast.find(driver)," ",from_cover," ",before," ",after)
					return 1
				landing = maxf(landing,left.distance_to(contact_point(driver,"L")+Vector3.BACK))
				landing = maxf(landing,right.distance_to(contact_point(driver,"R")+Vector3.BACK))
		if not path.is_empty():
			await RenderingServer.frame_post_draw
			if stage.get_texture().get_image().save_png(path+"%03d.png"%i) != OK:
				return 1
	print("FIRST_STEP ",cast.size()," ",jump," ",peak)
	print("LAST_STEP ",cast.size()," ",from_cover," ",landing)
	return 0 if cast.size()==5 and jump<.002 and peak<.002 and landing<.002 else 1

func floor_sheet(stage: SubViewport, camera: Camera3D, cast: Array[Node], path: String) -> int:
	# Side elevation at 400 px per metre. Local ground is row 300 in each strip.
	stage.size = Vector2i(1280,400)
	stage.transparent_bg = true
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 1.
	camera.position = Vector3(0,.25,5)
	camera.rotation = Vector3.ZERO
	var sheet := Image.create_empty(1280,400*cast.size(),false,Image.FORMAT_RGB8)
	for driver in cast:
		driver.get_parent().hide()
	for i in cast.size():
		var actor: Node3D = cast[i].get_parent()
		actor.position = Vector3(.66 if i == 4 else .18,0,0)
		actor.rotation.y = PI*.5
		actor.show()
		var driver := cast[i]
		driver.set_process(false)
		var player: AnimationPlayer = driver.player
		var time := player.current_animation_position
		if "--sweep" in OS.get_cmdline_user_args():
			var depths: Array[int] = []
			for j in 41:
				player.seek(player.current_animation_length*j/40.,true)
				driver.sync_pose()
				await RenderingServer.frame_post_draw
				var sample := stage.get_texture().get_image()
				if not sample or sample.is_empty() or sample.get_used_rect().size.x == 0:
					return 1
				depths.append(sample.get_used_rect().end.y-300)
			print("GROUND ",i," ",depths)
			player.seek(time,true)
		driver.sync_pose()
		await RenderingServer.frame_post_draw
		var frame := stage.get_texture().get_image()
		if not frame or frame.is_empty():
			return 1
		if driver is Robot and player.assigned_animation == "Death" and is_equal_approx(time,player.current_animation_length):
			# Check both ends independently. The rear plates alone can
			# touch the ground while the heels visibly float above it.
			for region in [Rect2i(190,0,180,400),Rect2i(820,0,125,400)]:
				var depth := frame.get_region(region).get_used_rect().end.y-300
				print("ROBOT_CONTACT ",region.position.x," ",depth)
				if absi(depth)>4:
					return 1
		frame.convert(Image.FORMAT_RGB8)
		sheet.blit_rect(frame,Rect2i(0,0,1280,400),Vector2i(0,400*i))
		actor.hide()
	return sheet.save_png(path)

func impact_reel(stage: SubViewport, camera: Camera3D, cast: Array[Node], prefix: String) -> int:
	stage.size = Vector2i(1920,1080)
	stage.msaa_3d = Viewport.MSAA_4X
	camera.fov = 32
	for driver in cast:
		driver.set_process(false)
	var frame := 0
	for segment in [["Idle",12],["CoverStudy",24],["Hit",20],["CoverStudy",12],["Idle",16]]:
		for driver in cast:
			driver.source.reset_bone_poses()
			driver.player.play(segment[0])
			driver.player.pause()
		for i in segment[1]:
			for driver in cast:
				var player: AnimationPlayer = driver.player
				var time := float(i)/24.
				if segment[0] == "Hit":
					time = player.current_animation_length*i/(segment[1]-1.)
				player.seek(minf(player.current_animation_length,time),true)
				driver.sync_pose(1./24.)
			await RenderingServer.frame_post_draw
			var image := stage.get_texture().get_image()
			if not image or image.is_empty() or image.save_png(prefix+"%03d.png"%frame) != OK:
				return 1
			frame += 1
	print("IMPACT_FRAMES ",frame)
	return 0

func check_robot_entry(driver: Robot, player: AnimationPlayer) -> bool:
	var passed := true
	for phase in [.0,.25,.5,.75]:
		player.play("Idle")
		player.pause()
		player.seek(phase*player.current_animation_length,true)
		driver.sync_pose(.4)
		var before := {}
		for key: String in driver.parts:
			before[key] = driver.parts[key].global_transform
		player.play("CoverStudy")
		player.pause()
		player.seek(0.,true)
		driver.sync_pose()
		for key: String in before:
			var a: Transform3D = before[key]
			var b: Transform3D = driver.parts[key].global_transform
			var drift := a.origin.distance_to(b.origin)
			var angle := a.basis.get_rotation_quaternion().angle_to(b.basis.get_rotation_quaternion())
			if drift > .001 or angle > .002:
				print("ENTRY_DRIFT ",phase," ",key," ",drift," ",angle)
				passed = false
	if passed:
		print("ROBOT_ENTRY 52")
	return passed

func check_robot_hands(driver: Robot) -> bool:
	var before := {}
	for key: String in driver.hinges:
		var angle: float = driver.hinges[key].rotation.z
		if absf(angle) < .1 or absf(angle) > 1.:
			return false
		before[key] = angle
	driver.set_arrival(true)
	for key: String in before:
		var expected: float = 0. if key.ends_with("R") else before[key]
		if not is_equal_approx(driver.hinges[key].rotation.z,expected):
			return false
	driver.set_arrival(false)
	for key: String in before:
		if not is_equal_approx(driver.hinges[key].rotation.z,before[key]):
			return false
	return true

func prepare_release(player: AnimationPlayer, driver: Node) -> void:
	for clip in ["CoverStudy", "Hit", "Idle"]:
		player.play(clip)
		player.pause()
		player.seek(0. if clip == "Idle" else player.current_animation_length,true)
		driver.sync_pose()

func show_arrival_prop(driver: Node) -> void:
	if not driver.arrival or "--hide-props" in OS.get_cmdline_user_args():
		return
	var mount: Node3D = driver.source.get_node_or_null("ArrivalProp")
	if not mount:
		mount = preload("res://scripts/studio_arrival_prop.gd").build()
		driver.source.add_child(mount)
	mount.transform = driver.arrival_transform

func capture_cycle(stage: SubViewport, camera: Camera3D, actor: Node3D,
		driver: Node, player: AnimationPlayer, shot: String) -> int:
	# Match phases across angles so that sleeve intersections on either
	# side are visible without changing the light or the selected clip.
	stage.size = Vector2i(640,640)
	camera.fov = 14
	var sheet := Image.create_empty(8*480,4*480,false,Image.FORMAT_RGB8)
	var release := "--release" in OS.get_cmdline_user_args()
	var hands := "--hands" in OS.get_cmdline_user_args()
	if hands and driver is Adapter and "--hide-props" in OS.get_cmdline_user_args() and driver.hand_props:
		driver.hand_props.hide()
	if release:
		# Offscreen samples advance on the review clock only. The driver
		# is discarded with the stage immediately after the final frame.
		driver.set_process(false)
	for row in 4:
		actor.rotation.y = [0.0,.93,-.93,PI][row]
		if release:
			prepare_release(player,driver)
		for i in 8:
			player.seek(.3*i/7. if release else player.current_animation_length*i/8.0,true)
			driver.sync_pose(.3/7. if release and i > 0 else 0.)
			show_arrival_prop(driver)
			if driver is Robot:
				var arm: Node3D = driver.parts.ForearmL if row == 2 else driver.parts.ForearmR
				var reach := Robot.GRIP_REACH if driver.shared_grip() else .415
				var palm := arm.to_global(Vector3(0,-reach,0))
				camera.position = palm + Vector3(0,.22,1.24)
				camera.look_at(palm)
			elif hands:
				# Track the wrist in rest space, just as the glove is skinned.
				# Each side gets an outside and a rear three-quarter view.
				var rig: Skeleton3D = driver.target
				var left := row >= 2
				var arm := rig.find_bone("ForearmL" if left else "ForearmR")
				var delta := rig.get_bone_global_pose(arm)*rig.get_bone_global_rest(arm).affine_inverse()
				var side := 1. if left else -1.
				var wrist := rig.to_global(delta*Vector3(.434*side,1.048,.19))
				camera.position = wrist + actor.global_basis*Vector3(1.23*side,.15,.79 if row%2 == 0 else -.79)
				camera.look_at(wrist)
			await RenderingServer.frame_post_draw
			var frame := stage.get_texture().get_image()
			if not frame or frame.is_empty():
				return 1
			frame.convert(Image.FORMAT_RGB8)
			frame.resize(480,480,Image.INTERPOLATE_LANCZOS)
			sheet.blit_rect(frame,Rect2i(0,0,480,480),Vector2i(i,row)*480)
	return sheet.save_png(shot)

func check_idle(player: AnimationPlayer, driver: Node, identity: String, hem: RefCounted) -> bool:
	var rig: Skeleton3D = driver.target
	hem.minimum = INF
	hem.worst = -1
	var hips := rig.find_bone("Pelvis")
	var rest := rig.get_bone_global_rest(hips).origin
	var first := Vector3.ZERO
	var travel := 0.
	var peak := 0.
	player.play("Idle")
	player.pause()
	for i in 33:
		player.seek(player.current_animation_length*i/32.,true)
		driver.sync_pose(.4)
		hem.sample(rig,i)
		var shift := rig.get_bone_global_pose(hips).origin-rest
		if i == 0:
			first = shift
		travel = maxf(travel,shift.distance_to(first))
		if absf(shift.x) < .01 or absf(shift.x) > .07 or shift.y >= 0.:
			return false
		for side in ["L","R"]:
			var joint := rig.find_bone("Foot"+side)
			var ankle := rig.get_bone_global_pose(joint)
			var goal: Vector3 = driver.standing_ankle(1. if side == "L" else -1.)
			peak = maxf(peak,ankle.origin.distance_to(goal))
			if not ankle.basis.is_equal_approx(rig.get_bone_global_rest(joint).basis):
				return false
		if i == 32 and shift.distance_to(first) > .0001:
			return false
	var left := rig.get_bone_global_pose(rig.find_bone("FootL")).origin
	var right := rig.get_bone_global_pose(rig.find_bone("FootR")).origin
	print("BOOT_SPAN ",identity," ",left.x-right.x," ",left.z-right.z)
	print("IDLE_HEM ",identity," 33 gap ",hem.minimum," phase ",hem.worst)
	if not is_finite(hem.minimum) or hem.minimum < .004:
		return false
	var previous := rig.get_bone_global_pose(hips).origin
	player.play("CoverStudy")
	player.pause()
	player.seek(0.,true)
	driver.sync_pose()
	var jump := previous.distance_to(rig.get_bone_global_pose(hips).origin)
	prepare_release(player,driver)
	for step in 13:
		player.seek(.025*step,true)
		driver.sync_pose(.025 if step else 0.)
		var expected := 1.-smoothstep(0.,1.,step/12.)
		for piece: MeshInstance3D in driver.coat_folds:
			if absf(piece.get_blend_shape_value(driver.coat_folds[piece])-expected) > .0001:
				push_error("Coat release failed on "+piece.name)
				return false
	print("COAT_RELEASE ",identity," 13")
	print("IDLE_CHECK ",identity," ",first," ",travel," ",peak," ",jump)
	return travel > .002 and travel < .009 and peak < .002 and jump < .0001

func check_clips(player: AnimationPlayer, driver: Node, identity: String) -> bool:
	var rig: Skeleton3D = driver.target
	# Recruits inherit the boot construction of their garment family.
	var family := identity
	if identity.begins_with("male"):
		family = "oracle"
	elif identity.begins_with("female"):
		family = "null"
	if driver.curl_meshes.size() != 2:
		return false
	for active in [false,true,false]:
		driver.set_arrival(active)
		for hand: MeshInstance3D in driver.curl_meshes:
			for key in ["RelaxL","RelaxR","Curl"]:
				var index := hand.find_blend_shape_by_name(key)
				var expected := 1.0 if key == "RelaxL" or (key == "Curl") == active else 0.0
				if index < 0 or hand.get_blend_shape_value(index) != expected:
					return false
	var count := 0
	var surfaces := preload("res://scripts/studio_materials.gd")
	var checked := 0
	for prefix in ["Sole", "Boot rim", "Knee reinforcement", "Knee pleat"]:
		var canvas_part: bool = prefix.begins_with("Knee")
		var texture := surfaces.texture_for("canvas" if canvas_part else "rubber")
		for mesh: MeshInstance3D in rig.get_parent().find_children(prefix+"*", "MeshInstance3D", true, false):
			var mat := mesh.material_override as ShaderMaterial
			if not mat or mat.get_shader_parameter("surface_data") != texture:
				push_error("Wrong material on " + mesh.name)
				return false
			if mat.get_shader_parameter("waxed") != canvas_part or mat.get_shader_parameter("rubber") == canvas_part:
				return false
			checked += 1
	for prefix: String in ["Boot shaft", "Boot belt"]:
		var canvas_part := prefix == "Boot shaft" and family in ["null","oracle"]
		var texture := surfaces.texture_for("canvas" if canvas_part else "hide")
		var parts := rig.get_parent().find_children(prefix+"*", "MeshInstance3D", true, false)
		if parts.size() != 2:
			return false
		for part: MeshInstance3D in parts:
			var mat := part.material_override as ShaderMaterial
			if not mat or mat.get_shader_parameter("surface_data") != texture:
				return false
			if not mat.get_shader_parameter("waxed" if canvas_part else "leather"):
				return false
			checked += 1
	if checked != 20:
		push_error("Expected 20 lower garment parts, found " + str(checked))
		return false
	print("LOWER_GARMENTS ",identity," ",checked)
	var linings := {"oracle":["Raised collar","Rain liner"], "rook":["Storm padding","Storm collar","Jacket lining"]}
	for label: String in linings.get(identity, []):
		var paired := 0
		for panel: MeshInstance3D in rig.get_parent().find_children(label+"*", "MeshInstance3D", true, false):
			if str(panel.name).rstrip("0123456789._") != label:
				continue
			var fabric := panel.material_override as ShaderMaterial
			if not fabric or not fabric.get_shader_parameter("quilt_lining") or (
					fabric.get_shader_parameter("surface_data") != surfaces.texture_for("twill")):
				push_error("Wrong lining on "+identity+" "+str(panel.name))
				return false
			paired += 1
		if paired != 2:
			return false
		print("PAIRED_LINING ",identity," ",label)
	if identity == "null":
		var jacket := {"Jacket":"graphite_hide", "Jacket saddle":"graphite_hide",
			"Raised collar":"quilt_lining", "Webbing":"webbing", "Safety stripe":"ochre_tape"}
		for label: String in jacket:
			var matched := 0
			for piece: MeshInstance3D in rig.get_parent().find_children(label+"*", "MeshInstance3D", true, false):
				if str(piece.name).rstrip("0123456789._") != label:
					continue
				var finish := piece.material_override as ShaderMaterial
				var kind := "hide" if jacket[label] == "graphite_hide" else "twill"
				if not finish or not finish.get_shader_parameter(jacket[label]) or (
						finish.get_shader_parameter("surface_data") != surfaces.texture_for(kind)):
					push_error("Wrong Null fabric on " + str(piece.name))
					return false
				matched += 1
			if matched != 2:
				push_error("Expected paired Null garment: " + label + " got " + str(matched))
				return false
		print("NULL_UPPER_GARMENTS ",jacket.size()*2)
		for label: String in ["Pocket slider", "Pocket pull", "Pocket welt", "Zip tooth"]:
			var pieces := rig.get_parent().find_children(label+"*", "MeshInstance3D", true, false)
			var finish := "alloy" if label in ["Pocket slider","Zip tooth"] else "hide"
			var expected := 1 if label == "Zip tooth" else (4 if label == "Pocket welt" else 2)
			if pieces.size() != expected:
				return false
			for piece: MeshInstance3D in pieces:
				if piece.material_override.get_shader_parameter("surface_data") != surfaces.texture_for(finish):
					return false
				if piece.find_blend_shape_by_name("CoverFold") < 0:
					return false
	var front: String = {"oracle":"Shin plate","rook":"Boot guard","longshot":"Boot tongue","null":"Boot gaiter"}[family]
	for label: String in [front, "Thigh inset", "Boot cap", "Flex dart", "Slant welt", "Pocket binding"]:
		var finish := "hide"
		if label in ["Flex dart","Slant welt"]:
			finish = "canvas"
		elif family == "oracle" and label != "Pocket binding":
			finish = "canvas" if label == "Thigh inset" else "alloy"
		var panels := rig.get_parent().find_children(label+"*", "MeshInstance3D", true, false)
		if panels.size() != (4 if label == "Pocket binding" else 2):
			return false
		for panel: MeshInstance3D in panels:
			var shader := panel.material_override as ShaderMaterial
			if not shader or shader.get_shader_parameter("surface_data") != surfaces.texture_for(finish):
				return false
			var flag: String = {"canvas":"waxed","alloy":"plate","hide":"leather"}[finish]
			if not shader.get_shader_parameter(flag):
				return false
	if identity == "rook":
		for label in ["Storm back","Jacket sleeve cap","Jacket saddle"]:
			var sections := rig.get_parent().find_children(label+"*", "MeshInstance3D", true, false)
			if sections.size() != 2:
				return false
			for section: MeshInstance3D in sections:
				var hide := section.material_override as ShaderMaterial
				if not hide or not hide.get_shader_parameter("bottle_hide") or (
						hide.get_shader_parameter("surface_data") != surfaces.texture_for("hide")):
					push_error("Missing green leather on "+str(section.name))
					return false
		var sleeves := 0
		for panel: MeshInstance3D in rig.get_parent().find_children("Jacket*", "MeshInstance3D", true, false):
			var upper := str(panel.name).rstrip("0123456789._") == "Jacket"
			if panel.material_override.get_shader_parameter("sleeve_hide") != upper:
				push_error("Unexpected sleeve finish on "+str(panel.name))
				return false
			if upper:
				sleeves += 1
		if sleeves != 2:
			return false
		var guards := rig.get_parent().find_children("Jacket bracer*", "MeshInstance3D", true, false)
		if guards.size() != 2:
			return false
		for guard: MeshInstance3D in guards:
			for flag in ["bottle_hide","bracer","leather"]:
				if not guard.material_override.get_shader_parameter(flag):
					push_error(str(guard.name)+" missing "+flag)
					return false
	for label in ["BootL","BootR","Gloves","Jacket","Trousers","Field pocket","Pocket flap","Pocket tab"]:
		var part := rig.get_parent().find_child(label,true,false) as MeshInstance3D
		if not part or not part.material_override.get_shader_parameter("surface_data"):
			return false
		var drill: bool = label in ["Trousers","Field pocket","Pocket flap"]
		if part.material_override.get_shader_parameter("glove") != (label == "Gloves"):
			push_error(identity+" incorrect glove finish on "+label)
			return false
		if label == "Gloves" and part.material_override.get_shader_parameter("surface_data") != surfaces.texture_for("hide"):
			push_error(identity+" missing glove leather")
			return false
		if part.material_override.get_shader_parameter("trousers") != drill:
			return false
		if drill and part.material_override.get_shader_parameter("surface_data") != surfaces.texture_for("twill"):
			return false
		if label == "Pocket tab" and not part.material_override.get_shader_parameter("leather"):
			return false
		if identity == "oracle" and label == "Jacket":
			var canvas := preload("res://scripts/studio_materials.gd").texture_for("canvas")
			if not part.material_override.get_shader_parameter("waxed") or part.material_override.get_shader_parameter("surface_data") != canvas:
				return false
	var hem = load("res://tests/studio_walk_hem.gd").new(rig,identity)
	for clip in player.get_animation_list():
		player.stop()
		driver.source.reset_bone_poses()
		if clip == "CoverStudy":
			player.play("Idle")
			player.advance(0)
			driver.sync_pose()
		player.play(clip)
		player.pause()
		var start := Vector3.ZERO
		var sway_range := Vector2(1,0)
		var samples := 32 if clip in ["Walk","CoverStudy"] else 8
		for i in samples+1:
			player.seek(player.get_animation(clip).length*i/samples,true)
			driver.sync_pose()
			if clip == "CoverStudy":
				var progress := player.current_animation_position/minf(.42,player.current_animation_length)
				if driver.coat_folds.is_empty():
					return false
				for piece: MeshInstance3D in driver.coat_folds:
					var fold := piece.get_blend_shape_value(driver.coat_folds[piece])
					if not is_equal_approx(fold,smoothstep(0.,1.,progress)):
						push_error("Coat fold drift on "+piece.name)
						return false
				for side in ["L","R"]:
					var ankle := rig.get_bone_global_pose(rig.find_bone("Foot"+side))
					var goal: Vector3 = driver.standing_ankle(1. if side == "L" else -1.)
					if ankle.origin.distance_to(goal) > .002 or not ankle.basis.is_equal_approx(rig.get_bone_global_rest(rig.find_bone("Foot"+side)).basis):
						push_error("Cover ankle drift "+str(ankle.origin))
						return false
					var arm := rig.find_bone("Forearm"+side)
					var delta := rig.get_bone_global_pose(arm)*rig.get_bone_global_rest(arm).affine_inverse()
					var palm := delta*Vector3(.434 if side == "L" else -.434,1.052,.204)
					if palm.z < .13:
						push_error("Hand behind torso "+str(palm))
						return false
				if i == samples and rig.get_bone_global_pose(rig.find_bone("Pelvis")).origin.y > .55:
					return false
			for bone in rig.get_bone_count():
				var pose := rig.get_bone_global_pose(bone)
				if not pose.is_finite() or not is_equal_approx(pose.basis.determinant(),1.0):
					return false
				if bone != rig.find_bone("Pelvis") and not rig.get_bone_pose_position(bone).is_equal_approx(rig.get_bone_rest(bone).origin):
					return false
			if clip == "Walk":
				hem.sample(rig,i)
				if not driver.fringe.is_empty():
					var strand: MeshInstance3D = driver.fringe.front()
					var sway := strand.get_blend_shape_value(strand.find_blend_shape_by_name("Sway"))
					sway_range.x = minf(sway_range.x,sway)
					sway_range.y = maxf(sway_range.y,sway)
				var phase := float(i)/samples
				for side in ["L","R"]:
					var joint := rig.find_bone("Foot"+side)
					var foot := rig.get_bone_global_pose(joint)*rig.get_bone_global_rest(joint).affine_inverse()
					var toe := foot*Vector3(0,.00076,.2)
					var heel := foot*Vector3(0,.00076,-.063)
					var t := fposmod(phase+(.5 if side == "R" else 0.0),1.0)
					var drift := (toe.z-.2)*Adapter.BODY_SCALE+(t-.25)
					if minf(heel.y,toe.y) < -.001 or (t <= .5 and maxf(absf(drift),maxf(absf(toe.y),absf(heel.y))) > .002):
						print("CONTACT_ERROR ",side," ",phase," ",drift," ",toe.y," ",heel.y)
						return false
				var knee := rig.get_bone_global_pose(rig.find_bone("ShinL")).origin
				if i == 0:
					start = knee
				elif i == samples/2 and start.distance_to(knee) < .05:
					return false
		if clip == "CoverStudy":
			print("COVER_CHECKED ",identity," ",samples+1)
		if clip == "Walk":
			print("WALK_HEM ",identity," ",samples+1," gap ",hem.minimum," phase ",hem.worst)
			if not is_finite(hem.minimum) or hem.minimum < .004:
				return false
			if identity == "male47":
				# Clipped ridge. Every strand must follow Head rigidly.
				var locks := rig.get_parent().find_children("Lock*","MeshInstance3D",true,false)
				if locks.is_empty() or not driver.fringe.is_empty():
					return false
				for lock: MeshInstance3D in locks:
					if not lock.skin or lock.get_node(lock.skeleton) != rig:
						return false
					var arrays := lock.mesh.surface_get_arrays(0)
					var joints: PackedInt32Array = arrays[Mesh.ARRAY_BONES]
					var weights: PackedFloat32Array = arrays[Mesh.ARRAY_WEIGHTS]
					if weights.is_empty() or weights.size() != joints.size():
						return false
					for j in range(0,weights.size(),4):
						var bone := rig.get_bone_name(lock.skin.get_bind_bone(joints[j]))
						if bone != &"Head" or weights[j] < .999:
							return false
				print("CROPPED_HAIR_CHECKED ",identity," ",locks.size())
			elif sway_range.y-sway_range.x < .25:
				return false
			else:
				print("FRINGE_CHECKED ",identity," 33")
		count += 1
	if driver.rigify:
		var props: Array = driver.get_parent().get_meta("drawn_equipment")
		if props.is_empty():
			return false
		driver.set_arrival(true)
		if driver.hand_props.visible:
			return false
		driver.set_arrival(false)
		if not driver.hand_props.visible:
			return false
		for prop: Node3D in props:
			if prop.visible:
				return false
		print("ARRIVAL_RESTORED")
	print("STANCE_CHECKED 33")
	print("CHECKED_CLIPS ",count)
	return check_idle(player,driver,identity,hem)
func turntable(stage: SubViewport, camera: Camera3D, cast: Array[Node], path: String) -> int:
	# Orthographic projection keeps the scale identical across the line.
	stage.size = Vector2i(2560,1080)
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	camera.size = 2.56
	camera.position = Vector3(.11,1.52,8.)
	camera.look_at(Vector3(.11,1.07,0.))
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(14.,9.)
	floor_mesh.mesh = plane
	var ground := StandardMaterial3D.new()
	ground.albedo_color = Color("#222832")
	ground.roughness = 1.
	ground.metallic_specular = .0
	floor_mesh.material_override = ground
	floor_mesh.position.y = -.008
	stage.add_child(floor_mesh)
	for item in stage.get_children():
		if item is DirectionalLight3D:
			item.shadow_enabled = true
			item.directional_shadow_max_distance = 13.
			item.rotation_degrees = Vector3(-49,26,0)
	camera.environment.background_color = Color("#202735")
	var rim := DirectionalLight3D.new()
	stage.add_child(rim)
	rim.rotation_degrees = Vector3(-24,-132,0)
	rim.light_color = Color("#c1ddff")
	rim.light_energy = 1.65
	for driver in cast:
		driver.set_process(false)
		if driver is Robot:
			driver.get_parent().position.x = 2.32
	var frames := 192 if "--spin" in OS.get_cmdline_user_args() else 4
	for i in frames:
		for driver in cast:
			driver.get_parent().rotation.y = TAU*i/frames
		await RenderingServer.frame_post_draw
		var frame := stage.get_texture().get_image()
		if frame.save_png(path+"%03d.png"%i) != OK:
			return 1
	print("TURNTABLE ",cast.size()," ",frames)
	return 0
