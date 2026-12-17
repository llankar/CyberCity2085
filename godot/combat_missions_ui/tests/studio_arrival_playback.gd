extends SceneTree

const RobotProfiles = preload("res://scripts/studio_tactical_robot.gd")

func _initialize() -> void:
	run.call_deferred()

func robot_prop_bounds(prop: Node3D, source: Skeleton3D) -> AABB:
	var bounds := AABB()
	for piece: MeshInstance3D in prop.find_children("*","MeshInstance3D",true,false):
		var pose := source.global_transform.affine_inverse()*piece.global_transform
		var box := pose*piece.get_aabb()
		bounds = bounds.merge(box) if bounds.has_volume() else box
	return bounds

func human_framed(intro, safe: Rect2) -> bool:
	var rig: Skeleton3D = intro.driver.target
	for label: String in ["FootL","FootR","Head"]:
		var bone := rig.find_bone(label)
		var pose := rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()
		var pattern := "Lock*" if label == "Head" else "Sole"+label.right(1)
		var pieces := intro.driver.studio_model.find_children(pattern,"MeshInstance3D",true,false) as Array
		if pieces.is_empty():
			push_error("Missing "+pattern)
			return false
		for mesh: MeshInstance3D in pieces:
			for i in 8:
				var point := pose*mesh.mesh.get_aabb().get_endpoint(i)
				var pixel: Vector2 = intro.camera.unproject_position(point)
				if not safe.has_point(pixel):
					push_error("Cropped "+label+" at "+str(pixel)+" time "+str(intro.elapsed))
					return false
	return true

