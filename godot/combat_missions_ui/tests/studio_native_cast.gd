extends SceneTree

const Robot = preload("res://scripts/studio_tactical_robot.gd")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	if not await verify(scene,args[1] if args.size() > 1 else ""):
		quit(1)
		return
	scene.queue_free()
	await process_frame
	await process_frame
	quit()

static func verify(scene, capture: String = "") -> bool:
	var field = scene._battlefield
	scene._frame_squad()
	if not capture.is_empty():
		if "--full-body" in OS.get_cmdline_user_args():
			# There is no manual zoom ceiling. Use the tightest whole-body
			# framing between the mission toolbar and the action controls.
			scene._camera.force_update_scroll()
			var bounds: Rect2 = field.actor_body_canvas_rect(scene._unit_tokens["p0"])
			if not bounds.has_area():
				push_error("Missing native actor bounds")
				return false
			var factor := minf(1360./bounds.size.x,740./bounds.size.y)
			var center: Vector2 = scene._camera.position + (bounds.get_center()-scene.size*.5)/scene._camera.zoom
			scene._zoom_at(scene.size*.5,factor)
			scene._camera.position = center+Vector2(0,56)/scene._camera.zoom
			scene._refresh_native_camera_resolution()
			print("FULL_BODY_ZOOM ",scene._camera.zoom.x)
		else:
			scene._camera.zoom *= 2.45
			scene._camera.position = field.cell_to_world(scene.player_units[2].position)
	scene._camera.force_update_scroll()
	field.sync_environment_actors(scene._unit_tokens,"p0")
	await scene.get_tree().process_frame
	await scene.get_tree().process_frame
	print("MAP ",field.has_environment_model()," ",scene.player_units.size())
	for i in scene.player_units.size():
		var key := "p%d"%i
		var token = scene._unit_tokens[key]
		var actor: Node3D = field._actor_models[key].model
		var installer = preload("res://scripts/studio_battle_cast.gd")
		var item := installer.displayed_item(scene.handoff.squad[i])
		if item.is_empty() or actor.get_meta("studio_item") != item or actor.get_meta("studio_driver").carry.get_meta("item_id") != item:
			push_error("Equipment does not match deployed unit "+key)
			return false
		var sidearm: String = scene.handoff.squad[i].get("sidearm_visual","")
		if not sidearm.is_empty() and item != sidearm:
			var first: Node3D = actor.get_meta("studio_driver").carry
			var driver: Node = actor.get_meta("studio_driver")
			var original := first.transform
			field.sync_environment_actors(scene._unit_tokens,key,scene.handoff.squad[i].sidearm_action)
			var second: Node3D = actor.get_meta("studio_driver").carry
			if first.visible or not second.visible or second.get_meta("item_id") != sidearm:
				push_error("Wrong secondary on "+key)
				return false
			if item in ["sniper_rifle","arc_caster","plasma_carbine"] and not driver is Robot:
				if not second.transform.is_equal_approx(original) or not is_equal_approx(driver.sleeve_reach,.84):
					push_error("Jump at start of switch "+key)
					return false
				driver.sync_pose(.10)
				var middle := second.transform
				if middle.is_equal_approx(original) or not is_equal_approx(driver.sleeve_reach,.605) or not check_carry(driver):
					return false
				installer.select_visual(actor,"")
				if not first.transform.is_equal_approx(middle) or not is_equal_approx(driver.sleeve_reach,.605):
					push_error("Interrupted switch popped "+key)
					return false
				driver.sync_pose(.21)
				if not first.transform.is_equal_approx(original) or not check_carry(driver):
					return false
				installer.select_visual(actor,scene.handoff.squad[i].sidearm_action)
			var clip := field.weapon_animation_action(key,scene.handoff.squad[i].sidearm_action,"fire") as String
			field._update_actor_clip(actor,clip,true)
			var animator: AnimationPlayer = field.actor_animation_player(key)
			animator.advance(.02)
			var owner: Node = actor.get_meta("studio_driver")
			owner.sync_pose()
			if not second.visible or first.visible or not check_carry(owner):
				push_error("Selected equipment lost during clip "+key)
				return false
			field._update_actor_clip(actor,"idle",true)
			animator.advance(0)
			field.sync_environment_actors(scene._unit_tokens,"p0","Move")
			if not first.visible or second.visible:
				push_error("Wrong return to primary on "+key)
				return false
			# The harness seeks clips without advancing the process clock.
			# Finish the return before testing the settled walking pose.
			owner.sync_pose(.21)
			if not check_carry(owner):
				return false
		var other: Dictionary = token.unit_data.duplicate()
		other.name = "Recruit"
		other.studio_profile = ""
		if installer.install(actor,other,2,101):
			return false
		var center: Vector2 = field.actor_body_canvas_rect(token).get_center()
		var picked = field.pick_native_combatant(center)
		var textured := 0
		var finishes := {}
		var leather_panels := 0
		var straps := 0
		var profile: String = token.unit_data.get("studio_profile",token.unit_data.name.to_lower())
		if not actor.visible or token.model_body_visible or picked != token or actor.get_meta("studio_identity","") != profile:
			var chosen := "none" if picked == null else str(picked.unit_data.name)
			push_error("Bad selection or identity %s at %s picked %s, expected %s, model %s, visible %s, sprite %s" % [
				key, center, chosen, token.unit_data.name, actor.get_meta("studio_identity",""), actor.visible, token.model_body_visible])
			return false
		for mesh: MeshInstance3D in actor.get_meta("pick_meshes",[]):
			var mat := mesh.get_active_material(0) as ShaderMaterial
			if actor.get_meta("studio_identity") == "longshot":
				var panel := str(mesh.name).rstrip("0123456789._")
				if panel in ["Jacket","Raised lapel","Yoke"]:
					if not mat or not mat.get_shader_parameter("vest_hide") or not mat.get_shader_parameter("leather"):
						push_error("Missing vest leather on "+mesh.name)
						return false
					if mat.get_shader_parameter("yoke") != (panel == "Yoke"):
						push_error("Incorrect rear padding on "+mesh.name)
						return false
					leather_panels += 1
				if panel in ["Harness","Harness band","Harness fold"]:
					if not mat or not mat.get_shader_parameter("webbing"):
						push_error("Missing webbing on "+mesh.name)
						return false
					straps += 1
			if mat and mat.get_shader_parameter("surface_data") != null:
				if mat.render_priority != field.NATIVE_FOG_PRIORITY+1 or not mesh.layers & field.ACTOR_LIGHT_LAYER:
					return false
				if Robot.MODELS.has(actor.get_meta("studio_identity")):
					var source := mesh.mesh.surface_get_material(0) as StandardMaterial3D
					if not mat.get_shader_parameter("satin") or not mat.get_shader_parameter("machined"):
						push_error("Missing battlefield finish on "+mesh.name)
						return false
					if mat.shader.code.count("#define TACTICAL") != 1 or not is_equal_approx(mat.get_shader_parameter("metallic"),source.metallic) or not is_equal_approx(mat.get_shader_parameter("roughness"),source.roughness):
						push_error("Incorrect tactical alloy "+mesh.name)
						return false
					if mat.get_shader_parameter("enamel") != (source.resource_name == "Ochre enamel"):
						push_error("Incorrect enamel mask on "+mesh.name)
						return false
					var mantle := mesh.name.begins_with("Mantle shell") or mesh.name.begins_with("Mantle facing")
					if mat.get_shader_parameter("mantle") != mantle:
						push_error("Incorrect mantle patina on "+mesh.name)
						return false
					var guard := mesh.name.begins_with("Guard ") or mesh.name.begins_with("Shoulder guard") or mesh.name.begins_with("Shoulder inset")
					if mat.get_shader_parameter("guard") != guard:
						push_error("Incorrect shoulder finish on "+mesh.name)
						return false
					var finish := source.resource_name + (" mantle" if mantle else "") + (" guard" if guard else "")
					if finishes.get(finish,mat) != mat:
						push_error("Duplicate tactical material "+finish)
						return false
					finishes[finish] = mat
				textured += 1
		if actor.get_meta("studio_identity") == "longshot" and (leather_panels != 6 or straps != 10):
			push_error("Incomplete vest or harness: %d / %d" % [leather_panels,straps])
			return false
		if Robot.MODELS.has(actor.get_meta("studio_identity")):
			var expected := ["Carbon","Titanium","Violet","Aubergine","Brass","Ceramic","Palladium","Ochre enamel",
				"Palladium mantle","Violet mantle","Carbon guard","Aubergine guard",
				"Brass guard","Titanium guard","Ceramic guard"]
			# The new shoulder shell carries the primary paint of the helmet.
			if actor.get_meta("studio_identity") not in ["wraith-7","robot01"]:
				expected.append("Violet guard")
			if finishes.size() != expected.size() or not finishes.has_all(expected):
				push_error("Unexpected armour finishes "+str(finishes.keys()))
				return false
		if not textured:
			return false
		print("CAST ",key," ",actor.get_meta("studio_identity","missing")," ",token.unit_data.get("role")," ",actor.visible," pick=",picked==token," tex=",textured," center=",center)
	var show_cover := not capture.is_empty() and "--show-cover" in OS.get_cmdline_user_args()
	if not capture.is_empty() and not show_cover:
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture) != OK:
			return false
	for key: String in field._actor_models:
		var actor: Node3D = field._actor_models[key].model
		if not key.begins_with("p"):
			if actor.has_meta("studio_identity"):
				return false
			continue
		var token = scene._unit_tokens[key]
		token.hide()
		field.sync_environment_actor(scene._unit_tokens,key)
		if actor.visible:
			return false
		token.show()
		var start: Vector2 = token.position
		var start_3d := actor.position
		var step: Vector2 = field.cell_to_world(Vector2i(1,0))-field.cell_to_world(Vector2i.ZERO)
		token.play_action("move",start+step)
		field.sync_environment_actor(scene._unit_tokens,key)
		var player: AnimationPlayer = field.actor_animation_player(key)
		var driver: Node = actor.get_meta("studio_driver")
		driver.sync_pose()
		if not check_carry(driver):
			return false
		var planted := foot_point(driver,"L")
		var drift := 0.
		var sleeve := PackedFloat32Array()
		for i in range(1,9):
			token.position = start+step*(i/32.)
			field.sync_environment_actor(scene._unit_tokens,key)
			driver.sync_pose()
			if actor.get_meta("studio_identity") in ["rook","oracle","null"]:
				if not driver.shoulders.has("L"):
					return false
				var panels: Array = driver.shoulders.L
				if panels.size() != (2 if actor.get_meta("studio_identity") == "rook" else 1):
					return false
				var value := -1.
				for panel: MeshInstance3D in panels:
					var weight := panel.get_blend_shape_value(panel.find_blend_shape_by_name("ReachL"))
					if not is_finite(weight) or (value != -1. and not is_equal_approx(value,weight)):
						return false
					value = weight
				sleeve.append(value)
			drift = maxf(drift,planted.distance_to(foot_point(driver,"L")))
		if not sleeve.is_empty():
			sleeve.sort()
			print("SLEEVE_RANGE ",actor.get_meta("studio_identity")," ",sleeve[0]," ",sleeve[-1])
			if sleeve[-1]-sleeve[0] < .01:
				push_error("Static sleeve during stride for "+key)
				return false
		print("PLANTED ",key," ",drift)
		if drift > .002:
			return false
		if not actor.visible or player.assigned_animation != "Walk" or not actor.position.is_equal_approx(start_3d+Vector3.RIGHT*.25) or actor.basis.z.dot(Vector3.RIGHT) < .99:
			push_error("Wrong stride "+key+" "+str(actor.position-start_3d)+" "+str(actor.basis.z))
			return false
		token.position = start
		token.play_action("idle")
		field.sync_environment_actor(scene._unit_tokens,key)
		if actor.position.distance_to(start_3d) > .001 or player.assigned_animation != "Idle":
			return false
		print("MOVE_RETURN ",key)
		player.advance(0)
		driver.sync_pose()
		if not check_carry(driver):
			return false
		for turn in [1,-1]:
			for fps in [0,30,60]:
				if not check_route(scene,key,driver,step,turn,fps):
					return false
		var rest := {}
		if not driver is Robot:
			for label in ["Head","ForearmL","ForearmR"]:
				var index: int = driver.target.find_bone(label)
				rest[index] = driver.target.get_bone_global_pose(index)
		token.sync_defend_pose(true)
		field.sync_environment_actor(scene._unit_tokens,key)
		if player.assigned_animation != "CoverStudy":
			push_error("Missing cover clip "+key+" "+player.assigned_animation)
			return false
		player.advance(0)
		driver.sync_pose()
		for index: int in rest:
			var start_pose: Transform3D = rest[index]
			var first_pose: Transform3D = driver.target.get_bone_global_pose(index)
			if first_pose.origin.distance_to(start_pose.origin) > .001 or not first_pose.basis.is_equal_approx(start_pose.basis):
				push_error("Cover entry jump "+key+" "+driver.target.get_bone_name(index))
				return false
		player.advance(player.current_animation_length+.05)
		driver.sync_pose()
		if player.assigned_animation != "CoverStudy" or player.is_playing():
			push_error("Cover playback "+key+" "+player.assigned_animation+" playing="+str(player.is_playing()))
			return false
		var robot: bool = Robot.MODELS.has(actor.get_meta("studio_identity"))
		var height: float = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
		if not check_carry(driver):
			return false
		if height > .6:
			push_error("Cover not held "+key+" "+str(height))
			return false
		if not check_impact(scene,key,driver,player,true):
			return false
		token.sync_defend_pose(false)
		field.sync_environment_actor(scene._unit_tokens,key)
		var standing := height
		for i in 7:
			player.advance(.05)
			driver.sync_pose(.05)
			if not robot and not check_fold(driver,1.-smoothstep(0.,.3,(i+1)*.05)):
				push_error("Coat recovery failed "+key)
				return false
			var previous := standing
			standing = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
			if standing-previous > .09 or standing-previous < -.02:
				push_error("Abrupt cover recovery "+key)
				return false
		if player.assigned_animation != "Idle" or standing-height < .15:
			push_error("Cover recovery "+key+" "+player.assigned_animation+" height="+str(standing)+" from="+str(height))
			return false
		print("COVER_RETURN ",key)
		if not check_impact(scene,key,driver,player,false):
			return false
		if not robot:
			print("COAT_RETURN ",key)
	if show_cover:
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture) != OK:
			return false
		for i in scene.player_units.size():
			var key := "p%d"%i
			scene._unit_tokens[key].play_action("cover")
			field.sync_environment_actor(scene._unit_tokens,key)
			var clip: AnimationPlayer = field.actor_animation_player(key)
			clip.advance(clip.current_animation_length+.05)
			field._actor_models[key].model.get_meta("studio_driver").sync_pose()
		await RenderingServer.frame_post_draw
		if scene.get_tree().root.get_texture().get_image().save_png(capture.get_basename()+"-cover.png") != OK:
			return false
	if not capture.is_empty() and "--show-stride" in OS.get_cmdline_user_args():
		if not await capture_stride(scene,capture):
			return false
	print("NATIVE_CAST_PASS")
	return true

