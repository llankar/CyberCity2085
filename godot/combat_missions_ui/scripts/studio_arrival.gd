extends CanvasLayer

const RobotProfiles = preload("res://scripts/studio_tactical_robot.gd")
## In-engine arrival. Only the presentation nodes move. No token, unit
## dictionary, turn, AP or tactical camera is advanced by this shot.
const DURATION := 4.2
var field
var mission
var actor: Node3D
var driver: Node
var expression: RefCounted
var player: AnimationPlayer
var camera: Camera3D
var view: SubViewport
var contacts: RefCounted
var fade: ColorRect
var old_mode: int
var old_update: SubViewport.UpdateMode
var sun: DirectionalLight3D
var old_opacity: float
var session_clock := 0.0
var original: Transform3D
var hidden: Array[Node3D] = []
var planting := preload("res://scripts/studio_planting.gd").new()
var industrial := preload("res://scripts/studio_industrial.gd").new()
var apron: MeshInstance3D
var feeder: Array[MeshInstance3D] = []
var window_positions := {}
var street: MeshInstance3D
var dressed: Array[MeshInstance3D] = []
var cushion_sources := {}
var furniture_bases: Array[MeshInstance3D] = []
var dressed_surfaces: Dictionary = {}
var foundations: Array[MeshInstance3D] = []
var market_deck: MeshInstance3D
var tactical_cutaways: Array[Node3D] = []
var start: Vector3
var end: Vector3
var forward: Vector3
var side := 1.0
var elapsed := 0.0
var finished := false
var guest_prop: Node3D
var previous_clip: StringName
var previous_time := 0.0
var lower_arc := 0.
var bridge_sweep := false
var opening_scale := 1.
var freeway := false
var overpass := false
var flooded := false
var wet_surfaces: Array[ShaderMaterial] = []
var scavenger := false
var downtown := false
var west_market := false
var wreck: MeshInstance3D
var stall_parts: Array[MeshInstance3D] = []