func run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await process_frame
	await process_frame
	var intro = scene.get_node_or_null("StudioArrival")
	if "--expect-bypass" in args:
		if intro == null and scene.can_process() and scene.battle_started:
			print("ARRIVAL_BYPASS")
			quit()
		else:
			quit(1)
		return
	if intro == null or scene.can_process():
		push_error("Missing or non-exclusive arrival")
		quit(1)
		return
	var map_key := str(scene.handoff.get("map",{}).get("key",""))
	var needs_tiles := map_key in ["city-district-city-district-tech-market","city-plaza-city-exterior-corporate-plaza",
		"wasteland-waste-wasteland-inner-04-bunker-command-post","wasteland-waste-wasteland-inner-05-looted-vault",
		"city-interior-city-interior-medical-clinic",
		"city-interior-cybercity-inner-13-warehouse-floor",
		"city-interior-cybercity-inner-03-research-lab","city-interior-cybercity-inner-06-blacksite-lab",
		"city-interior-city-interior-server-room","city-interior-cybercity-inner-05-server-room",
		"city-interior-city-interior-corporate-lobby",
		"city-transit-city-transit-metro-interchange","city-industrial-city-industrial-power-substation",
		"city-interior-city-interior-command-deck","city-interior-cybercity-inner-07-corporate-lobby",
		"wasteland-waste-wasteland-inner-06-abandoned-safehouse","wasteland-waste-wasteland-inner-01-abandoned-safehouse"]
	var pavement: MeshInstance3D = intro.apron
	if needs_tiles != is_instance_valid(pavement):
		push_error("Unexpected pavement selection on " + map_key)
		quit(1)
		return
	var actor: Node3D = intro.actor
	var name_tag: String = actor.get_meta("studio_identity")
	var carry: Node3D = intro.driver.carry
	if not carry or carry.visible:
		push_error("Tactical accessory must be hidden during the arrival")
		quit(1)
		return
	var prop: Node3D = intro.guest_prop
	if not prop or not intro.driver.arrival or prop.get_child_count() == 0 or prop.get_meta("item_id") != carry.get_meta("item_id"):
		quit(1)
		return
	var shell := prop.get_node_or_null("ArcShell") as MeshInstance3D
	if not shell or not shell.is_visible_in_tree() or prop.get_child_count() != 1 or shell.mesh.get_surface_count() != 1:
		push_error("Missing rigid arrival silhouette")
		quit(1)
		return
	if name_tag == "rook" and intro.driver.hand_props.visible:
		push_error("Overlapping catalogue and arrival props")
		quit(1)
		return
	print("ARRIVAL_SHELL ",name_tag)
	if not RobotProfiles.MODELS.has(name_tag) and intro.driver.curl_meshes.size() < 2:
		push_error("Missing glove pose")
		quit(1)
		return
	print("ARRIVAL_LEAD ",name_tag)
	if "--check-divider" in args:
		var count := 0
		for mesh: MeshInstance3D in scene._battlefield._environment_view.find_children("*","MeshInstance3D",true,false):
			var mat := mesh.material_override as ShaderMaterial
			if mat and mat.shader == preload("res://shaders/freeway_divider.gdshader"):
				if mesh.name not in ["upper_bridge_west_rail", "lower_bridge_east_rail"] or mat.get_shader_parameter("half_size") != mesh.get_aabb().size*.5:
					quit(1)
					return
				count += 1
		print("FREEWAY_DIVIDERS ",count)
	if "--check-cast" in args:
		var count := 0
		for i in scene.player_units.size():
			var entry: Dictionary = scene._battlefield._actor_models.get("p%d"%i,{})
			var profile: String = scene.player_units[i].get("studio_profile",scene.player_units[i].name.to_lower())
			if not profile.is_empty() and not entry.is_empty() and entry.model.get_meta("studio_identity","") == profile and not entry.token.model_body_visible:
				count += 1
		print("CAST_PRESENT ",count)
	var before: Transform3D = intro.original
	var units: Array = scene.player_units.duplicate(true)
	var enemies: Array = scene.enemy_units.duplicate(true)
	var camera := scene._camera as Camera2D
	var framing := camera.transform
	var replaced: Array = intro.hidden.duplicate()
	var wreck: MeshInstance3D = intro.wreck
	if intro.downtown:
		var pieces := replaced.filter(func(node): return node.name.begins_with("Stripped car "))
		if not wreck or pieces.size() != 16 or not intro.street:
			push_error("Missing downtown car replacement")
			quit(1)
			return
		var bounds: AABB = wreck.global_transform * wreck.get_aabb()
		if absf(bounds.position.y+.025) > .001:
			push_error("Floating car")
			quit(1)
			return
	var cutaways: Array = intro.tactical_cutaways.duplicate()
	if "--check-facade" in args:
		var facade := false
		for group: Node3D in cutaways:
			if group.name == "Occludable_west_north_building" and group.visible:
				facade = true
		if not facade:
			push_error("Riot Square facade missing during arrival")
			quit(1)
			return
	var start: Vector3 = actor.position
	var max_distance := 0.0
	var grounded := false
	var planted_heading := Vector3.ZERO
	var turn_angle := 0.0
	var expression = intro.expression
	var blinked := false
	var glanced := false
	if (expression == null) != (RobotProfiles.MODELS.has(name_tag)):
		push_error("Wrong arrival expression for "+name_tag)
		quit(1)
		return
	var frame := 0
	var floor_rays := 0
	var contacts: Array = intro.contacts.patches.duplicate()
	var lifted := false
	var record := args.find("--record")
	var record_reveal := record >= 0 and "--record-reveal" in args
	var geometry: PackedVector3Array = shell.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var area := Rect2()
	var shell_frames := 0
	var last_draw := -1
	var skip_frame := 72 if "--skip-glance" in args else 10
	var skip := "--skip" in args or "--skip-glance" in args
	# Keep physical keyboard/controller input out of unattended recordings.
	if record >= 0 and not skip:
		intro.set_process_input(false)
	while is_instance_valid(intro) and not intro.finished:
		if not prop.transform.is_equal_approx(intro.driver.arrival_transform) or not prop.basis.is_conformal():
			push_error("Arrival shell drift or shear")
			quit(1)
			return
		if "--check-divider" in args and intro.freeway and name_tag == "null":
			var skeleton: Skeleton3D = intro.driver.target
			var bone := skeleton.find_bone("ForearmL")
			var skin := skeleton.get_bone_global_pose(bone)*skeleton.get_bone_global_rest(bone).affine_inverse()
			var palm := skeleton.to_global(skin*Vector3(.434,1.052,.204))
			var frame_area := Rect2(24,24,1872,1032)
			for point in [palm,prop.global_position]:
				if not frame_area.has_point(intro.camera.unproject_position(point)):
					push_error("Freeway hand outside shot at "+str(frame))
					quit(1)
					return
		if "--check-footfall" in args and intro.elapsed >= .4 and intro.elapsed <= .8:
			var safe := Rect2(24,24,1872,1032)
			if not RobotProfiles.MODELS.has(name_tag) and not human_framed(intro,safe):
				quit(1)
				return
			for label in (["FootL","FootR","Helmet"] if RobotProfiles.MODELS.has(name_tag) else []):
				var joint: Node3D = intro.driver.parts[label]
				for mesh: MeshInstance3D in joint.find_children("*","MeshInstance3D",true,false):
					for i in 8:
						var vertex := mesh.to_global(mesh.get_aabb().get_endpoint(i))
						if not safe.has_point(intro.camera.unproject_position(vertex)):
							push_error("Cropped robot opening "+label+" at "+str(frame))
							quit(1)
							return
			print("FULL_FIGURE ",frame)
		if contacts.size() != 2:
			push_error("Missing foot contacts")
			quit(1)
			return
		for patch: MeshInstance3D in contacts:
			var alpha: float = patch.material_override.albedo_color.a
			var gap := patch.global_position.y - actor.global_position.y
			if absf(gap-.006) > .001 or patch.global_position.distance_to(actor.global_position) > .82:
				push_error("Foot contact detached from performer")
				quit(1)
				return
			if intro.elapsed > 3.35 and alpha < .65:
				push_error("Weak contact after settling "+str(alpha))
				quit(1)
				return
			if alpha < .45:
				lifted = true
		if RobotProfiles.MODELS.has(name_tag):
			var forearm: Node3D = intro.driver.parts.ForearmR
			var source: Skeleton3D = intro.driver.source
			var reach := RobotProfiles.GRIP_REACH if intro.driver.shared_grip() else .415
			var palm := source.to_local(forearm.to_global(Vector3(0,-reach,0)))
			if intro.driver.shared_grip():
				var hand: Vector3 = intro.driver.parts.ForearmL.to_global(Vector3(0,-reach,0))
				if hand.distance_to(prop.to_global(Vector3(0,0,.225))) > .002:
					push_error("Detached support hand in robot arrival")
					quit(1)
					return
			var bounds := robot_prop_bounds(prop,source)
			# Check overlap and enough exposed silhouette for the side shot.
			if not bounds.has_point(palm) or bounds.end.z-palm.z < .22:
				push_error("Detached or buried robot prop")
				quit(1)
				return
		var lateral := Vector3.UP.cross(intro.forward)
		var offset: Vector3 = intro.camera.position - actor.position
		if lateral.dot(offset) * lateral.dot(actor.position) < -.001:
			push_error("Camera points across the route towards the outer map edge")
			quit(1)
			return
		max_distance = maxf(max_distance,actor.position.distance_to(start))
		if expression:
			if expression.face.get_blend_shape_value(expression.blink) > .95:
				blinked = true
			if intro.elapsed > 2.88 and intro.elapsed < 2.94:
				glanced = true
				if name_tag in ["null","longshot","rook","oracle"]:
					if expression.concentration < 0 or expression.face.get_blend_shape_value(expression.concentration) < .55:
						push_error("Missing concentration during glance for "+name_tag)
						quit(1)
						return
					print("ARRIVAL_FOCUS ",name_tag)
				for eye: int in expression.eyes:
					if expression.rig.get_bone_pose_rotation(eye).angle_to(expression.eyes[eye]) < .12:
						push_error("Missing eye movement before the turn")
						quit(1)
						return
		if "--check-shell" in args:
			if geometry.is_empty():
				quit(1)
				return
			for vertex in geometry:
				var pixel: Vector2 = intro.camera.unproject_position(shell.to_global(vertex))
				if not Rect2(24,24,1872,1032).has_point(pixel):
					push_error("Cropped accessory at %d, pixel %s" % [frame,pixel])
					quit(1)
					return
				area = area.expand(pixel) if area.position != Vector2.ZERO else Rect2(pixel,Vector2.ZERO)
			shell_frames += 1
		if "--check-border" in args:
			var lens: Camera3D = intro.camera
			for corner in [Vector2.ZERO,Vector2(1920,0),Vector2(0,1080),Vector2(1920,1080)]:
				var hit = Plane(Vector3.UP,0).intersects_ray(lens.global_position,lens.project_ray_normal(corner))
				if hit == null or absf(hit.x) > scene._battlefield.GRID_COLS*.5 or absf(hit.z) > scene._battlefield.GRID_ROWS*.5:
					push_error("Off-set corner "+str(hit)+" at "+str(frame))
					quit(1)
					return
				floor_rays += 1
		if intro.elapsed >= 3.35:
			var left: Vector3
			var right: Vector3
			var heading: Vector3
			if RobotProfiles.MODELS.has(name_tag):
				heading = intro.driver.parts.Helmet.global_basis.z.normalized()
				left = intro.driver.parts.FootL.global_position
				right = intro.driver.parts.FootR.global_position
			else:
				var rig: Skeleton3D = intro.driver.target
				heading = rig.get_bone_global_pose(rig.find_bone("Head")).basis.z.normalized()
				left = rig.get_bone_global_pose(rig.find_bone("FootL")).origin
				right = rig.get_bone_global_pose(rig.find_bone("FootR")).origin
			if absf(left.y-right.y) > .005 or not actor.position.is_equal_approx(intro.end):
				push_error("Unbalanced arrival "+str(left)+" "+str(right))
				quit(1)
				return
			if not grounded:
				planted_heading = heading
			if intro.elapsed < 3.84:
				turn_angle = maxf(turn_angle,planted_heading.angle_to(heading))
			grounded = true
		if record >= 0:
			await RenderingServer.frame_post_draw
			last_draw = Engine.get_frames_drawn()
			if root.get_texture().get_image().save_png(args[record+1]+("%03d.png"%frame)) != OK:
				quit(1)
				return
		if skip and frame == skip_frame:
			var event := InputEventKey.new()
			event.keycode = KEY_ESCAPE
			event.pressed = true
			root.push_input(event)
		frame += 1
		await process_frame
	# Recording has already waited for the final draw. A second idle
	# frame here would drop the first brightening frame from the movie.
	if not record_reveal:
		await process_frame
	if is_instance_valid(contacts[0]) or is_instance_valid(contacts[1]) or (not skip and not lifted):
		push_error("Contact shadows persisted or never softened on the swing")
		quit(1)
		return
	if expression:
		if (not skip or skip_frame == 72) and not (blinked and glanced):
			push_error("Incomplete expression")
			quit(1)
			return
		for eye: int in expression.eyes:
			if not expression.rig.get_bone_pose_rotation(eye).is_equal_approx(expression.eyes[eye]):
				push_error("Gaze leaked into the tactical pose")
				quit(1)
				return
		if not is_equal_approx(expression.face.get_blend_shape_value(expression.blink),expression.initial_blink) or not is_equal_approx(expression.face.get_blend_shape_value(expression.concern),expression.initial_concern):
			push_error("Expression leaked into combat")
			quit(1)
			return
		if expression.skin and expression.skin.get_shader_parameter("lid_closure") != expression.initial_lid:
			push_error("Lid shader state leaked into combat")
			quit(1)
			return
		if expression.concentration >= 0 and not is_equal_approx(expression.face.get_blend_shape_value(expression.concentration),expression.initial_concentration):
			push_error("Focus leaked into combat")
			quit(1)
			return
	if "--check-shell" in args:
		print("SHELL_AREA ",shell_frames," ",area," ",area.end)
	if is_instance_valid(prop):
		push_error("Cinematic prop leaked into combat")
		quit(1)
		return
	if pavement and pavement.material_overlay != null:
		push_error("Pavement persisted after arrival")
		quit(1)
		return
	if actor.transform != before or scene.player_units != units or scene.enemy_units != enemies or not scene.can_process():
		push_error("Gameplay state changed")
		quit(1)
		return
	for group: Node3D in cutaways:
		if group.visible:
			push_error("Tactical cutaway not restored "+group.name)
			quit(1)
			return
	for node: Node3D in replaced:
		if not node.visible:
			push_error("Visibility not restored "+node.name)
			quit(1)
			return
	if is_instance_valid(wreck):
		push_error("Cinematic wreck leaked into combat")
		quit(1)
		return
	if not carry.visible or not carry.basis.is_conformal():
		push_error("Tactical accessory did not replace the arrival mesh")
		quit(1)
		return
	if not camera.transform.is_equal_approx(framing) or actor.get_meta("studio_driver").arrival:
		push_error("Framing or pose was not restored")
		quit(1)
		return
	if not skip and (turn_angle < .055 or turn_angle > .35):
		push_error("Missing or excessive settling turn "+str(turn_angle))
		quit(1)
		return
	if (skip and abs(frame-skip_frame) > 3) or (not skip and (frame < 96 or not grounded)) or max_distance < .01:
		push_error("Unexpected playback "+str(frame))
		quit(1)
		return
	if "--check-border" in args:
		print("ARRIVAL_FLOOR_RAYS ",floor_rays)
	print("PLAYBACK_RETURN ",frame," ",max_distance)
	var overlay = scene.get_node_or_null("ArrivalReveal")
	if skip and overlay:
		push_error("Skipped arrival still covers the board")
		quit(1)
		return
	if not skip:
		var previous_alpha := 1.
		var visible_frames := 0
		for i in 10:
			if is_instance_valid(overlay):
				var curtain: ColorRect = overlay.get_child(0)
				if not scene.can_process() or curtain.mouse_filter != Control.MOUSE_FILTER_IGNORE or curtain.color.a > previous_alpha:
					push_error("Board reveal interrupted gameplay or reversed")
					quit(1)
					return
				previous_alpha = curtain.color.a
				if previous_alpha > .01 and previous_alpha < .99:
					visible_frames += 1
			if record_reveal:
				await RenderingServer.frame_post_draw
				if Engine.get_frames_drawn() != last_draw+1:
					push_error("Missing reveal frame")
					quit(1)
					return
				last_draw += 1
				if root.get_texture().get_image().save_png(args[record+1]+("%03d.png"%(frame+i))) != OK:
					quit(1)
					return
			await process_frame
		if is_instance_valid(overlay) or visible_frames < 3 or previous_alpha > .1:
			push_error("Incomplete board reveal "+str(visible_frames)+" "+str(previous_alpha))
			quit(1)
			return
		print("BOARD_REVEALED")
	if "--verify-tactical" in args:
		if not await preload("res://tests/studio_native_cast.gd").verify(scene):
			quit(1)
			return
	quit()