static func check_fold(driver: Node, expected: float) -> bool:
	if driver.coat_folds.is_empty():
		return false
	for part: MeshInstance3D in driver.coat_folds:
		if absf(part.get_blend_shape_value(driver.coat_folds[part])-expected) > .0001:
			return false
	return true

static func check_route(scene, key: String, driver: Node, step: Vector2, turn: int, fps: int) -> bool:
	var field = scene._battlefield
	var token = scene._unit_tokens[key]
	var actor := driver.get_parent()
	var start: Vector2 = token.position
	var across: Vector2 = field.cell_to_world(Vector2i(0,1))-field.cell_to_world(Vector2i.ZERO)
	var route: Array[Vector2] = [start+step,start+step+across*turn]
	token.move_route(route,token.unit_data)
	var tween: Tween = token._moving
	tween.pause()
	var peak := 0.
	var slip := 0.
	var anchor := Vector3.ZERO
	var heading := 0.
	var dt := .13/32. if fps == 0 else 1./fps
	var contacts := {}
	var drift := 0.
	for i in range(ceili(.26/dt)+1):
		tween.custom_step(.000001 if i==0 else dt)
		field.sync_environment_actor(scene._unit_tokens,key)
		driver.player.advance(0)
		driver.sync_pose()
		if not check_carry(driver):
			return false
		if i>0:
			peak = maxf(peak,absf(angle_difference(heading,actor.rotation.y)))
		heading = actor.rotation.y
		var progress := i*dt/.13
		if progress >= .25 and progress <= 1.75:
			for contact in [0,1,2]:
				if absf(progress-(.5+contact*.5)) > .250001:
					continue
				var side := "L" if contact == 1 else "R"
				var heel := foot_point(driver,side)
				var toe := heel+foot_forward(driver,side)*.18
				if not contacts.has(contact):
					contacts[contact] = [heel,toe]
				drift = maxf(drift,heel.distance_to(contacts[contact][0]))
				drift = maxf(drift,toe.distance_to(contacts[contact][1]))
		if progress >= 1.75 and anchor == Vector3.ZERO:
			anchor = foot_point(driver,"L")
		if progress >= 1.75:
			slip = maxf(slip,anchor.distance_to(foot_point(driver,"L")))
	print("ROUTE_STOP ",key," ",turn," ",fps," ",drift," ",peak," ",slip," ",heading," ",driver.player.assigned_animation)
	if drift > .002 or peak > .14*dt*32./.13 or slip > .002 or actor.basis.z.dot(Vector3.BACK)*turn<.999 or driver.player.assigned_animation != "Idle":
		return false
	token.position = start
	field.sync_environment_actor(scene._unit_tokens,key)
	return true

