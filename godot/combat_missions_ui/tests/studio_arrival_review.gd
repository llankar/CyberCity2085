extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	root.size = Vector2i(1920,1080)
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.25).timeout
	var squad: Array = scene.player_units.duplicate(true)
	var stage: SubViewport = scene._battlefield._environment_view
	var tactical_camera := stage.get_camera_3d()
	var key := stage.get_node_or_null("TacticalKey") as DirectionalLight3D
	if not key or not key.visible or key.light_cull_mask != scene._battlefield.ACTOR_LIGHT_LAYER:
		push_error("Missing actor-only tactical light")
		quit(1)
		return
	var lighting := {}
	for light in stage.get_children():
		if light is DirectionalLight3D:
			lighting[light] = light.shadow_opacity
	var intro = load("res://scripts/studio_arrival.gd").new()
	if not intro.begin(scene):
		push_error("No arrival")
		quit(1)
		return
	var pavement: MeshInstance3D = intro.apron
	if "--check-apron" in args and (not pavement or not pavement.material_overlay):
		push_error("Missing pavement below the hidden facade")
		quit(1)
		return
	var beds: Array = intro.planting.beds.duplicate()
	var cards: Array = intro.planting.cards.duplicate()
	var surfaces := {}
	var foundations: Array = intro.foundations.duplicate()
	var windows: Dictionary = intro.window_positions.duplicate()
	var downtown := "--check-downtown" in args
	if "--west-market" in args:
		var concrete := 0
		var shutters := 0
		for part: MeshInstance3D in intro.dressed_surfaces:
			var finish := part.get_surface_override_material(0) as ShaderMaterial
			if not finish:
				quit(1)
				return
			if finish.shader == preload("res://shaders/studio_spalled.gdshader"):
				concrete += 1
			elif finish.get_shader_parameter("shutter"):
				shutters += 1
			surfaces[part] = [0]
			if part.mesh.get_surface_count() == 2:
				if part.get_surface_override_material(1) != finish:
					push_error("Street artwork left on top of "+str(part.name))
					quit(1)
					return
				surfaces[part].append(1)
		if foundations.size() != 1 or concrete != 10 or shutters != 1 or surfaces.size() != 19:
			push_error("Unexpected west market surfaces %d concrete %d shutters %d" % [surfaces.size(),concrete,shutters])
			quit(1)
			return
	if "--burned" in args or "--station-edge" in args or downtown:
		var station := "--station-edge" in args
		var count := 6 if downtown else (2 if station else 7)
		if foundations.size() != 1 or intro.dressed_surfaces.size() != count:
			push_error("Concrete counts %d / %d" % [foundations.size(), intro.dressed_surfaces.size()])
			quit(1)
			return
		for part: MeshInstance3D in intro.dressed_surfaces:
			var wall := part.get_surface_override_material(0) as ShaderMaterial
			var top := part.get_surface_override_material(1)
			if not wall or wall.get_shader_parameter("station") != station or not wall.get_shader_parameter("concrete") or top != (wall if downtown else null):
				push_error("Unexpected concrete or rooftop material " + str(part.name))
				quit(1)
				return
			surfaces[part] = [0,1] if downtown else [0]
	if "--check-civic" in args:
		if windows.size() != 2 or foundations.size() != 1:
			push_error("Missing west window pair or building shadow")
			quit(1)
			return
		for part: MeshInstance3D in intro.dressed_surfaces:
			surfaces[part] = [intro.dressed_surfaces[part]]
		for window: MeshInstance3D in windows:
			var bounds := window.global_transform*window.get_aabb()
			if absf(bounds.end.x+18.75) > .002 or absf(bounds.position.y-.7) > .002:
				push_error("Frame outside wall " + str(bounds))
				quit(1)
				return
			for point in window.mesh.surface_get_arrays(1)[Mesh.ARRAY_VERTEX]:
				if window.to_global(point).x > -18.78:
					push_error("Glazing buried in concrete")
					quit(1)
					return
	var feeder: Array = intro.feeder.duplicate()
	if "--check-feeder" in args:
		if feeder.size() != 2:
			push_error("Gutter must span street and feeder deck")
			quit(1)
			return
		for part: MeshInstance3D in feeder:
			var overlay := part.material_overlay as ShaderMaterial
			if not overlay or overlay.shader != preload("res://shaders/studio_feeder.gdshader"):
				quit(1)
				return
	elif not feeder.is_empty():
		if scene.handoff.map.key != "city-exterior-cybercity-street-08-elevated-freeway":
			push_error("Unexpected feeder ramp")
			quit(1)
			return
	if "--check-islands" in args:
		for part: MeshInstance3D in intro.dressed_surfaces:
			if not part.name.ends_with("_ramp_island"):
				continue
			var top := part.get_surface_override_material(0) as ShaderMaterial
			if not top or top.shader != preload("res://shaders/studio_ramp.gdshader") or (
					top.get_shader_parameter("edges").size() != 7 or not top.get_shader_parameter("grain")):
				push_error("Missing island edge or surface detail")
				quit(1)
				return
			surfaces[part] = [0]
		if surfaces.size() != 4 or foundations.size() != 4:
			push_error("Incomplete freeway ramp contacts")
			quit(1)
			return
	var contacts: Array = intro.industrial.shadows.duplicate()
	if "--check-lab" in args:
		var benches := {}
		for part: MeshInstance3D in intro.industrial.slots:
			var finish := part.get_surface_override_material(0) as ShaderMaterial
			var top := part.name.begins_with("Lab285 solid worktop")
			var expected := preload("res://shaders/studio_furniture.gdshader") if top else preload("res://shaders/studio_lab_cabinet.gdshader")
			if not finish or finish.shader != expected or finish.get_shader_parameter(
					"finish_map" if top else "grain") != preload("res://scripts/studio_materials.gd").texture_for("alloy"):
				push_error("Missing lab alloy finish")
				quit(1)
				return
			benches[str(part.get_parent().name)] = benches.get(str(part.get_parent().name),0) | (1 if top else 2)
			surfaces[part] = [0]
		if surfaces.size() != 4 or benches != {"Occludable_west_desk1":3,"Occludable_west_desk2":3}:
			push_error("Incomplete west benches " + str(benches))
			quit(1)
			return
	if "--check-switchgear" in args:
		if intro.industrial.slots.size() != 2:
			push_error("Missing substation cabinet or console")
			quit(1)
			return
		for part: MeshInstance3D in intro.industrial.slots:
			var side: int = intro.industrial.slots[part]
			var finish := part.get_surface_override_material(side) as ShaderMaterial
			if not finish or not finish.get_shader_parameter("grain") or (
					finish.get_shader_parameter("cabinet") != part.name.ends_with("_console")):
				push_error("Invalid substation finish")
				quit(1)
				return
			for i in part.mesh.get_surface_count():
				if i != side and part.get_surface_override_material(i):
					push_error("Substation artwork replaced")
					quit(1)
					return
			surfaces[part] = [side]
	var lab_cutaways: Array[Node3D] = []
	if "--west-pods" in args:
		for item in intro.hidden:
			if item.name in [&"west_partition_n",&"Warehouse pallet rack"] and not item.visible:
				lab_cutaways.append(item)
		var glass := 0
		var top := false
		for part: MeshInstance3D in intro.industrial.slots:
			surfaces[part] = [0]
			var material := part.get_surface_override_material(0) as ShaderMaterial
			if part.name == &"north_console worktop":
				top = material != null and material.get_shader_parameter("finish_map") != null
			elif part.name.begins_with("Occludable_west_pods north_pods chamber") and material and material.get_shader_parameter("glass"):
				glass += 1
		if not top or glass != 3 or lab_cutaways.size() != 2:
			push_error("West lab top=%s glass=%d cutaways=%d" % [top,glass,lab_cutaways.size()])
			quit(1)
			return
	if "--check-chambers" in args:
		var chambers := 0
		var collars := 0
		for part: MeshInstance3D in intro.industrial.slots:
			var finish := part.get_surface_override_material(0) as ShaderMaterial
			if not finish or not finish.get_shader_parameter("grain") or (
					finish.get_shader_parameter("extent") != part.get_aabb().size*.5):
				push_error("Missing or incorrectly scaled chamber material")
				quit(1)
				return
			surfaces[part] = [0]
			if part.name.begins_with("Occludable_central_nw_pods "):
				if finish.get_shader_parameter("glass"):
					chambers += 1
				elif " collar" in str(part.name):
					collars += 1
		if chambers != 3 or collars != 12:
			push_error("Incomplete lab bank: %d chambers, %d collars" % [chambers,collars])
			quit(1)
			return
	if "--check-industrial" in args:
		var tires := 0
		var shell := false
		var cabinet := false
		for part: MeshInstance3D in intro.industrial.slots:
			var index: int = intro.industrial.slots[part]
			var material := part.get_surface_override_material(index) as ShaderMaterial
			if not material or not material.get_shader_parameter("grain"):
				quit(1)
				return
			if part.name.begins_with("west_mid_forklift"):
				tires += int(material.get_shader_parameter("tire"))
				shell = shell or part.name.ends_with("counterweight")
			if part.name == &"Vault service case":
				cabinet = part.mesh.surface_get_material(index).resource_name == "Server bank graphite weathered"
			surfaces[part] = [index]
		if "--dock" in args:
			if tires != 4 or not shell or contacts.size() < 5:
				push_error("Missing dockside assembly: %d tires, %d contacts" % [tires,contacts.size()])
				quit(1)
				return
		elif not cabinet or foundations.is_empty():
			push_error("Missing service case or footprint")
			quit(1)
			return
	var street: MeshInstance3D = intro.street
	var deck: MeshInstance3D = intro.market_deck
	if "--check-garage" in args:
		var west := false
		for part: MeshInstance3D in intro.dressed_surfaces:
			var side: int = intro.dressed_surfaces[part]
			var mat := part.get_surface_override_material(side) as ShaderMaterial
			var half_size := part.get_aabb().size*.5
			var along_z := half_size.z > half_size.x
			var size := Vector3(half_size.z,half_size.y,half_size.x) if along_z else half_size
			if not mat or mat.get_shader_parameter("half_size") != size or (
					mat.get_shader_parameter("along_z") != along_z
					or mat.get_shader_parameter("curved") != part.name.ends_with("_guard")
					or part.get_surface_override_material(1-side)):
				push_error("Unexpected parking divider mapping")
				quit(1)
				return
			west = west or part.name == &"west_rail"
			surfaces[part] = [side]
		if not west or foundations.is_empty():
			quit(1)
			return
	if "--check-market-seat" in args:
		if intro.dressed_surfaces.size() != 1 or foundations.size() != 1:
			push_error("Missing market bench or its contact shadow")
			quit(1)
			return
		var seat: MeshInstance3D = intro.dressed_surfaces.keys()[0]
		if not deck or deck.get_parent() != seat:
			push_error("Missing seat strips")
			quit(1)
			return
		var data := deck.mesh.surface_get_arrays(0)
		var vertices: PackedVector3Array = data[Mesh.ARRAY_VERTEX]
		var normals: PackedVector3Array = data[Mesh.ARRAY_NORMAL]
		var caps := 0
		for i in vertices.size():
			var p := vertices[i]
			if not seat.get_aabb().grow(.05).has_point(p) or (p.x > -12. and p.z < -7.):
				push_error("Seat extends outside the L-shaped footprint")
				quit(1)
				return
			if normals[i].y > .99 and absf(p.y-.747) < .001:
				caps += 1
		if caps != 7*4*6 or absf(deck.get_aabb().position.y-.698) > .001:
			push_error("Unexpected raised seat geometry: %d" % caps)
			quit(1)
			return
		var side: int = intro.dressed_surfaces[seat]
		var panel := seat.get_surface_override_material(side) as ShaderMaterial
		if seat.name != &"PBR_Facade_north_bench" or not panel or not panel.get_shader_parameter("market_seat"):
			quit(1)
			return
		for i in seat.mesh.get_surface_count():
			if i != side and seat.get_surface_override_material(i):
				push_error("Bench finish applied outside the side walls")
				quit(1)
				return
		surfaces[seat] = [side]
	var stalls: Array = intro.stall_parts.duplicate()
	if "--check-stall" in args:
		var supports := 0
		var trays := 0
		for part: MeshInstance3D in stalls:
			var finish := part.material_override as ShaderMaterial
			if finish.get_shader_parameter("support"):
				supports += 1
			if finish.get_shader_parameter("tray"):
				trays += 1
		print("STALL_FINISH ",stalls.size()," ",supports," ",trays," ",foundations.size())
		if supports < 6 or trays < 3 or supports != foundations.size():
			push_error("Missing stall finish or floor contacts")
			quit(1)
			return
	if downtown or "--check-residential" in args or "--check-overpass" in args or "--check-flood" in args or "--check-stall" in args:
		if not street or not street.material_override or (
				street.material_override.get_shader_parameter("street") != street.mesh.surface_get_material(0).albedo_texture):
			push_error("Missing original street artwork")
			quit(1)
			return
	if "--check-flood" in args:
		var water := 0
		var panels := 0
		var hubs := 0
		for part: MeshInstance3D in intro.dressed_surfaces:
			var finish := part.get_surface_override_material(0) as ShaderMaterial
			if not finish:
				quit(1)
				return
			if part.name == &"Flooded civic square water surface":
				if finish.shader == street.material_override.shader and finish.get_shader_parameter("flooded") and street.material_override.get_shader_parameter("flooded"):
					water += 1
			elif part.get_parent().name == &"Occludable_bus_west":
				panels += 1
				if finish.get_shader_parameter("hub"):
					hubs += 1
			surfaces[part] = [0]
		if water != 1 or panels != 33 or hubs != 4:
			push_error("Missing flood or bus finish %d %d %d" % [water,panels,hubs])
			quit(1)
			return
	if "--check-overpass" in args:
		if intro.dressed_surfaces.is_empty():
			push_error("Missing ramp edge finish")
			quit(1)
			return
		for part: MeshInstance3D in intro.dressed_surfaces:
			if intro.dressed_surfaces[part] != 1 or not part.get_surface_override_material(1) or part.get_surface_override_material(0):
				push_error("Overpass finish must stay on the vertical edge")
				quit(1)
				return
			surfaces[part] = [1]
	if "--check-residential" in args:
		if foundations.is_empty() or foundations.size() != intro.dressed_surfaces.size():
			push_error("Missing building contacts")
			quit(1)
			return
		var extension := false
		for part: MeshInstance3D in intro.dressed_surfaces:
			var index: int = intro.dressed_surfaces[part]
			var bays := part.get_surface_override_material(index) as ShaderMaterial
			var source := part.mesh.surface_get_material(index) as BaseMaterial3D
			if not bays or not source or not source.albedo_texture or not source.normal_texture or not source.roughness_texture or (
					bays.get_shader_parameter("concrete") != source.albedo_texture
					or bays.get_shader_parameter("relief") != source.normal_texture
					or bays.get_shader_parameter("finish") != source.roughness_texture):
				push_error("Missing residential surface data")
				quit(1)
				return
			extension = extension or part.name == &"Batch_Occludable_northwest_south_extension"
			surfaces[part] = [index]
		if not extension:
			push_error("Missing northwest apartment facade")
			quit(1)
			return
	var root_count := 0
	for bed: MultiMeshInstance3D in beds:
		var parent := bed.get_parent() as MeshInstance3D
		surfaces[parent] = []
		for key_name in ["surface","wall"]:
			if bed.has_meta(key_name):
				var index: int = bed.get_meta(key_name)
				if not parent.get_surface_override_material(index):
					quit(1)
					return
				surfaces[parent].append(index)
		var batch := bed.multimesh
		root_count += batch.instance_count
		var height := parent.get_aabb().end.y
		for i in batch.instance_count:
			var root_pos := batch.get_instance_transform(i).origin
			if not root_pos.is_finite() or absf(root_pos.y-height) > .01:
				push_error("Detached plant")
				quit(1)
				return
	if "--check-plants" in args:
		print("PLANTED_BEDS ",surfaces.size()," ",root_count," ",cards.size())
		if root_count < 60 or beds.is_empty() or ("--check-bench" in args and cards.is_empty()):
			quit(1)
			return
	var furniture: Array = intro.dressed.duplicate()
	var bases: Array = intro.furniture_bases.duplicate()
	if "--cargo" in args:
		var tops := 0
		for part: MeshInstance3D in intro.industrial.slots:
			var case_finish := part.get_surface_override_material(0) as ShaderMaterial
			if not case_finish or case_finish.get_shader_parameter("extent") != part.get_aabb().size*.5:
				push_error("Missing or incorrectly sized case finish")
				quit(1)
				return
			surfaces[part] = [0]
			if part.mesh.get_surface_count() == 2 and not part.get_surface_override_material(1):
				tops += 1
		if surfaces.size() != 9 or tops != 3 or bases.size() != 1:
			push_error("Warehouse cases=%d original tops=%d bases=%d" % [surfaces.size(),tops,bases.size()])
			quit(1)
			return
	if "--cafe-stations" in args:
		var desk := stage.find_child("Batch_Occludable_gaming_nw",true,false) as MeshInstance3D
		if not desk or bases.size() != 1 or not desk.get_surface_override_material(3):
			push_error("Missing cafe housings or base")
			quit(1)
			return
		surfaces[desk] = [3]
		# The legs share the terminal surface. Measure their bottom corners
		# in world space, including the nonuniform import scale.
		var plate := bases[0] as MeshInstance3D
		var box := plate.global_transform*plate.get_aabb()
		var feet: Vector2 = plate.material_override.get_shader_parameter("feet")
		var contacts_found := {}
		for vertex: Vector3 in desk.mesh.surface_get_arrays(3)[Mesh.ARRAY_VERTEX]:
			var point := desk.to_global(vertex)
			if absf(point.y-box.end.y) > .001:
				continue
			var offset := point-box.get_center()
			var corner := Vector2(offset.x,offset.z)
			var gap := (corner.abs()-feet).abs()
			if gap.x < .065 and gap.y < .065:
				contacts_found[corner.sign()] = true
		if contacts_found.size() != 4 or absf(box.position.y+.025) > .001:
			push_error("Cafe desk feet outside the four contact shadows")
			quit(1)
			return
	if "--clinic" in args:
		if bases.size() != 2 or foundations.size() != 2:
			push_error("Missing clinic bed platforms")
			quit(1)
			return
		for base: MeshInstance3D in bases:
			var bounds := base.global_transform*base.get_aabb()
			if absf(bounds.position.y+.025) > .001 or absf(bounds.end.y) > .001:
				push_error("Clinic platform detached from floor or feet")
				quit(1)
				return
	if "--check-bases" in args:
		if bases.size() != (2 if "--office" in args else 1):
			push_error("Missing table bases")
			quit(1)
			return
		var legs := stage.find_children("* leg*","MeshInstance3D",true,false)
		for base: MeshInstance3D in bases:
			var plate := base.global_transform*base.get_aabb()
			var feet: Vector2 = base.material_override.get_shader_parameter("feet")
			var contacts_found := 0
			for leg: MeshInstance3D in legs:
				var box := leg.global_transform*leg.get_aabb()
				var delta := (box.get_center()-plate.get_center()).abs()
				if Vector2(delta.x,delta.z).distance_to(feet) < .02 and absf(plate.end.y-box.position.y)<.001:
					contacts_found += 1
			if contacts_found != 4 or absf(plate.position.y+.025) > .001:
				push_error("Table contact mismatch: %d feet at %s" % [contacts_found,plate])
				quit(1)
				return
	var cushions: Dictionary = intro.cushion_sources.duplicate()
	if "--check-cushions" in args:
		var north := 0
		var salvage := "--salvage" in args
		var lobby := "--lobby-sofa" in args
		if not salvage:
			var seats := 1 if lobby else (3 if args.has("--armchair") else 2)
			if bases.size() != seats or cushions.size() != seats*2 or bases.size() != foundations.size():
				push_error("Missing seat contact shadows")
				quit(1)
				return
			for base: MeshInstance3D in bases:
				var footprint := base.global_transform*base.get_aabb()
				if absf(footprint.position.y+.025) > .001 or absf(footprint.end.y-.02) > .001:
					push_error("Seat plinth does not span carpet to frame")
					quit(1)
					return
		var illustrated := 0
		for part: MeshInstance3D in cushions:
			if not part.material_override.get_shader_parameter("rounded_pads"):
				push_error("Missing continuous leather grain on sofa")
				quit(1)
				return
			var source: Mesh = cushions[part]
			var box := source.get_aabb()
			var rounded := part.mesh.get_aabb()
			if part.mesh == source or (rounded.size-box.size).length() > .009 or (
					not box.grow(.001).encloses(rounded)):
				push_error("Cushions changed the tactical footprint")
				quit(1)
				return
			if salvage and source.get_surface_count() == 2:
				var art := source.surface_get_material(1) as BaseMaterial3D
				var rect: Vector4 = part.material_override.get_shader_parameter("art_rect")
				if not art or not art.albedo_texture or rect.z <= 0 or rect.w <= 0 or (
						part.material_override.get_shader_parameter("artwork") != art.albedo_texture):
					push_error("Missing shelter upholstery artwork")
					quit(1)
					return
				illustrated += 1
			if lobby and (source.get_surface_count() != 2 or part.mesh.get_surface_count() != 1):
				push_error("Lobby cushion must replace both proxy surfaces during the shot")
				quit(1)
				return
			var prefix := "north_west_sofas " if lobby else ("sofa_nw " if salvage else "sofa_n ")
			if part.name.begins_with(prefix):
				north += 1
				var arrays := part.mesh.surface_get_arrays(0)
				var curved := 0
				for n: Vector3 in arrays[Mesh.ARRAY_NORMAL]:
					if n.abs()[n.abs().max_axis_index()] < .95:
						curved += 1
				if curved < 200:
					push_error("Missing rounded edges on north sofa")
					quit(1)
					return
		if north != (8 if salvage else 2) or (salvage and illustrated != 6):
			push_error("Missing seat or backrest")
			quit(1)
			return
	if "--check-furniture" in args and furniture.is_empty():
		push_error("Missing furniture")
		quit(1)
		return
	if "--check-bench" in args:
		var panels := 0
		var supports := 0
		for part in furniture:
			if not str(part.name).begins_with("west_bench_north "):
				continue
			var mat := part.material_override as ShaderMaterial
			panels += int(mat.get_shader_parameter("enamel"))
			supports += int(mat.get_shader_parameter("support"))
		if panels != 6 or supports != 5:
			push_error("Incomplete Civic Center bench %d / %d" % [panels,supports])
			quit(1)
			return
	for part in furniture:
		var finish := part.material_override as ShaderMaterial
		var kind := "hide" if finish.get_shader_parameter("padded") else "alloy"
		if finish.get_shader_parameter("finish_map") != preload("res://scripts/studio_materials.gd").texture_for(kind):
			push_error("Missing furniture detail")
			quit(1)
			return
	intro.set_process(false)
	if key.visible:
		push_error("Board light leaked into the intro")
		quit(1)
		return
	print("ENTRY_PATH ",intro.start," ",intro.end)
	print("ARRIVAL_LEAD ",intro.actor.get_meta("studio_identity"))
	var strip := Image.create_empty(1344,252,false,Image.FORMAT_RGB8)
	var column := 0
	for time in [.54,2.1,3.7]:
		intro.pose(time)
		if "--check-flood" in args:
			if intro.wet_surfaces.size() != 2:
				push_error("Missing shore or water")
				quit(1)
				return
			for surface: ShaderMaterial in intro.wet_surfaces:
				if not is_equal_approx(surface.get_shader_parameter("water_time"),time):
					push_error("Water timing diverged from shot")
					quit(1)
					return
		if args.size()>1:
			await process_frame
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image()
			if "--strip" in args:
				shot.convert(Image.FORMAT_RGB8)
				shot.resize(448,252,Image.INTERPOLATE_LANCZOS)
				strip.blit_rect(shot,Rect2i(0,0,448,252),Vector2i(column*448,0))
				column += 1
			elif shot.save_png(args[1]+str(time)+".png") != OK:
				quit(1)
				return
			if time == .54 and "--check-flood" in args:
				# Advance only the water, leaving the actor and camera fixed.
				for surface: ShaderMaterial in intro.wet_surfaces:
					surface.set_shader_parameter("water_time",time+.5)
				await process_frame
				await RenderingServer.frame_post_draw
				if root.get_texture().get_image().save_png(args[1]+"current.png") != OK:
					quit(1)
					return
			if time == .54 and "--bare-duct" in args:
				var duct := pavement.material_overlay
				pavement.material_overlay = null
				await process_frame
				await RenderingServer.frame_post_draw
				var bare_floor := root.get_texture().get_image()
				pavement.material_overlay = duct
				if bare_floor.save_png(args[1]+"bare.png") != OK:
					quit(1)
					return
			if time == .54 and ("--check-residential" in args or "--check-overpass" in args):
				var paving := street.material_override
				street.material_override = null
				await process_frame
				await RenderingServer.frame_post_draw
				var original := root.get_texture().get_image()
				street.material_override = paving
				if original.save_png(args[1]+"original.png") != OK:
					quit(1)
					return
			if time == .54 and downtown:
				street.material_override.set_shader_parameter("wreck_shadow",false)
				await process_frame
				await RenderingServer.frame_post_draw
				var unshaded := root.get_texture().get_image()
				street.material_override.set_shader_parameter("wreck_shadow",true)
				if unshaded.save_png(args[1]+"bare.png") != OK:
					quit(1)
					return
			if time == .54 and ("--check-residential" in args or "--check-stall" in args):
				for shade in foundations:
					shade.hide()
				await process_frame
				await RenderingServer.frame_post_draw
				var bare := root.get_texture().get_image()
				for shade in foundations:
					shade.show()
				if bare.save_png(args[1]+"bare.png") != OK:
					quit(1)
					return
			if time == .54 and "--clean-plate" in args:
				intro.actor.hide()
				await process_frame
				await RenderingServer.frame_post_draw
				var plate := root.get_texture().get_image()
				intro.actor.show()
				if not plate or plate.is_empty() or plate.save_png(args[1]+"plate.png") != OK:
					quit(1)
					return
	if "--strip" in args and (column != 3 or strip.save_png(args[1]) != OK):
		quit(1)
		return
	var actor: Node3D = intro.actor
	var before: Transform3D = intro.original
	var facade: Node3D
	var board_visible := false
	if "--check-west" in args:
		for entry in scene._battlefield._occluders:
			if entry.group.name == &"Occludable_building_west":
				facade = entry.group
		# A tactical cutaway is temporarily shown before the camera sweep.
		# In that case the correct board state is hidden, too.
		board_visible = not intro.tactical_cutaways.has(facade)
		if not facade or facade.visible or (board_visible and not intro.hidden.has(facade)):
			push_error("West facade was not cut away for the portrait")
			quit(1)
			return
	intro.finish()
	for item in lab_cutaways:
		if not item.visible:
			push_error("West lab mesh not restored on return")
			quit(1)
			return
	for window in windows:
		if not window.position.is_equal_approx(windows[window]):
			push_error("Civic window kept its intro transform")
			quit(1)
			return
	for part in feeder:
		if part.material_overlay:
			push_error("Feeder finish leaked onto the board")
			quit(1)
			return
	for contact in contacts:
		if is_instance_valid(contact):
			push_error("Dock shadow leaked onto the board")
			quit(1)
			return
	if is_instance_valid(deck):
		push_error("Market bench geometry leaked onto the board")
		quit(1)
		return
	for part in stalls:
		if part.material_override:
			push_error("Stall finish leaked onto the board")
			quit(1)
			return
	if street and street.material_override:
		push_error("Street detail leaked onto the board")
		quit(1)
		return
	for shade in foundations:
		if is_instance_valid(shade):
			push_error("Building shadow leaked onto the board")
			quit(1)
			return
	if facade and facade.visible != board_visible:
		push_error("West facade did not recover its tactical visibility")
		quit(1)
		return
	for bed in beds:
		if is_instance_valid(bed):
			push_error("Plant instances leaked onto the board")
			quit(1)
			return
	for card in cards:
		if not card.visible:
			push_error("Foliage visibility not restored")
			quit(1)
			return
	for parent in surfaces:
		for index in surfaces[parent]:
			if parent.get_surface_override_material(index) != null:
				push_error("Arrival surface finish leaked onto the board")
				quit(1)
				return
	if pavement and pavement.material_overlay != null:
		push_error("Arrival pavement leaked onto the board")
		quit(1)
		return
	for base in bases:
		if is_instance_valid(base):
			push_error("Furniture base remained on the board")
			quit(1)
			return
	for part in cushions:
		if part.mesh != cushions[part]:
			push_error("Safehouse sofa mesh was not restored")
			quit(1)
			return
	for part in furniture:
		if part.material_override != null or part.get_active_material(0) != part.mesh.surface_get_material(0):
			push_error("Arrival finish leaked onto the board")
			quit(1)
			return
	await process_frame
	if not key.visible or actor.transform != before or scene.player_units != squad or not scene.can_process():
		quit(1)
		return
	for light in lighting:
		if not is_instance_valid(light) or light.shadow_opacity != lighting[light]:
			push_error("Arrival altered tactical shadows")
			quit(1)
			return
	if "--return-frame" in args:
		await RenderingServer.frame_post_draw
		await process_frame
		await RenderingServer.frame_post_draw
		if not tactical_camera or stage.get_camera_3d() != tactical_camera or not actor.is_visible_in_tree():
			push_error("Missing actor or tactical camera after arrival")
			quit(1)
			return
		var frame := root.get_texture().get_image()
		if not frame or frame.is_empty() or frame.save_png(args[1]+"tactical.png") != OK:
			quit(1)
			return
	print("ARRIVAL_RETURN")
	quit()