func begin(scene: Node) -> bool:
	mission = scene
	if scene.handoff.has("resume_snapshot") or scene.handoff.get("accessibility",{}).get("reduced_motion",false):
		return false
	field = scene._battlefield
	if not scene.visual_mode or not field.has_environment_model():
		return false
	field.sync_environment_actors(scene._unit_tokens,"p%d"%scene.active_player_index)
	# Stable across saves. Scan cyclically when the first slot is unavailable.
	var count: int = scene.player_units.size()
	if count == 0:
		return false
	var first := str(scene.handoff.get("map",{}).get("key","")).hash() % count
	for offset in count:
		var i := (first+offset)%count
		var entry: Dictionary = field._actor_models.get("p%d"%i,{})
		if entry.is_empty() or not entry.model.visible or not entry.model.has_meta("studio_identity"):
			continue
		var candidate: AnimationPlayer = entry.model.get_meta("animation_player")
		if candidate.assigned_animation.is_empty() or not candidate.has_animation("Walk"):
			continue
		var route := entry_route(scene.player_units[i].position)
		if route != Vector2i.ZERO and (not actor or route.length_squared() > 1):
			actor = entry.model
			forward = -Vector3(route.x,0,route.y).normalized()
			start = actor.position+Vector3(route.x,0,route.y)
			# Keep a single-cell route only if nobody has a full stride.
			if route.length_squared() > 1:
				break
	if not actor:
		return false
	var distance := start.distance_to(actor.position)
	driver = actor.get_meta("studio_driver")
	player = actor.get_meta("animation_player")
	original = actor.transform
	# The native grid is centred at the origin. Put the lens on the
	# outside of the route so the background extends into the level.
	side = -1.0 if Vector3.UP.cross(forward).dot(actor.position) < 0 else 1.0
	# Keep space in front of the performer at a dead-end spawn.
	end = actor.position-forward*minf(.72,distance*.3)
	previous_clip = player.assigned_animation
	previous_time = player.current_animation_position
	if driver.carry:
		guest_prop = driver.carry.duplicate() as Node3D
		guest_prop.name = "ArrivalProp"
		guest_prop.show()
		driver.source.add_child(guest_prop)
	name = "StudioArrival"
	camera = Camera3D.new()
	view = SubViewport.new()
	fade = ColorRect.new()
	old_mode = scene.process_mode
	scene.process_mode = Node.PROCESS_MODE_DISABLED
	process_mode = Node.PROCESS_MODE_ALWAYS
	layer = 110
	scene.add_child(self)
	var stage: SubViewport = field._environment_view
	old_update = stage.render_target_update_mode
	stage.render_target_update_mode = SubViewport.UPDATE_DISABLED
	# Keep the baked floor pattern readable beneath the moving cast shadow.
	for light in stage.get_children():
		if light is DirectionalLight3D and light.shadow_enabled:
			sun = light
			old_opacity = sun.shadow_opacity
			sun.shadow_opacity = minf(.4, old_opacity)
			break
	for entry: Dictionary in field._actor_models.values():
		if entry.model != actor:
			conceal(entry.model)
	conceal(stage.get_camera_3d().get_node("NativeFogOverlay"))
	# The travelling camera carries its own close-up lighting.
	conceal(stage.get_node("TacticalKey"))
	conceal(field._native_move_markers)
	view.world_3d = stage.find_world_3d()
	view.size = Vector2i(1920,1080)
	view.msaa_3d = Viewport.MSAA_4X
	view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(view)
	view.add_child(camera)
	camera.near = .045
	camera.make_current()
	# Keep the backdrop pass local to the travelling camera.
	var backdrop := MeshInstance3D.new()
	var screen := QuadMesh.new()
	screen.size = Vector2(2,2)
	backdrop.mesh = screen
	backdrop.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	backdrop.extra_cull_margin = 100
	var grade := ShaderMaterial.new()
	grade.shader = preload("res://shaders/studio_backdrop.gdshader")
	grade.render_priority = -100
	backdrop.material_override = grade
	camera.add_child(backdrop)
	var panel := TextureRect.new()
	panel.texture = view.get_texture()
	panel.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	panel.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	add_child(panel)
	panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var skip := Label.new()
	skip.text = "ESC   SKIP"
	skip.add_theme_color_override("font_color",Color("#bccacb"))
	skip.add_theme_constant_override("outline_size",5)
	skip.add_theme_font_size_override("font_size",15)
	add_child(skip)
	skip.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
	skip.position -= Vector2(32,26)
	add_child(fade)
	fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var fill := OmniLight3D.new()
	fill.light_color = Color("#ffdfcb")
	fill.light_energy = 2.45
	fill.omni_attenuation = 1.1
	fill.omni_range = 4
	fill.light_cull_mask = field.ACTOR_LIGHT_LAYER
	camera.add_child(fill)
	fill.position = Vector3(.85,.45,-.48)
	var rim := OmniLight3D.new()
	rim.light_color = Color("#85bafa")
	rim.light_energy = 1.25
	rim.omni_range = 2.8
	rim.light_cull_mask = field.ACTOR_LIGHT_LAYER
	camera.add_child(rim)
	rim.position = Vector3(-1.06,.61,-3.75)
	# Re-evaluate the scenery from the moving camera.
	for entry in field._occluders:
		if not entry.group.visible:
			tactical_cutaways.append(entry.group)
			entry.group.show()
	freeway = scene.handoff.get("map",{}).get("key","") == "city-exterior-city-exterior-elevated-freeway"
	overpass = scene.handoff.get("map",{}).get("key","") in [
		"wasteland-waste-wasteland-city-03-collapsed-overpass",
		"wasteland-waste-wasteland-city-08-collapsed-overpass"]
	flooded = scene.handoff.get("map",{}).get("key","") in [
		"wasteland-waste-wasteland-city-04-flooded-civic-square",
		"wasteland-waste-wasteland-city-09-flooded-civic-square"]
	scavenger = scene.handoff.get("map",{}).get("key","") == "wasteland-waste-wasteland-city-05-scavenger-plaza"
	west_market = scene.handoff.get("map",{}).get("key","") == "wasteland-waste-wasteland-city-07-burned-market-block"
	downtown = scene.handoff.get("map",{}).get("key","") in [
		"wasteland-waste-wasteland-city-01-ruined-downtown",
		"wasteland-waste-wasteland-city-06-ruined-downtown"]
	# Extra vertical field below the portrait in degrees. Keep the
	# upper ray on the same line so the head retains its breathing room.
	var identity: String = actor.get_meta("studio_identity")
	if west_market and RobotProfiles.MODELS.has(identity):
		lower_arc = 4.4
	elif flooded and identity == "oracle":
		lower_arc = 6.4
	elif scene.handoff.get("map",{}).get("key","") == "city-exterior-city-exterior-billboard-avenue" and identity == "null":
		lower_arc = 6.2
	# Leave more space below the face for long inventory silhouettes.
	if guest_prop:
		var mesh := guest_prop.get_child(0) as MeshInstance3D
		var span := mesh.get_aabb().size.z
		bridge_sweep = (scene.handoff.get("map",{}).get("key","") == "city-transit-cybercity-street-15-bridge-access"
				and identity == "longshot" and span > .70)
		if lower_arc > 0.:
			lower_arc += clampf((span-.24) * (31. if RobotProfiles.MODELS.has(identity) else 23.),0.,13.)
	fit_opening()
	if guest_prop and lower_arc == 0.:
		var shell := guest_prop.get_child(0) as MeshInstance3D
		var extent := (shell.transform * shell.get_aabb()).end.z
		var desired := clampf(4. + (extent-.18)*22.,4.,18.)
		# Use a single continuous camera move that fits the whole route.
		for fraction in [1.,.75,.5,.25,0.]:
			lower_arc = desired*fraction
			if floor_in_frame(101):
				break
	var holo_square: bool = scene.handoff.get("map",{}).get("key","") == "city-district-city-district-holo-square"
	var deck: bool = scene.handoff.get("map",{}).get("key","") == "city-interior-city-interior-command-deck"
	# Sweep the framing once so scenery stays stable during the dolly.
	for i in range(9):
		frame_shot(i * .5)
		for entry in field._occluders:
			if not entry.group.visible:
				continue
			for box: AABB in entry.bounds:
				# At Holo Square the west facade runs alongside the last
				# step. Keep a shoulder of breathing room in the portrait.
				var margin := .56 if holo_square and entry.group.name == &"Occludable_building_west" else .19
				if deck and entry.group.name == &"Occludable_west_bays":
					margin = .78
				var bounds := box.grow(margin)
				if bounds.intersects_segment(camera.position, actor.position+Vector3.UP*.48) != null or bounds.intersects_segment(camera.position, actor.position+Vector3.UP*1.72) != null:
					if entry.group in tactical_cutaways:
						entry.group.hide()
					else:
						conceal(entry.group)
					break
	dress_scenery(stage)
	player.play("Walk")
	player.pause()
	driver.set_arrival(true)
	contacts = preload("res://scripts/studio_foot_contact.gd").new(view,driver)
	if not RobotProfiles.MODELS.has(actor.get_meta("studio_identity")):
		expression = preload("res://scripts/studio_arrival_expression.gd").new(driver)
	pose(0)
	print("ARRIVAL_STARTED ",scene.handoff.get("map",{}).get("key","")," ",actor.get_meta("studio_identity"))
	return true