static func foot_forward(driver: Node, side: String) -> Vector3:
	if driver is Robot:
		return driver.parts["Foot"+side].global_basis.z.normalized()
	var index: int = driver.target.find_bone("Foot"+side)
	var frame: Basis = driver.target.get_bone_global_pose(index).basis*driver.target.get_bone_global_rest(index).basis.inverse()
	return (driver.target.global_basis*frame).z.normalized()

static func foot_point(driver: Node, side: String) -> Vector3:
	if driver is Robot:
		return driver.parts["Foot"+side].to_global(Vector3(0,-.064,0))
	var index: int = driver.target.find_bone("Foot"+side)
	var pose: Transform3D = driver.target.get_bone_global_pose(index)
	return driver.target.to_global(pose.origin - pose.basis*driver.target.get_bone_global_rest(index).basis.inverse()*Vector3(0,.071,0))

static func check_impact(scene, key: String, driver: Node, player: AnimationPlayer, defended: bool) -> bool:
	var token = scene._unit_tokens[key]
	var field = scene._battlefield
	var robot := driver is Robot
	var pelvis: float = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
	var head: Node3D = driver.parts.Helmet if robot else null
	var start: Vector3 = head.global_position if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Head")).origin
	var feet := {"L":foot_point(driver,"L"),"R":foot_point(driver,"R")}
	var finger: float = driver.hinges.Digit3L.rotation.z if robot else 0.
	var drift := 0.
	token.play_action("hit")
	field.sync_environment_actor(scene._unit_tokens,key)
	if player.assigned_animation != "Hit":
		return false
	var length := player.current_animation_length
	var excursion := 0.
	for i in 32:
		player.advance(length/32. if i else 0.)
		driver.sync_pose()
		if not robot and not check_fold(driver,1. if defended else 0.):
			push_error("Coat moved during impact "+key)
			return false
		var current: Vector3 = head.global_position if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Head")).origin
		excursion = maxf(excursion,current.distance_to(start))
		for side in feet:
			drift = maxf(drift,foot_point(driver,side).distance_to(feet[side]))
		if defended:
			var y: float = driver.parts.Pelvis.position.y if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Pelvis")).origin.y
			if absf(y-pelvis) > .002:
				push_error("Lost cover during impact "+key)
				return false
		if i == 7 and not robot and driver.face.get_blend_shape_value(driver.blink_index) < .95:
			return false
		if robot:
			# A free fist closes on impact. A hand around the carbine must
			# maintain the original bend and both weapon contacts instead.
			if driver.shared_grip():
				if finger < 1. or absf(driver.hinges.Digit3L.rotation.z-finger) > .01 or not check_carry(driver):
					push_error("Lost two-hand grip during impact "+key)
					return false
			elif i == 7 and absf(driver.hinges.Digit3L.rotation.z) > .01:
				return false
	player.advance(length/32.+.01)
	field.sync_environment_actor(scene._unit_tokens,key)
	player.advance(0)
	driver.sync_pose()
	var restored: Vector3 = head.global_position if robot else driver.target.get_bone_global_pose(driver.target.find_bone("Head")).origin
	print("IMPACT ",key," ",defended," ",player.assigned_animation," ",excursion," ",restored.distance_to(start))
	var floor_y: float = driver.get_parent().global_position.y
	if drift > .002 or absf(feet.L.y-floor_y) > .002 or absf(feet.R.y-floor_y) > .002:
		push_error("Impact foot contact "+key+" "+str(feet)+" drift="+str(drift))
		return false
	if player.assigned_animation != ("CoverStudy" if defended else "Idle") or excursion < .025 or restored.distance_to(start) > .04:
		return false
	if not robot and driver.face.get_blend_shape_value(driver.blink_index) > .001:
		return false
	if robot and absf(driver.hinges.Digit3L.rotation.z-finger) > .1:
		return false
	return true


static func check_carry(driver: Node) -> bool:
	var prop: Node3D = driver.carry
	if not prop or not prop.visible or not prop.transform.is_equal_approx(driver.arrival_transform) or not prop.basis.is_conformal():
		push_error("Missing or distorted tactical prop")
		return false
	var palm: Vector3
	if driver is Robot:
		var anchor := Vector3(0,-Robot.GRIP_REACH if driver.shared_grip() else -.415,0)
		palm = driver.parts.ForearmR.to_global(anchor)
		if driver.shared_grip():
			var support: Vector3 = driver.parts.ForearmL.to_global(anchor)
			if support.distance_to(prop.to_global(Vector3(0,0,.225))) > .002:
				push_error("Robot support hand drifted from carbine")
				return false
	else:
		var arm: int = driver.target.find_bone("ForearmR")
		var pose: Transform3D = driver.target.get_bone_global_pose(arm)
		palm = driver.target.to_global(pose * driver.target.get_bone_global_rest(arm).affine_inverse() * Vector3(-.434,1.052,.204))
		if not driver.action_visual and prop.get_meta("item_id") in ["plasma_carbine","sniper_rifle","gravity_lance","pulse_rifle","arc_caster","flamethrower","combat_shotgun"]:
			var left: int = driver.target.find_bone("ForearmL")
			var skin: Transform3D = driver.target.get_bone_global_pose(left)*driver.target.get_bone_global_rest(left).affine_inverse()
			var support: Vector3 = driver.target.to_global(skin*Vector3(.434,1.052,.204))
			if support.distance_to(prop.to_global(Vector3(0,0,.225))) > .002:
				push_error("Free hand drifted from "+str(prop.get_meta("item_id")))
				return false
	if prop.global_position.distance_to(palm) > .002:
		push_error("Tactical prop separated from palm "+str(prop.global_position.distance_to(palm)))
		return false
	return true