# Dress the exposed pavement and nearby untextured furniture for this shot.
# Imported meshes and their shared materials remain untouched.
func dress_scenery(stage: SubViewport) -> void:
	if downtown:
		dress_wreck(stage)
	# Several unrelated GLBs share the same pavement material name.
	var map_key := str(mission.handoff.get("map",{}).get("key",""))
	var shelter := map_key in ["wasteland-waste-wasteland-inner-06-abandoned-safehouse",
		"wasteland-waste-wasteland-inner-01-abandoned-safehouse"]
	var lounge := map_key in ["city-interior-city-interior-safehouse","city-interior-cybercity-inner-02-safehouse"]
	var lobby := map_key == "city-interior-city-interior-corporate-lobby"
	var clinic := map_key == "city-interior-city-interior-medical-clinic"
	var research := map_key == "city-interior-cybercity-inner-03-research-lab"
	var warehouse := map_key == "city-interior-cybercity-inner-13-warehouse-floor"
	var burned := map_key == "wasteland-waste-wasteland-city-02-burned-market-block"
	var transit := map_key == "wasteland-waste-wasteland-city-11-ruined-transit-plaza"
	var blacksite := map_key == "city-interior-cybercity-inner-06-blacksite-lab"
	var server := map_key in ["city-interior-city-interior-server-room","city-interior-cybercity-inner-05-server-room"]
	var threshold := shelter or lobby or research or warehouse
	var vault := map_key == "wasteland-waste-wasteland-inner-05-looted-vault"
	var deck := vault or map_key == "wasteland-waste-wasteland-inner-04-bunker-command-post"
	var floor_name := "Original interior floor" if deck or threshold or clinic or server or blacksite else ""
	match map_key:
		"city-district-city-district-tech-market":
			floor_name = "Tech market source ground"
		"city-plaza-city-exterior-corporate-plaza":
			floor_name = "Original avenue pavement"
		"city-transit-city-transit-metro-interchange":
			floor_name = "Original interior floor"
		"city-industrial-city-industrial-power-substation":
			floor_name = "Substation source ground"
		"city-interior-city-interior-command-deck","city-interior-cybercity-inner-07-corporate-lobby":
			floor_name = "Original interior floor"
	var civic := map_key in ["city-plaza-cybercity-street-10-civic-plaza",
		"city-plaza-cybercity-street-11-civic-plaza"]
	for part: MeshInstance3D in stage.find_children("*","MeshInstance3D",true,false):
		if not part.is_visible_in_tree() or part.material_override or not part.mesh:
			continue
		if scavenger and part.get_parent().name in [&"Occludable_market_w",&"Occludable_market_nw",&"Occludable_market_sw"]:
			var finish := preload("res://scripts/studio_stall.gd").finish(part)
			if finish:
				part.material_override = finish
				stall_parts.append(part)
				if finish.get_shader_parameter("support"):
					shade_foundation(part,0,-.025)
			continue
		var west_slab := west_market and part.get_parent().name == &"Occludable_west_mid_ruin"
		var steel := west_slab and part.get_active_material(0).resource_name in [
			"Weathered blue corrugated steel","Weathered undercarriage","Corroded steel"]
		if steel or (flooded and part.get_parent().name == &"Occludable_bus_west"):
			if part.get_surface_override_material(0):
				continue
			var panel := ShaderMaterial.new()
			panel.shader = preload("res://shaders/studio_bus.gdshader")
			panel.set_shader_parameter("alloy",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			panel.set_shader_parameter("hub",part.name.begins_with("Bus wreck hub"))
			panel.set_shader_parameter("tyre",part.name.begins_with("Bus wreck grounded tire"))
			panel.set_shader_parameter("painted",part.get_active_material(0).resource_name == "Corroded steel")
			panel.set_shader_parameter("shutter",part.name.begins_with("Buckled market storefront shutter"))
			part.set_surface_override_material(0,panel)
			if steel and part.mesh.get_surface_count() == 2 and not part.get_surface_override_material(1):
				part.set_surface_override_material(1,panel)
			dressed_surfaces[part] = 0
			continue
		if overpass and part.name.begins_with("Collapsed overpass ramp ") and part.mesh.get_surface_count() == 2:
			var edge := part.get_active_material(1) as BaseMaterial3D
			if edge and edge.resource_name == "Overpass exposed fracture concrete" and edge.albedo_texture and not part.get_surface_override_material(1):
				var concrete := ShaderMaterial.new()
				concrete.shader = preload("res://shaders/studio_spalled.gdshader")
				concrete.set_shader_parameter("ramp",true)
				concrete.set_shader_parameter("concrete",edge.albedo_texture)
				concrete.set_shader_parameter("grit",preload("res://scripts/studio_materials.gd").texture_for("hide"))
				part.set_surface_override_material(1,concrete)
				dressed_surfaces[part] = 1
			continue
		if west_slab or ((burned or downtown) and part.name.begins_with("nw_ruin ")) or (transit and part.name in [&"Station platform deck",&"Station platform track edge"]):
			if part.mesh.get_surface_count() == 2 and not part.get_surface_override_material(0):
				var stone := part.get_active_material(0) as BaseMaterial3D
				if stone and stone.resource_name == "Exposed concrete aggregate" and stone.albedo_texture:
					var cast_wall := ShaderMaterial.new()
					cast_wall.shader = preload("res://shaders/studio_spalled.gdshader")
					cast_wall.set_shader_parameter("station",transit)
					cast_wall.set_shader_parameter("concrete",stone.albedo_texture)
					cast_wall.set_shader_parameter("grit",preload("res://scripts/studio_materials.gd").texture_for("hide"))
					part.set_surface_override_material(0,cast_wall)
					if (downtown or west_slab) and not part.get_surface_override_material(1):
						part.set_surface_override_material(1,cast_wall)
					dressed_surfaces[part] = 0
					if part.name in [&"nw_ruin rubble base",&"west_mid_ruin rubble base",&"Station platform deck"]:
						shade_foundation(part,0,-.025)
			continue
		if clinic and part.name in [&"Clinic treatment bed",&"Clinic treatment bed_002"]:
			# The catalogue feet end 25 mm above the illustrated floor.
			var plate := preload("res://scripts/studio_table_base.gd").build(part,stage)
			var feet := Vector2(.465,1.1947) if part.name == &"Clinic treatment bed" else Vector2(1.1467,.7876)
			plate.material_override.set_shader_parameter("feet",feet)
			furniture_bases.append(plate)
			shade_foundation(plate,0,-.025,-.025)
		if (civic and part.name.begins_with("Occludable_nw_block Urban280 window")
				and part.global_position.x < -18.7 and part.mesh.get_surface_count() == 3
				and not part.get_surface_override_material(1)
				and part.get_active_material(1).resource_name.contains("facade_glass")):
			# The inset glazing was behind the west wall, leaving just the sill.
			window_positions[part] = part.position
			# Bury the back of the 137.5 mm frame by half a millimetre.
			# Lower the sill so the hands read against the lit panes.
			part.global_position += Vector3(-.102,-.18,0.)
			var glass := ShaderMaterial.new()
			glass.shader = preload("res://shaders/studio_civic_glass.gdshader")
			glass.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			part.set_surface_override_material(1,glass)
			dressed_surfaces[part] = 1
		if civic and part.name == &"nw_block" and not part.get_surface_override_material(0):
			var concrete := part.get_active_material(0) as BaseMaterial3D
			if concrete and concrete.resource_name == "Civic weathered concrete" and concrete.albedo_texture and concrete.normal_texture:
				var bays := ShaderMaterial.new()
				bays.shader = preload("res://shaders/studio_residential.gdshader")
				bays.set_shader_parameter("civic",true)
				bays.set_shader_parameter("concrete",concrete.albedo_texture)
				bays.set_shader_parameter("relief",concrete.normal_texture)
				bays.set_shader_parameter("aggregate",preload("res://scripts/studio_materials.gd").texture_for("hide"))
				part.set_surface_override_material(0,bays)
				dressed_surfaces[part] = 0
				shade_foundation(part,0,-.025)
		if shelter and part.name.begins_with("sofa_nw "):
			var padding := preload("res://scripts/studio_cushions.gd").salvaged(part)
			if padding:
				cushion_sources[part] = part.mesh
				part.mesh = padding
				dressed.append(part)
				continue
		if ((map_key == "city-interior-city-interior-command-deck" and part.name == &"west_middle_table worktop")
				or (map_key == "city-interior-cybercity-inner-01-control-center" and part.name == &"nw_desk worktop")
				or (shelter and part.name == &"table_nw worktop")
				or (map_key == "city-interior-cybercity-inner-07-corporate-lobby"
				and part.name in [&"office_nw_table worktop",&"office_nw_desk worktop"])):
			furniture_bases.append(preload("res://scripts/studio_table_base.gd").build(part,stage))
		if map_key == "city-interior-cybercity-inner-11-cyber-cafe" and part.name == &"Batch_Occludable_gaming_nw":
			# This batch contains the four stations and the shared desk.
			if part.mesh.get_surface_count() == 6 and not part.get_surface_override_material(3) and part.get_active_material(3).resource_name == "Interior service steel":
				var housing := ShaderMaterial.new()
				housing.shader = preload("res://shaders/studio_terminal.gdshader")
				housing.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
				part.set_surface_override_material(3,housing)
				dressed_surfaces[part] = 3
				furniture_bases.append(preload("res://scripts/studio_table_base.gd").build(part,stage))
		if map_key == "city-industrial-city-industrial-power-substation":
			industrial.dress_switchgear(part)
		if warehouse:
			industrial.dress_cargo(part,actor.global_position)
			if part.name == &"Warehouse pallet rack_005":
				var base := preload("res://scripts/studio_table_base.gd").build(part,stage)
				base.material_override.set_shader_parameter("feet",Vector2(.502,1.14))
				furniture_bases.append(base)
		# The west wall cuts across the lens. The rack behind it has
		# single-sided shelves that appear to float from this direction.
		if blacksite and part.name in [&"west_partition_n",&"Warehouse pallet rack"]:
			conceal(part)
			continue
		if blacksite and part.name == &"north_console worktop":
			var plate := preload("res://scripts/studio_table_base.gd").build(part,stage)
			plate.material_override.set_shader_parameter("feet",Vector2(4.21,.96))
			furniture_bases.append(plate)
			industrial.dress_lab_top(part)
		if blacksite or map_key == "city-interior-city-interior-blacksite-lab":
			industrial.dress_chamber(part,actor.global_position)
		if map_key == "city-interior-city-interior-research-lab":
			industrial.dress_lab_desk(part)
		if map_key in ["city-industrial-city-industrial-data-vault","city-industrial-city-industrial-dockside-terminal"]:
			industrial.dress(part,actor.global_position,map_key.ends_with("-data-vault"))
			if part in industrial.slots and map_key.ends_with("-data-vault"):
				shade_foundation(part,industrial.slots[part],-.025,.02)
		if map_key in ["city-district-city-district-civic-center","city-district-city-district-holo-square"]:
			planting.plant(part,actor.global_position)
		if map_key == "city-exterior-city-exterior-parking-garage" and part.name in [
				&"west_rail",&"east_rail",&"north_rail",&"west_guard",&"east_guard",&"ramp_guard"]:
			var curved := part.name.ends_with("_guard")
			var side_finish := "Industrial weathered concrete" if curved else "Anodized frames"
			for i in part.mesh.get_surface_count():
				if part.get_surface_override_material(i) or part.get_active_material(i).resource_name != side_finish:
					continue
				var rail := ShaderMaterial.new()
				var half_size := part.get_aabb().size*.5
				var along_z := half_size.z > half_size.x
				rail.shader = preload("res://shaders/freeway_divider.gdshader")
				rail.set_shader_parameter("along_z",along_z)
				rail.set_shader_parameter("curved",curved)
				rail.set_shader_parameter("skirt",.028)
				rail.set_shader_parameter("half_size",Vector3(half_size.z,half_size.y,half_size.x) if along_z else half_size)
				part.set_surface_override_material(i,rail)
				dressed_surfaces[part] = i
				shade_foundation(part,i,-.025)
				break
		var market_seat := map_key == "city-alley-city-exterior-neon-market-alley" and part.name == &"PBR_Facade_north_bench"
		if market_seat or (map_key == "city-district-city-district-apartment-block" and part.name.begins_with("Batch_Occludable_")):
			if not (part.global_transform*part.get_aabb()).grow(8.).has_point(actor.global_position):
				continue
			for i in part.mesh.get_surface_count():
				var wall := part.get_active_material(i) as BaseMaterial3D
				var finish_name := "concrete_wall_001_District183_2" if market_seat else "Residential weathered concrete"
				if not wall or wall.resource_name != finish_name or part.get_surface_override_material(i):
					continue
				if not wall.albedo_texture or not wall.normal_texture or not wall.roughness_texture:
					continue
				var bays := ShaderMaterial.new()
				bays.shader = preload("res://shaders/studio_residential.gdshader")
				bays.set_shader_parameter("market_seat",market_seat)
				bays.set_shader_parameter("concrete",wall.albedo_texture)
				bays.set_shader_parameter("relief",wall.normal_texture)
				bays.set_shader_parameter("finish",wall.roughness_texture)
				bays.set_shader_parameter("aggregate",preload("res://scripts/studio_materials.gd").texture_for("hide"))
				part.set_surface_override_material(i,bays)
				dressed_surfaces[part] = i
				shade_foundation(part,i,-.03 if market_seat else -.025)
				if market_seat:
					market_deck = preload("res://scripts/studio_market_bench.gd").build(part)
				break
		if part.mesh.get_surface_count() == 0 or part.get_surface_override_material(0):
			continue
		var source := part.get_active_material(0) as BaseMaterial3D
		if (map_key == "city-exterior-cybercity-street-08-elevated-freeway" and not part.material_overlay
				and part.name in [&"West feeder ramp deck",&"South avenue pavement"]
				and source and source.resource_name == "Original avenue pavement"):
			var gutter := ShaderMaterial.new()
			gutter.shader = preload("res://shaders/studio_feeder.gdshader")
			gutter.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			part.material_overlay = gutter
			feeder.append(part)
			continue
		# The catalogue overlays the lobby floor illustration on the tops
		# of the two padded pieces. Keep it for the overhead view only.
		var lobby_sofa := lobby and part.name.begins_with("north_west_sofas ")
		var lobby_pad := (lobby_sofa and part.mesh.get_surface_count() == 2
				and source and source.resource_name == "Corporate lobby blue upholstery")
		if part.mesh.get_surface_count() != 1 and not lobby_pad:
			continue
		if freeway and part.name.ends_with("_ramp_island") and source and source.resource_name == "Original avenue pavement":
			var outline := foundation_edges(part,0,0.)
			if outline.size() == 7:
				var island := ShaderMaterial.new()
				island.shader = preload("res://shaders/studio_ramp.gdshader")
				island.set_shader_parameter("edges",outline)
				island.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
				part.set_surface_override_material(0,island)
				dressed_surfaces[part] = 0
				shade_foundation(part,0,-.025)
			continue
		var residential := map_key == "city-district-city-district-apartment-block" and part.name == "OriginalResidentialStreets"
		var water := flooded and part.name == "Flooded civic square water surface"
		if source and source.albedo_texture and (not street or water) and not part.get_surface_override_material(0) and (
				(residential and source.resource_name == "Residential original street floor")
				or ((overpass or flooded or scavenger or downtown or west_market) and part.name == "Plane" and source.resource_name == "Original avenue pavement")
				or (water and source.resource_name == "Flooded paving under shallow water")):
			var pavement := ShaderMaterial.new()
			pavement.shader = preload("res://shaders/studio_street.gdshader") if residential else preload("res://shaders/studio_rubble.gdshader")
			if map_key == "wasteland-waste-wasteland-city-03-collapsed-overpass":
				pavement.set_shader_parameter("loose_stone",true)
			if flooded:
				pavement.set_shader_parameter("flooded",true)
				wet_surfaces.append(pavement)
			if wreck:
				pavement.set_shader_parameter("wreck_frame",wreck.get_parent().global_transform.affine_inverse())
				pavement.set_shader_parameter("wreck_shadow",true)
			pavement.set_shader_parameter("street",source.albedo_texture)
			pavement.set_shader_parameter("grit",preload("res://scripts/studio_materials.gd").texture_for("hide"))
			if water:
				part.set_surface_override_material(0,pavement)
				dressed_surfaces[part] = 0
			else:
				part.material_override = pavement
				street = part
			continue
		if (not apron and source and source.albedo_texture and not part.material_overlay
				and not floor_name.is_empty() and part.name == "Plane" and source.resource_name == floor_name):
			var tiles := ShaderMaterial.new()
			if deck:
				tiles.shader = preload("res://shaders/studio_service_deck.gdshader")
				tiles.set_shader_parameter("vault",vault)
				tiles.set_shader_parameter("steel",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			elif blacksite:
				tiles.shader = preload("res://shaders/studio_pod_floor.gdshader")
				tiles.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			elif server:
				tiles.shader = preload("res://shaders/studio_server_duct.gdshader")
				tiles.set_shader_parameter("corner",map_key == "city-interior-city-interior-server-room")
				tiles.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			elif clinic:
				tiles.shader = preload("res://shaders/studio_clinic.gdshader")
				tiles.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			elif threshold or map_key in ["city-interior-city-interior-command-deck","city-interior-cybercity-inner-07-corporate-lobby"]:
				tiles.shader = preload("res://shaders/studio_threshold.gdshader")
				tiles.set_shader_parameter("warehouse",warehouse)
				tiles.set_shader_parameter("research",research)
				tiles.set_shader_parameter("lobby",lobby)
				tiles.set_shader_parameter("office",shelter or map_key.ends_with("-lobby"))
				tiles.set_shader_parameter("rust",shelter)
				tiles.set_shader_parameter("grain",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			elif floor_name in ["Original interior floor","Substation source ground"]:
				tiles.shader = (preload("res://shaders/studio_substation.gdshader") if floor_name == "Substation source ground"
					else preload("res://shaders/studio_platform.gdshader"))
				tiles.set_shader_parameter("steel",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
			else:
				tiles.shader = preload("res://shaders/studio_apron.gdshader")
				tiles.set_shader_parameter("pavement",source.albedo_texture)
				tiles.set_shader_parameter("market",source.resource_name == "Tech market source ground")
			part.material_overlay = tiles
			apron = part
		if not source or source.albedo_texture:
			continue
		var padded := source.resource_name in ["Lobby upholstery","Corporate lobby blue upholstery"]
		var lounge_seat := lobby_sofa or (lounge and (part.name.begins_with("sofa_") or part.name.begins_with("chair ")))
		var support := source.resource_name == "Interior service steel" and (
			" leg" in str(part.name) or (("sofa" in str(part.name) or lounge_seat) and part.name.ends_with(" frame")))
		support = support or (shelter and source.resource_name == "Safehouse oxidized seat frame")
		var bench := map_key == "city-district-city-district-civic-center" and "_bench" in str(part.name)
		var enamel := bench and source.resource_name == "Blue enamel seating"
		support = support or (bench and source.resource_name == "Anodized frames")
		if not enamel and not padded and not support and source.resource_name != "Brushed equipment worktop":
			continue
		var box := part.get_aabb()
		# Use the assembly pivot so the far foot and the seat always match.
		var anchor := part.get_parent_node_3d().global_position if bench else part.to_global(box.get_center())
		# Keep the entire seating group consistent across the wide shot.
		if not lounge_seat and anchor.distance_to(actor.global_position) > 8.:
			continue
		var finish := ShaderMaterial.new()
		finish.shader = preload("res://shaders/studio_furniture.gdshader")
		finish.set_shader_parameter("centre",box.get_center())
		finish.set_shader_parameter("extent",box.size*.5)
		finish.set_shader_parameter("padded",padded)
		finish.set_shader_parameter("support",support)
		finish.set_shader_parameter("enamel",enamel)
		finish.set_shader_parameter("dye",source.albedo_color)
		finish.set_shader_parameter("finish_map",preload("res://scripts/studio_materials.gd").texture_for("hide" if padded else "alloy"))
		if lounge_seat and support and part.name.ends_with(" frame"):
			seat_plinth(part)
		if padded and lounge_seat:
			finish.set_shader_parameter("rounded_pads",true)
			cushion_sources[part] = part.mesh
			part.mesh = preload("res://scripts/studio_cushions.gd").build(box)
		part.material_override = finish
		dressed.append(part)

# The steel rail stops above the illustrated carpet. Recess the kick
# plate slightly so its contact shadow can be seen below the rail.
func dress_wreck(stage: SubViewport) -> void:
	# The top-down car has a road illustration on its deck. Use the other
	# wreck mesh in this same map for the travelling camera only.
	var group := stage.find_child("Occludable_wreck_nw",true,false) as Node3D
	var source := stage.find_child("Occludable_wreck_north geometry_0",true,false) as MeshInstance3D
	if not group or not group.is_visible_in_tree() or not source or not source.mesh:
		return
	var bounds := AABB()
	var originals: Array[MeshInstance3D] = []
	for item in group.get_children():
		if item is MeshInstance3D and item.visible and item.name.begins_with("Stripped car "):
			bounds = bounds.merge(item.transform*item.get_aabb())
			originals.append(item)
	if not bounds.has_volume():
		return
	for item in originals:
		conceal(item)
	wreck = MeshInstance3D.new()
	wreck.mesh = source.mesh
	var box := wreck.get_aabb()
	var fit := minf(bounds.size.x/box.size.x,bounds.size.z/box.size.z)
	wreck.scale = Vector3.ONE*fit
	wreck.position = bounds.get_center()-box.get_center()*fit
	wreck.position.y = -.025-box.position.y*fit
	group.add_child(wreck)

func seat_plinth(frame: MeshInstance3D) -> void:
	const FLOOR := -.025
	var box := frame.global_transform*frame.get_aabb()
	var height := box.position.y-FLOOR
	if height <= 0. or minf(box.size.x,box.size.z) <= .064:
		return
	var block := BoxMesh.new()
	block.size = Vector3(box.size.x-.064,height,box.size.z-.064)
	var rubber := StandardMaterial3D.new()
	rubber.albedo_color = Color("#20232b")
	rubber.roughness = .87
	block.material = rubber
	var base := MeshInstance3D.new()
	base.mesh = block
	view.add_child(base)
	base.global_position = Vector3(box.get_center().x,FLOOR+height*.5,box.get_center().z)
	furniture_bases.append(base)
	shade_foundation(base,0,FLOOR,FLOOR)

func entry_route(cell: Vector2i) -> Vector2i:
	var available: Array[Vector2i] = field.reachable_cells(cell,3)
	var distance := 0
	var direction := Vector2i.ZERO
	for axis in [Vector2i.RIGHT,Vector2i.DOWN,Vector2i.LEFT,Vector2i.UP]:
		for step in range(1,4):
			if cell+axis*step not in available:
				break
			if step > distance:
				distance = step
				direction = axis
	return direction*distance

# The other catalogue bodies bake their accessories into one surface.
func foundation_edges(part: MeshInstance3D, surface: int, base_y: float) -> PackedVector4Array:
	# Only vertical triangles contribute. Floor diagonals would draw
	# shadows through open corners and the apartment alley.
	var arrays := part.mesh.surface_get_arrays(surface)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var edges := PackedVector4Array()
	for i in range(0,indices.size(),3):
		var bottom := PackedVector2Array()
		for j in 3:
			var p := part.to_global(points[indices[i+j]])
			if absf(p.y-base_y) < .001:
				bottom.append(Vector2(p.x,p.z))
		if bottom.size() == 2:
			edges.append(Vector4(bottom[0].x,bottom[0].y,bottom[1].x,bottom[1].y))
	return edges

func shade_foundation(part: MeshInstance3D, surface: int, floor_y: float, base_y := 0.) -> void:
	var edges := foundation_edges(part,surface,base_y)
	if edges.is_empty() or edges.size() > 12:
		return
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/studio_foundation.gdshader")
	mat.set_shader_parameter("count",edges.size())
	edges.resize(12)
	mat.set_shader_parameter("edges",edges)
	var bounds := (part.global_transform*part.get_aabb()).grow(.6)
	var plane := PlaneMesh.new()
	plane.size = Vector2(bounds.size.x,bounds.size.z)
	var shade := MeshInstance3D.new()
	shade.mesh = plane
	shade.material_override = mat
	shade.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	shade.position = Vector3(bounds.get_center().x,floor_y+.003,bounds.get_center().z)
	view.add_child(shade)
	foundations.append(shade)

func conceal(item: Node3D) -> void:
	if item.visible:
		hidden.append(item)
		item.hide()

func fit_opening() -> void:
	# Pick one lens adjustment for the entire approach. Clamping individual
	# frames near a corner would cause visible changes in zoom speed.
	for strength in [1.,.75,.5,.25]:
		opening_scale = strength
		if floor_in_frame(59):
			return
	opening_scale = 0.

func floor_in_frame(samples: int) -> bool:
	var limits := Vector2(field.GRID_COLS,field.GRID_ROWS)*.5
	var floor_plane := Plane(Vector3.UP,0.)
	var screen := Vector2(view.size)
	var corners := [Vector2.ZERO,Vector2(screen.x,0),screen,Vector2(0,screen.y)]
	for i in samples:
		frame_shot(i/24.)
		for corner in corners:
			var hit = floor_plane.intersects_ray(camera.global_position,camera.project_ray_normal(corner))
			if hit == null or absf(hit.x) > limits.x-.01 or absf(hit.z) > limits.y-.01:
				return false
	return true

func frame_shot(time: float) -> void:
	var t := clampf(time/3.3,0,1)
	var progress := t*(1.0+t-t*t)
	actor.position = start.lerp(end,progress)
	actor.rotation.y = atan2(forward.x,forward.z)
	var push := smoothstep(.3,4.0,time)
	var lateral := Vector3.UP.cross(forward)*side
	var robotic: bool = RobotProfiles.MODELS.has(actor.get_meta("studio_identity"))
	var size := 1.18 if robotic else 1.0
	var focus := actor.position+Vector3.UP*lerpf(1.02,1.33,push)*size
	# When walking along the outside row the bottom corner of a wide
	# three-quarter shot can overshoot the ground. Turn towards the set.
	var half_span: float = .5*(field.GRID_COLS if absf(lateral.x) > .5 else field.GRID_ROWS)
	var clearance := half_span - absf(lateral.dot(actor.position))
	var edge := 1.0-smoothstep(.55,2.52,clearance)
	# Follow an inward crossing from behind to keep the far edge offscreen.
	var facing := -forward if start.dot(forward) < -4.0 else forward
	var profile := clearance < (2. if robotic else 1.) and facing == forward
	var offset := facing*lerpf(1.98,1.06,push)+lateral*lerpf(1.68,1.22,push)
	offset = offset.lerp((facing*lerpf(.27,.43,push)+lateral*lerpf(.963,.903,push))*offset.length(),edge)
	focus.y += edge*lerpf(.14,.04,push)
	var height := lerpf(1.41,.92,push)+lerpf(.06,.12,push)*edge
	camera.position = focus+(offset+Vector3.UP*height)*lerpf(1.0,size,push)
	camera.fov = lerpf(36,38,push)-edge*lerpf(6,3,push)
	# Swing past the wide shoulder guard as the chassis comes to rest.
	# Narrow the lens to keep the outside edge of the floor out of frame.
	if robotic and facing == forward:
		var reveal := smoothstep(.5,3.8,time)
		# Start above the chassis to include the first footfall. A shallow
		# lens at the rim would expose the void beyond the floor.
		var opening := (1.-smoothstep(.48,2.52,time))*smoothstep(1.,3.,clearance)
		camera.position.y += .44*opening
		focus.y -= .21*opening
		camera.fov += 6.*opening
		var angle := lerpf(.55,.76,edge)
		if west_market:
			angle = .095
		var arc := forward*cos(angle)+lateral*sin(angle)
		camera.position = camera.position.lerp(focus+size*(arc*1.94+Vector3.UP*.86),reveal)
		camera.fov = lerpf(camera.fov,25.0,reveal)
		if west_market:
			focus.y += .08*reveal
			camera.fov -= 3.*reveal
	elif not robotic and facing == forward:
		# Tilt towards the landing foot before pushing in. At the edge,
		# gain room vertically instead of seeing past the side of the set.
		var opening := 0. if profile else opening_scale*(1.-smoothstep(.62,2.38,time))
		camera.position.y += lerpf(.19,.62,edge)*opening
		focus.y -= lerpf(.11,.23,edge)*opening
		camera.fov += lerpf(3.6,1.8,edge)*opening
		# Keep the approach wide. Reframe towards the eyes as the step
		# settles without moving the lens through nearby scenery.
		var portrait := smoothstep(1.35,3.8,time)
		focus.y += .12*portrait
		camera.fov = lerpf(camera.fov,26.0,portrait)
		if freeway and actor.get_meta("studio_identity") == "null":
			focus.y -= .18*portrait
			camera.fov += 10.*portrait
	# Allow an extra row for the wider chassis. Point the bottom ray just inside
	# the floor, then ease back into the three-quarter portrait.
	if profile:
		var blend := opening_scale*(1.-smoothstep(.85,2.4,time))
		var radius := 2.1
		var elevation := 3.45
		var lens := 36. if robotic else 31.
		var pitch := atan2(elevation,radius-.405)-deg_to_rad(lens*.5)
		camera.position = camera.position.lerp(actor.position+lateral*radius+Vector3.UP*elevation,blend)
		camera.fov = lerpf(camera.fov,lens,blend)
		focus.y = lerpf(focus.y,elevation-radius*tan(pitch),blend)
	# In a corner there may be just one reachable cell, with the ground
	# ending half a cell behind both shoulders. Follow the short crossing.
	var depth: float = .5*(field.GRID_COLS if absf(forward.x) > .5 else field.GRID_ROWS)
	if clearance < 1 and depth + start.dot(forward) < 1:
		focus.y = lerpf(1.43,1.48,push)*size
		var azimuth := lerpf(.785,1.0,push)
		var behind := lateral*sin(azimuth)-forward*cos(azimuth)
		camera.position = focus + size*(behind*lerpf(2.12,1.64,push)+Vector3.UP*lerpf(1.14,.91,push))
		camera.fov = lerpf(22,28,push)
	# Start over the shoulder on an inward approach, then reveal the face
	# once the leading foot has cleared the outer row.
	if (facing != forward and not robotic and clearance > 5.
			and depth + start.dot(forward) >= 1.5 and start.distance_to(end) > 2.):
		var reveal := smoothstep(.34,3.8,time)
		var arc := lerpf(-1.08,.74,reveal)
		var direction := lateral*cos(arc)+forward*sin(arc)
		focus.y = lerpf(.94,1.47,reveal)*size
		camera.position = focus+size*(direction*lerpf(2.68,1.47,reveal)+Vector3.UP*lerpf(2.08,1.31,reveal))
		camera.fov = lerpf(31.,23.,reveal)
	# Hold the first footfall before tracking to the eyes.
	# Swing away from the car as Oracle reaches the far curb.
	if facing == forward and not robotic and (((overpass or scavenger or downtown) and clearance >= 1.5) or (flooded and clearance > 5.)):
		var approach := smoothstep(.82,3.8,time)
		var angle := lerpf(.34,.81,approach) if flooded else lerpf(1.13,.39,approach)
		# From the inner lane keep the wreck to the left of the silhouette.
		var inner_lane := flooded and clearance < 7.
		if inner_lane:
			angle = lerpf(1.37,.99,approach)
		var wide := flooded or ((downtown or overpass) and clearance > 3.)
		if downtown:
			angle = lerpf(.94,.31,approach) if wide else lerpf(1.23,.39,approach)
		elif overpass and wide:
			angle = lerpf(.69,.46,approach)
		var axis := forward*cos(angle)+lateral*sin(angle)
		var opening_focus := .95 if downtown else .98
		focus.y = lerpf(.89 if wide else opening_focus,1.49,approach)
		var radius := lerpf(2.68,1.69,approach) if wide else lerpf(2.42,1.59,approach)
		var rise := 2.12 if inner_lane else 1.89
		camera.position = focus+axis*radius+Vector3.UP*lerpf(rise,.83,approach)
		camera.fov = lerpf(36. if wide and not inner_lane else 34.,21.,approach)
	if bridge_sweep:
		# Swing around the actor before widening the lens, keeping the
		# outer corner inside the narrow strip of pavement.
		camera.position = focus+(camera.position-focus).rotated(Vector3.UP,.26*smoothstep(.72,3.55,time))
	camera.look_at(focus)
	if lower_arc > 0.:
		var extra := lower_arc*smoothstep(.72 if robotic else 1.35,3.48 if robotic else 3.8,time)
		camera.fov += extra
		camera.rotate_object_local(Vector3.RIGHT,-deg_to_rad(extra*.5))

func pose(time: float) -> void:
	frame_shot(time)
	# Both sides of the pavement seam follow the shot, including seeks.
	for surface in wet_surfaces:
		surface.set_shader_parameter("water_time",time)
	var cycle := float(actor.get_meta("walk_cycle_distance",1.0))
	# Work backwards from double support. This preserves the stride length
	# even when a short entry route contains only a fraction of a cycle.
	var phase := fposmod(.5 - actor.position.distance_to(end)/cycle,1.0)
	player.seek(player.current_animation_length*phase,true)
	driver.sync_pose()
	contacts.update(actor)
	if expression:
		expression.pose(time,side)
	if time > 2.94:
		settle_gaze(time)
	if guest_prop:
		guest_prop.transform = driver.arrival_transform
	fade.color = Color(0,0,0,maxf(1-smoothstep(0,.35,time),smoothstep(3.84,DURATION,time)))

func settle_gaze(time: float) -> void:
	# The feet come to rest at 3.3 s. Continue the glance into the
	# camera-side space, always relative to this frame's source pose.
	if RobotProfiles.MODELS.has(actor.get_meta("studio_identity")):
		var scan := smoothstep(3.19,3.57,time)-.16*smoothstep(3.58,3.76,time)
		var helmet: Node3D = driver.parts.Helmet
		helmet.global_basis = Basis(Vector3.UP,side*.38*scan)*helmet.global_basis
		return
	var turn := smoothstep(2.94,3.74,time)-.14*smoothstep(3.74,4.14,time)
	var nod := .066*(smoothstep(3.02,3.36,time)-smoothstep(3.36,3.9,time))
	var neck := Basis(Vector3.UP,side*.095*turn)*Basis(Vector3.RIGHT,nod*.45)
	var head := Basis(Vector3.UP,side*.31*turn)*Basis(Vector3.RIGHT,nod)
	driver.rotate_joint("Neck",neck*driver.delta_basis("Neck"))
	driver.rotate_joint("Head",head*driver.delta_basis("Head"))

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		finish()

func _process(delta: float) -> void:
	session_clock += delta
	if session_clock >= .2:
		session_clock = 0.0
		if mission._session_superseded():
			finish()
			return
	mission._poll_audio_release(delta)
	elapsed += delta
	if elapsed >= DURATION:
		finish(true)
	else:
		pose(elapsed)

func reveal_board() -> void:
	# Only the black curtain survives the last cinematic frame. The board
	# is live immediately, including pointer input beneath the curtain.
	var overlay := CanvasLayer.new()
	overlay.name = "ArrivalReveal"
	overlay.layer = layer
	mission.add_child(overlay)
	fade.reparent(overlay,false)
	fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade.color = Color.BLACK
	var sweep := overlay.create_tween()
	sweep.tween_property(fade,"color:a",0.,.28).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	sweep.tween_callback(overlay.queue_free)

func finish(natural_end := false) -> void:
	if finished:
		return
	finished = true
	set_process(false)
	set_process_input(false)
	actor.transform = original
	player.play(previous_clip)
	player.seek(previous_time,true)
	if guest_prop:
		guest_prop.free()
	if expression:
		expression.restore()
	driver.set_arrival(false)
	planting.restore()
	industrial.restore()
	wet_surfaces.clear()
	if street:
		street.material_override = null
		street = null
	if apron:
		apron.material_overlay = null
		apron = null
	for part in dressed:
		part.material_override = null
	dressed.clear()
	for part in stall_parts:
		part.material_override = null
	stall_parts.clear()
	for part in feeder:
		part.material_overlay = null
	feeder.clear()
	for window in window_positions:
		window.position = window_positions[window]
	window_positions.clear()
	for part in cushion_sources:
		part.mesh = cushion_sources[part]
	cushion_sources.clear()
	for base in furniture_bases:
		base.free()
	furniture_bases.clear()
	for wall in dressed_surfaces:
		if (downtown or west_market) and wall.mesh.get_surface_count() == 2 and wall.get_surface_override_material(1) == wall.get_surface_override_material(0):
			wall.set_surface_override_material(1,null)
		wall.set_surface_override_material(dressed_surfaces[wall],null)
	dressed_surfaces.clear()
	if market_deck:
		market_deck.free()
		market_deck = null
	if wreck:
		wreck.free()
		wreck = null
	for shade in foundations:
		shade.free()
	foundations.clear()
	for item in hidden:
		item.show()
	for item in tactical_cutaways:
		item.hide()
	if sun:
		sun.shadow_opacity = old_opacity
	field._environment_view.render_target_update_mode = old_update
	mission.process_mode = old_mode
	if natural_end:
		reveal_board()
	print("ARRIVAL_FINISHED ",elapsed)
	queue_free()