## Sample the lead approaching the camera via a real movement tween. Run
## after the checks above so rendering frames cannot alter their timing.
static func capture_stride(scene, capture: String) -> bool:
	var field = scene._battlefield
	var token = scene._unit_tokens["p0"]
	var actor: Node3D = field._actor_models["p0"].model
	var driver: Node = actor.get_meta("studio_driver")
	var start: Vector2 = token.position
	var step: Vector2 = field.cell_to_world(Vector2i(0,1))-field.cell_to_world(Vector2i.ZERO)
	var route: Array[Vector2] = [start+step]
	token.sync_defend_pose(false)
	token.play_action("idle")
	field.sync_environment_actor(scene._unit_tokens,"p0")
	driver.player.advance(.4)
	driver.sync_pose(.4)
	token.move_route(route,token.unit_data)
	var tween: Tween = token._moving
	tween.pause()
	var origin: Vector2 = scene._camera.position
	if "--detail" in OS.get_cmdline_user_args():
		# No finite player cap. Move three more zoom factors into the torso
		# using the same zoom path, then follow the native movement tween.
		var bounds: Rect2 = field.actor_body_canvas_rect(token)
		if not bounds.has_area():
			return false
		var focus := bounds.get_center()-Vector2(0,bounds.size.y*.23)
		var center: Vector2 = origin+(focus-scene.size*.5)/scene._camera.zoom
		var before: float = scene._camera.zoom.x
		scene._zoom_at(scene.size*.5,3.)
		scene._refresh_native_camera_resolution()
		if scene._camera.zoom.x < before*2.99:
			push_error("Could not zoom past whole-body framing")
			return false
		origin = center
		print("DETAIL_ZOOM ",before," -> ",scene._camera.zoom.x)
	for frame in range(1,9):
		tween.custom_step(.13/8.)
		field.sync_environment_actor(scene._unit_tokens,"p0")
		driver.player.advance(0)
		driver.sync_pose()
		if driver is Robot and not check_carry(driver):
			return false
		scene._camera.position = origin+(token.position-start)
		if "--inspect-grip" in OS.get_cmdline_user_args():
			var grip: Vector3 = driver.carry.to_global(Vector3(0,.04,.113))
			scene._camera.position = field.to_global(field._environment_point_to_world(grip))
		scene._camera.force_update_scroll()
		if frame == 4 and (driver.player.assigned_animation != "Walk" or actor.basis.z.z < .99):
			push_error("Missing front-facing stride")
			return false
		await RenderingServer.frame_post_draw
		var path := capture.get_basename()+"-walk%d.png"%frame
		if scene.get_tree().root.get_texture().get_image().save_png(path) != OK:
			return false
	print("STRIDE_CAPTURE ",actor.get_meta("studio_identity")," 8")
	return true
