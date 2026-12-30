extends SceneTree
## Real-renderer catalogue QA. Fixtures use genuine source maps and wall surveys.
var scene
var catalogue_report: Array[Dictionary]=[]
func _initialize() -> void: call_deferred("run")
func run() -> void:
	var args := OS.get_cmdline_user_args()
	var output := ("E:/CyberCity2085-work/combat-21" if OS.get_name() == "Windows" else ProjectSettings.globalize_path("res://../../work/combat-21"))
	var baseline := "--baseline" in args
	var polish := "--polish" in args
	var art_review := "--art-review" in args
	var selected_map := ""
	var selected_prefix := ""
	var selected_size := Vector2i.ZERO
	var capture_quality := 2
	var candidate_ratio := -1.0
	var scale_comparison := "--scale-comparison" in args
	var gpu_benchmark := "--gpu-benchmark" in args
	var benchmark_frames := 360
	var intended_depth := "--flat-environment" not in args
	var reference_catalog := ""
	var focus_object := ""
	var native_focus := ""
	var expose_focus_floor := "--expose-focus-floor" in args
	var portable_root := ""
	var asset_root := ""
	var tracked_move_actor := ""
	var source_handoff := ""
	for i in range(args.size()-1):
		if args[i]=="--output": output=args[i+1]
		elif args[i]=="--map": selected_map=args[i+1]
		elif args[i]=="--prefix":selected_prefix=args[i+1]
		elif args[i]=="--size":
			var pair := args[i+1].split("x")
			selected_size=Vector2i(int(pair[0]),int(pair[1]))
		elif args[i]=="--quality": capture_quality=int(args[i+1])
		elif args[i]=="--human-ratio":candidate_ratio=float(args[i+1])
		elif args[i]=="--reference-catalog":reference_catalog=args[i+1]
		elif args[i]=="--focus-object":focus_object=args[i+1]
		elif args[i]=="--native-focus": native_focus=args[i+1]
		elif args[i]=="--benchmark-frames":benchmark_frames=maxi(120,int(args[i+1]))
		elif args[i]=="--portable-root":portable_root=args[i+1]
		elif args[i]=="--asset-root":asset_root=args[i+1]
		elif args[i]=="--tracked-move":tracked_move_actor=args[i+1]
		elif args[i]=="--handoff":source_handoff=args[i+1]
	var legacy_capture := "--legacy-2d" in args
	var native_capture := not source_handoff.is_empty() or not portable_root.is_empty()
	if legacy_capture == native_capture:
		push_error("Choose native 3D with --handoff or --portable-root, or explicitly select --legacy-2d.")
		quit(1)
		return
	print("Capture mode: " + ("native 3D required" if native_capture else "legacy 2.5D reference"))
	DirAccess.make_dir_recursive_absolute(output)
	var authentic_payload: Dictionary = {}
	if not source_handoff.is_empty():
		var decoded: Variant = JSON.parse_string(FileAccess.get_file_as_string(source_handoff))
		if not decoded is Dictionary or str(decoded.get("map", {}).get("model_3d", "")).is_empty():
			push_error("Expected a mission handoff with a native 3D map")
			quit(1)
			return
		authentic_payload = decoded
		selected_map = str(authentic_payload.map.path).get_file().get_basename()
	# Persist completed maps across an interrupted desktop/environment session.
	# A changed renderer or resource catalogue invalidates old checkpoints.
	var fingerprint_parts: Array[String]=[FileAccess.get_sha256(get_script().resource_path)]
	for directory: String in ["res://scripts","res://shaders","res://art/environment"]:
		for filename: String in DirAccess.get_files_at(directory):
			if filename.get_extension() in ["gd","gdshader","json"]:fingerprint_parts.append(filename+FileAccess.get_sha256(directory.path_join(filename)))
	fingerprint_parts.append(FileAccess.get_sha256("res://art/environment/props25/library.json"))
	var surface_dir := ProjectSettings.globalize_path("res://../../assets/maps/presentation")
	for filename: String in DirAccess.get_files_at(surface_dir):
		if filename.get_extension() == "png":
			fingerprint_parts.append(filename + FileAccess.get_sha256(surface_dir.path_join(filename)))
	if not reference_catalog.is_empty():fingerprint_parts.append(FileAccess.get_sha256(reference_catalog))
	if not source_handoff.is_empty():fingerprint_parts.append(FileAccess.get_sha256(source_handoff))
	fingerprint_parts.append(str([gpu_benchmark, benchmark_frames, "--benchmark-active-effects" in args]))
	var capture_args := Array(args).filter(func(arg): return arg != "--resume")
	fingerprint_parts.append(str([capture_args, native_capture]))
	var fingerprint:=str(fingerprint_parts).sha256_text()
	var four_angles := "--four-angles" in args
	if four_angles:
		fingerprint = (fingerprint + ":four-angles").sha256_text()
	if not native_focus.is_empty():
		fingerprint = (fingerprint + ":native-focus:" + native_focus).sha256_text()
	if expose_focus_floor:
		assert(not native_focus.is_empty(), "A floor review needs a focus mesh")
		fingerprint = (fingerprint + ":expose-focus-floor").sha256_text()
	if "--check-pod-cutaway" in args:
		fingerprint = (fingerprint + ":check-pod-cutaway").sha256_text()
	var focus_art: Dictionary=preload("res://scripts/environment_catalog.gd").art_maps().duplicate(true)
	if not reference_catalog.is_empty():
		var reference: Variant=JSON.parse_string(FileAccess.get_file_as_string(reference_catalog))
		assert(reference is Dictionary and reference.get("maps",{}).size()==122)
		# QA-only replay of a committed catalogue. Source files and campaign stay intact.
		var active_art: Dictionary=preload("res://scripts/environment_catalog.gd").art_maps()
		active_art.clear();active_art.merge(reference.maps)
	var base := ProjectSettings.globalize_path("res://../..")
	var portable_maps := {}
	if not portable_root.is_empty():
		base = portable_root
		var index = JSON.parse_string(FileAccess.get_file_as_string(base.path_join("maps_3d.json")))
		var grouped := "--all-maps" in args
		if not index is Dictionary or index.is_empty() or (selected_map.is_empty() and not grouped) \
				or (not selected_map.is_empty() and not index.has(selected_map)):
			push_error("A portable capture requires --all-maps or a map in the installed index")
			quit(1)
			return
		portable_maps = index
	if not asset_root.is_empty():
		base = asset_root
	var handoff_map_digest := ""
	if not authentic_payload.is_empty():
		var handoff_base := str(authentic_payload.get("asset_base_dir", base))
		var paths := [str(authentic_payload.map.model_3d), str(authentic_payload.get("resume_model_3d", ""))]
		var digests: Array[String] = []
		for path: String in paths:
			if not path.is_empty():
				digests.append(FileAccess.get_sha256(path if path.is_absolute_path() else handoff_base.path_join(path)))
		handoff_map_digest = str(digests).sha256_text()
		fingerprint = (fingerprint + handoff_map_digest).sha256_text()
	var completed: Dictionary={}
	if "--resume" in args and FileAccess.file_exists(output.path_join("native-report.json")):
		var previous: Variant=JSON.parse_string(FileAccess.get_file_as_string(output.path_join("native-report.json")))
		if previous is Array:
			for row: Dictionary in previous:
				var previous_id := str(row.map).trim_suffix(".png")
				if not selected_map.is_empty() and previous_id != selected_map:
					continue
				if native_capture and (not row.get("native_render", false) or row.get("rendered_sprites", -1) != 0):
					continue
				if selected_size != Vector2i.ZERO:
					var capture := "%s-%dx%d%s.png" % [previous_id, selected_size.x, selected_size.y, "-before" if baseline else ""]
					if not FileAccess.file_exists(output.path_join(capture)):
						continue
				var expected := fingerprint
				if portable_maps.has(previous_id):
					var model_path := portable_root.path_join(portable_maps[previous_id])
					expected = (fingerprint + FileAccess.get_sha256(model_path)).sha256_text()
				if row.get("capture_signature","")==expected:
					catalogue_report.append(row);completed[row.map]=true
	var maps := ["city_exterior_neon_market_alley","city_industrial_factory_floor","city_interior_blacksite_lab","wasteland_outdoor_01_dust_road_ambush"]
	if "--depth-catalogue" in args:
		maps=["cybercity_inner_02_safehouse","city_industrial_factory_floor","city_exterior_neon_market_alley","city_interior_blacksite_lab","wasteland_outdoor_01_dust_road_ambush"]
	if "--expansion-details" in args:
		maps=["city_district_civic_center","cybercity_inner_02_safehouse","city_interior_medical_clinic","city_industrial_power_substation","city_interior_police_records"]
	if "--assembly-details" in args:
		maps=["city_industrial_power_substation","city_industrial_data_vault","city_transit_metro_interchange","city_district_holo_square","wasteland_city_11_ruined_transit_plaza"]
	if "--furniture-details" in args:
		maps=["city_interior_safehouse","cybercity_inner_14_detention_block","wasteland_inner_03_ruined_clinic","city_transit_metro_interchange","city_district_holo_square","wasteland_inner_07_apartment_shelter"]
	if "--all-maps" in args:
		maps=[]
		if not portable_maps.is_empty():
			maps.assign(portable_maps.keys())
			maps.sort()
		else:
			for filename: String in DirAccess.get_files_at(base.path_join("assets/maps")):
				if filename.ends_with(".walls.json"):maps.append(filename.trim_suffix(".walls.json"))
	if not selected_map.is_empty():
		maps = [selected_map]
	for name: String in maps:
		if completed.has(name+".png"):continue
		if not selected_map.is_empty() and name!=selected_map: continue
		if not selected_prefix.is_empty() and not name.begins_with(selected_prefix):continue
		var payload := {"asset_base_dir":base,"audio":{"enabled":false},"campaign":{"corp_name":"CYBERCITY 2085"},"mission":{"title":name.replace("_"," "),"objective_text":"Atteindre et sécuriser le terminal","objective_type":"hack","starting_enemy_count":3,"risk_level":3},"map":{"path":"assets/maps/%s.png"%name,"environment":"wasteland" if "wasteland" in name else "city"},"squad":[{"name":"Rook","role":"samurai","hp":24,"max_hp":24,"portrait_path":"assets/ui/portraits/agent_male_01.png"},{"name":"Longshot","role":"sniper","hp":18,"max_hp":24,"portrait_path":"assets/ui/portraits/agent_male_02.png"},{"name":"Oracle","role":"psi","hp":16,"max_hp":20,"portrait_path":"assets/ui/portraits/agent_male_03.png"}]}
		if candidate_ratio>0:payload.map["presentation"]={"human_height_ratio":candidate_ratio}
		var map_fingerprint := fingerprint
		var native_map_digest := ""
		if not portable_maps.is_empty():
			var native_path := portable_root.path_join(portable_maps[name])
			payload.map["model_3d"] = native_path
			native_map_digest = FileAccess.get_sha256(native_path)
			map_fingerprint = (fingerprint + native_map_digest).sha256_text()
		if "--entity-showcase" in args:payload.mission["enemy_theme"]="corp_samurai"
		var file := FileAccess.open(output.path_join("handoff.json"),FileAccess.WRITE)
		if not portable_maps.is_empty():
			# The native fixture also runs without the optional support units.
			var identities := ["agent_diverse_01_neon_blade", "agent_diverse_04_trench_sniper", "agent_diverse_05_psi_doctor"]
			for index in identities.size():
				payload.squad[index]["visual_asset"] = identities[index]
		if "--entities" in args:
			payload["support_assets"]=[{"name":"Mantis","asset_type":"power_armor","hp":40},{"name":"Combat Robot","asset_type":"combat_robot","hp":36}]
			if not portable_maps.is_empty():
				payload["support_assets"][0]["visual_asset"] = "power_armor"
				payload["support_assets"][1]["visual_asset"] = "robot_combat"
		if not tracked_move_actor.is_empty():
			payload.squad[0]["visual_asset"] = tracked_move_actor
		if "--armor-pair" in args:
			payload.squad = []
			payload["support_assets"] = [
				{"name": "Mantis", "asset_type": "power_armor", "visual_asset": "power_armor", "hp": 40, "action_points": 4, "actions": ["Move", "Defend", "Rifle Burst", "Servo Punch"]},
				{"name": "Aegis", "asset_type": "power_armor", "visual_asset": "power_armor_aegis", "hp": 40, "action_points": 4, "actions": ["Move", "Defend", "Plasma Shot", "Shield Bash"]},
			]
		if not authentic_payload.is_empty():
			payload = authentic_payload
		file.store_string(JSON.stringify(payload));file.close()
		var started_usec:=Time.get_ticks_usec()
		seed(2085)
		scene=load("res://scenes/combat_mission_ui.tscn").instantiate()
		scene.handoff_path=output.path_join("handoff.json")
		root.add_child(scene)
		assert(scene._hud.map_fallback_active == not scene._battlefield.has_environment_model(),
			"Combat HUD must identify an unavailable native map")
		if native_capture and not scene._battlefield.has_environment_model():
			push_error("Capture fell back from native 3D: " + name)
			quit(1)
			return
		# Other runtime tests toggle persistent preferences. Capture fixtures must
		# choose their own mode instead of sampling another process's setting.
		scene.environment_depth_enabled=intended_depth
		scene._set_visual_quality(capture_quality)
		await create_timer(.05 if art_review else 2.15).timeout
		if art_review:scene._banner.hide() # Inspect scenery after the transient turn announcement.
		assert(scene.environment_depth_enabled==intended_depth)
		if "--entities" in args:
			if "--giant-target" in args:
				scene.enemy_units[0]["visual_asset"] = "enemy_giant_robot_20_command_titan"
			scene.enemy_units[1]["visual_asset"]="enemy_corp_37_robot_grunt"
			scene.enemy_units[2]["visual_asset"]="enemy_corp_37_power_armor_grunt"
			scene.enemy_units[2]["enemy_theme"]="corp_37_power_armor"
			scene._spawn_all_tokens()
		if polish or art_review: stage_polish_scene()
		if native_capture:
			await process_frame
			await RenderingServer.frame_post_draw
			if not verify_native_combatants():
				quit(1)
				return
		var tracked_move_checked := false
		for dimensions: Vector2i in [Vector2i(1280,720),Vector2i(1920,1080),Vector2i(2560,1440)]:
			if selected_size!=Vector2i.ZERO and dimensions!=selected_size: continue
			root.size=dimensions
			await process_frame
			await process_frame
			if scene.has_method("_frame_squad"):scene._frame_squad()
			if scale_comparison:
				scene._camera.zoom=Vector2.ONE*scene._overview_zoom()*1.65
				scene._camera.position=scene._battlefield.uv_to_world(Vector2(.5,.5))
				scene._camera.force_update_scroll()
			scene.selected_action="MOVE";scene._sync_display()
			if polish or art_review: preview_polish_route()
			if not tracked_move_actor.is_empty() and not tracked_move_checked:
				if not await verify_tracked_move(tracked_move_actor, output, "--tracked-turn" in args):
					quit(1)
					return
				tracked_move_checked = true
				if "--check-pod-cutaway" in args and not verify_pod_cutaway():
					quit(1)
					return
			if "--armor-pair" in args and not tracked_move_checked:
				var board = scene._battlefield
				var first: Vector2 = board.cell_to_world(scene._cell_position(scene.player_units[0]))
				var second: Vector2 = board.cell_to_world(scene._cell_position(scene.player_units[1]))
				scene._camera.position = first.lerp(second, 0.5)
				scene._camera.zoom = Vector2.ONE * scene._close_zoom()
				scene._camera.force_update_scroll()
				for index in range(2):
					scene.active_player_index = index
					scene._sync_display()
					var armor: Node3D = board._actor_models["p%d" % index].model
					assert_armor_body_grade(armor, 0.63 if index == 0 else 1.0)
					if not await verify_tracked_move(["power_armor", "power_armor_aegis"][index], output, false):
						quit(1)
						return
				tracked_move_checked = true
			if "--prop-focus" in args or "--new-prop-focus" in args or "--assembly-focus" in args or "--furniture-focus" in args:
				var annotations: Array=focus_art.get(name+".png",{}).get("props",[])
				for annotation: Dictionary in annotations:
					if not bool(annotation.enabled):continue
					if not focus_object.is_empty() and annotation.source_object_id!=focus_object:continue
					if "--new-prop-focus" in args and annotation.get("source_review","")!="detail_crop_sheet":continue
					if "--assembly-focus" in args and not annotation.has("assembly"):continue
					if "--furniture-focus" in args and annotation.asset not in ["single_bed","field_cot","transit_bench2","transit_bench4"]:continue
					var b: Array=annotation.bounds_uv
					scene._camera.zoom=Vector2.ONE*minf(scene._close_zoom(),scene._overview_zoom()*2.2)
					scene._camera.position=scene._battlefield.uv_to_world(Vector2((b[0]+b[2])*.5,(b[1]+b[3])*.5))+Vector2(0,scene.size.y*.06/scene._camera.zoom.y)
					scene._camera.force_update_scroll()
					break
			var floor_occluder: Node3D
			if not native_focus.is_empty():
				var board = scene._battlefield
				var mesh := board._environment_view.find_child(native_focus, true, false) as MeshInstance3D
				if mesh == null:
					push_error("Missing native focus mesh: " + native_focus)
					quit(1)
					return
				if expose_focus_floor:
					floor_occluder = mesh.get_parent() as Node3D
					assert(floor_occluder != null and str(floor_occluder.name).begins_with("Occludable_"))
				var visible_cells := {}
				for row in board.GRID_ROWS:
					for column in board.GRID_COLS:
						visible_cells[Vector2i(column, row)] = true
				board.set_fog(visible_cells, {})
				scene._camera.zoom = Vector2.ONE * scene._close_zoom()
				scene._camera.position = board._environment_point_to_world(mesh.to_global(mesh.get_aabb().get_center()))
				scene._camera.force_update_scroll()
			await process_frame
			await RenderingServer.frame_post_draw
			var path := output.path_join("%s-%dx%d%s.png"%[name,dimensions.x,dimensions.y,"-before" if baseline else ""])
			assert(root.get_texture().get_image().save_png(path)==OK)
			if is_instance_valid(floor_occluder):
				var was_visible := floor_occluder.visible
				floor_occluder.hide()
				await process_frame
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(path.get_basename() + "-floor.png") == OK)
				floor_occluder.visible = was_visible
			if "--entities" in args and not scene.vehicle_units.is_empty():
				var original_position: Vector2=scene._camera.position
				var original_zoom: Vector2=scene._camera.zoom
				for vehicle_index in range(scene.vehicle_units.size()):
					var vehicle=scene._unit_tokens["v%d"%vehicle_index]
					scene._camera.zoom=Vector2.ONE*minf(scene._close_zoom(),dimensions.y*.38/vehicle._body_height())
					scene._camera.position=vehicle.position-Vector2(0,vehicle._body_height()*.4)
					scene._camera.force_update_scroll()
					await process_frame
					await RenderingServer.frame_post_draw
					var suffix: String="vehicle" if vehicle_index==0 else "vehicle-%d"%vehicle_index
					assert(root.get_texture().get_image().save_png(output.path_join("%s-%dx%d-%s.png"%[name,dimensions.x,dimensions.y,suffix]))==OK)
				scene._camera.position=original_position;scene._camera.zoom=original_zoom
				scene._camera.force_update_scroll()
			if "--wall-overlay" in args:
				scene._battlefield.debug_walls_visible=true
				scene._battlefield.queue_redraw()
				await process_frame
				await RenderingServer.frame_post_draw
				assert(root.get_texture().get_image().save_png(output.path_join("%s-%dx%d-walls.png"%[name,dimensions.x,dimensions.y]))==OK)
				scene._battlefield.debug_walls_visible=false
				scene._battlefield.queue_redraw()
			if polish:
				await capture_polish_target(output,"%s-%dx%d"%[name,dimensions.x,dimensions.y])
			if four_angles:
				await capture_map_angles(output, "%s-%dx%d" % [name, dimensions.x, dimensions.y])
			if art_review:
				await verify_interactions()
			if "--entities" in args:
				var native_actors := 0
				for token in scene._unit_tokens.values():
					var cell: Vector2i = scene._cell_position(token.unit_data)
					var ground: Vector2 = scene._battlefield.cell_to_world(cell)
					assert(token.position.is_equal_approx(ground), "token origin must follow its tactical cell")
					if not token.model_body_visible:
						native_actors += 1
						continue
					assert(token._art_sprite.visible and token._cast_shadow.visible)
					assert(token._cast_shadow.texture==token._art_sprite.texture)
					assert(token._cast_shadow.region_rect==token._art_sprite.region_rect)
					assert(token._art_sprite.scale.x==token._art_sprite.scale.y,"source aspect is preserved")
					assert(token.modulate.a==1.0,"no ghost opacity")
					if token._art_sprite.texture != token.atlas:
						var body: Rect2 = token._visible_body_rect()
						assert(absf(body.end.y) < 0.001, "static portrait feet must meet the token origin: %s" % body.end.y)
					if token.unit_id<1000:
						assert(token.hit_test_screen(token.get_global_transform_with_canvas()*token._visible_body_rect().get_center()),"all combat entity families retain picking")
				if not portable_maps.is_empty():
					assert(native_actors > 0, "portable capture must include native actors")
			if not baseline and not polish and not art_review and scene._battlefield.has_method("uv_to_world"):
				await verify_interactions()
				# Extra close framing verifies the requested larger visible characters.
				scene._camera.zoom=Vector2.ONE*scene._close_zoom()
				var actor: Node2D=scene._unit_tokens["p0"]
				scene._camera.position=actor.position-Vector2(0,scene.size.y*.05/scene._camera.zoom.y)
				await process_frame
				await RenderingServer.frame_post_draw
				root.get_texture().get_image().save_png(output.path_join("%s-%dx%d-close.png"%[name,dimensions.x,dimensions.y]))
		var active_sprites:=0
		var completion_patches:=0
		for prop in scene._visual_obstacles:
			if not prop._sprite.is_empty():
				active_sprites+=1
				completion_patches+=prop.floor.get("patches",[]).size()
		if art_review and scene.environment_depth_enabled and scene._battlefield.top_down:
			var expected: int=preload("res://scripts/environment_catalog.gd").art_walls("assets/maps/"+name+".png").size()
			assert(active_sprites==expected,"every annotated resource must actually render")
			var expected_patches:=0
			for annotation: Dictionary in preload("res://scripts/environment_catalog.gd").art_maps().get(name+".png",{}).get("props",[]):
				if bool(annotation.enabled):expected_patches+=1+annotation.get("erase_overhang_uv",[]).size()
			assert(completion_patches==expected_patches,"authored overhang masks must be rendered with their object")
		var benchmark: Dictionary={}
		if gpu_benchmark:
			benchmark=await benchmark_rendered_frames(benchmark_frames)
			if "--benchmark-active-effects" in args:
				benchmark["active_effects"] = await benchmark_rendered_frames(benchmark_frames, true)
		catalogue_report.append({"human_ratio_requested":candidate_ratio,"human_ratio_applied":scene._battlefield.human_height_ratio,"scale_comparison_only":scale_comparison,"scale_calibration_status":"NOT VERIFIED","map":name+".png","elapsed_ms":(Time.get_ticks_usec()-started_usec)/1000.0,"static_memory_bytes":OS.get_static_memory_usage(),"props":scene._visual_obstacles.size(),"rendered_sprites":active_sprites,"projection":"top_down" if scene._battlefield.top_down else "isometric","native_render":scene._battlefield.has_environment_model(),"projection_and_zoom_checked":polish or art_review,"capture_signature":map_fingerprint,"entity_families_checked":"--entities" in args,"vehicle_count":scene.vehicle_units.size(),"gpu_benchmark":benchmark})
		if not authentic_payload.is_empty():
			var allies: Array[Dictionary] = []
			for index in scene.player_units.size():
				var unit: Dictionary = scene.player_units[index]
				var actor: Node3D = scene._battlefield._actor_models.get("p%d" % index, {}).get("model")
				allies.append({
					"name": unit.get("name", ""),
					"visual_asset": unit.get("visual_asset", ""),
					"model_key": str(actor.get_meta("catalogue_model_key", "")) if is_instance_valid(actor) else "",
				})
			var enemies: Array[Dictionary] = []
			for index in scene.enemy_units.size():
				var enemy: Dictionary = scene.enemy_units[index]
				var key := "e%d" % index
				var token = scene._unit_tokens.get(key)
				var actor: Node3D = scene._battlefield._actor_models.get(key, {}).get("model")
				enemies.append({
					"theme": enemy.get("enemy_theme", ""),
					"subtype": enemy.get("enemy_subtype", ""),
					"visual_asset": enemy.get("visual_asset", ""),
					"token_visual": token.visual_key if is_instance_valid(token) else "",
					"native_model": is_instance_valid(actor),
					"model_key": str(actor.get_meta("catalogue_model_key", "")) if is_instance_valid(actor) else "",
				})
			catalogue_report[-1].merge({"mission": payload.mission.get("id", ""), "mission_theme": payload.mission.get("enemy_theme", ""),
				"allies": allies, "enemies": enemies})
		catalogue_report[-1]["native_render"] = scene._battlefield.has_environment_model()
		if not native_map_digest.is_empty():
			catalogue_report[-1]["native_map_sha256"] = native_map_digest
		var report:=FileAccess.open(output.path_join("native-report.json"),FileAccess.WRITE)
		report.store_string(JSON.stringify(catalogue_report,"  "));report.close()
		scene.queue_free();await process_frame
	print("COMBAT_21_CAPTURE_PASSED")
	quit()

func benchmark_rendered_frames(frame_count: int, active_effects := false) -> Dictionary:
	# Render-changing workload: camera movement, unit animation, environment depth
	# and HUD remain active. Tactical state and collision data are untouched.
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	for warmup in range(60):
		scene._camera.position.x+=sin(float(warmup)*.17)*.08
		await RenderingServer.frame_post_draw
	var samples: Array[float]=[]
	var bursts := 0
	var next_burst := 0
	var started:=Time.get_ticks_usec()
	var previous_frame := started
	for frame in range(frame_count):
		scene._camera.position+=Vector2(sin(float(frame)*.11),cos(float(frame)*.07))*.22
		scene._camera.zoom=Vector2.ONE*(scene._overview_zoom()*(1.0+sin(float(frame)*.031)*.025))
		if active_effects and Time.get_ticks_usec() >= next_burst:
			var source: Vector2 = scene._unit_tokens["p0"].position - Vector2(0, 20)
			var target := source + Vector2(110, 30)
			scene._visual_fx.burst("fire", source, target)
			scene._visual_fx.burst("emp", source, target + Vector2(40, -20))
			scene._visual_fx.burst("explosion", Vector2.ZERO, target, 0.24)
			bursts += 3
			next_burst = Time.get_ticks_usec() + 350000
		await RenderingServer.frame_post_draw
		var rendered := Time.get_ticks_usec()
		samples.append((rendered-previous_frame)/1000.0)
		previous_frame = rendered
	var elapsed_ms:=(Time.get_ticks_usec()-started)/1000.0
	samples.sort()
	var total:=0.0
	for sample in samples:total+=sample
	var p95_index:=mini(samples.size()-1,int(ceil(samples.size()*.95))-1)
	return {
		"adapter":RenderingServer.get_video_adapter_name(),
		"vendor":RenderingServer.get_video_adapter_vendor(),
		"renderer":RenderingServer.get_current_rendering_method(),
		"frames":frame_count,
		"effect_bursts":bursts,
		"elapsed_ms":elapsed_ms,
		"average_frame_ms":total/samples.size(),
		"p95_frame_ms":samples[p95_index],
		"fps_at_p95_frame_time":1000.0/maxf(samples[p95_index],.001),
		"average_fps":float(frame_count)*1000.0/maxf(elapsed_ms,.001),
		"static_memory_bytes":OS.get_static_memory_usage(),
		"peak_static_memory_bytes":OS.get_static_memory_peak_usage()
	}
func verify_pod_cutaway() -> bool:
	var hidden := false
	var visible := false
	for entry: Dictionary in scene._battlefield._occluders:
		if "_pods" in str(entry.group.name):
			hidden = hidden or not entry.group.visible
			visible = visible or entry.group.visible
	if not hidden or not visible:
		push_error("Expected the selected operative's foreground pods alone to cut away")
	return hidden and visible


func verify_native_combatants() -> bool:
	var checked := 0
	for key: String in scene._unit_tokens:
		var token = scene._unit_tokens[key]
		if not token.is_visible_in_tree() or token.displayed_hp() <= 0:
			continue
		var model: Node3D = scene._battlefield._actor_models.get(key, {}).get("model")
		var declared := str(token.unit_data.get("visual_asset", ""))
		if not is_instance_valid(model) or not model.is_visible_in_tree() or token.model_body_visible:
			push_error("Visible combatant fell back to a sprite: %s (%s)" % [key, declared])
			return false
		if not declared.is_empty() and str(model.get_meta("catalogue_model_key", "")) != "individual/" + declared:
			push_error("Visible combatant did not use its exact 3D model: %s (%s)" % [key, declared])
			return false
		checked += 1
	if checked == 0:
		push_error("No visible combatants were checked")
	return checked > 0


func capture_map_angles(output: String, capture_name: String) -> void:
	var initial: int = scene._battlefield.environment_quarter_turns
	var rotate := InputEventKey.new()
	rotate.keycode = KEY_E
	rotate.pressed = true
	for step in range(4):
		var angle := posmod(initial + step, 4)
		assert(scene._battlefield.environment_quarter_turns == angle)
		scene._frame_squad()
		scene._camera.force_update_scroll()
		await process_frame
		await RenderingServer.frame_post_draw
		var path := output.path_join("%s-angle-%d.png" % [capture_name, angle])
		assert(root.get_texture().get_image().save_png(path) == OK)
		scene._gui_input(rotate)
	assert(scene._battlefield.environment_quarter_turns == initial)


func assert_armor_body_grade(armor: Node3D, grade: float) -> void:
	var checked := 0
	for mesh: MeshInstance3D in armor.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(surface) as BaseMaterial3D
			if source == null or source.resource_name != "Material_0":
				continue
			var active := mesh.get_active_material(surface) as BaseMaterial3D
			assert(is_equal_approx(active.albedo_color.g, source.albedo_color.g * grade))
			assert(active.albedo_texture == source.albedo_texture)
			checked += 1
	assert(checked > 0)


func verify_tracked_move(visual_id: String, output: String, turn_camera: bool) -> bool:
	var board = scene._battlefield
	assert(board._actor_scenes.get("individual/" + visual_id) != null)
	var index: int = scene.active_player_index
	var key := "p%d" % index
	var token = scene._unit_tokens[key]
	var model: Node3D = board._actor_models[key].model
	var unit: Dictionary = scene.player_units[index]
	assert(unit.visual_asset == visual_id and not token.model_body_visible)
	assert(model.get_meta("catalogue_model_key", "") == "individual/" + visual_id)
	var origin := model.position
	var before_ap := int(unit.ap)
	var route: Array[Vector2i] = []
	var airframe := model.find_child("HoverAirframe", true, false) as Node3D
	if airframe != null:
		assert(is_equal_approx(airframe.global_basis.get_scale().x, 2.2))
		assert(model.get_child(0).position.y > 0.18)
	for cell: Vector2i in board.move_range_cells:
		var candidate: Array[Vector2i] = board.find_path(scene._cell_position(unit), cell, scene._player_known_occupied_cells())
		if candidate.size() == 3 and (not turn_camera or candidate[1] - candidate[0] != candidate[2] - candidate[1]):
			route = candidate
			break
	assert(route.size() == 3, "Fixture requires a legal two-cell route")
	var zoom_fraction := 0.0
	if turn_camera:
		scene._zoom_at(scene.size * 0.5, 1.5)
		zoom_fraction = scene._camera.zoom.x / scene._close_zoom()
	scene._move_active_unit_to(route[-1])
	assert(scene._cell_position(unit) == route[-1] and int(unit.ap) == before_ap - 2)
	assert(token.is_moving())
	var initial_orientation: int = board.environment_quarter_turns
	if turn_camera:
		var rotate := InputEventKey.new()
		rotate.keycode = KEY_E
		rotate.pressed = true
		scene._gui_input(rotate)
		assert(board.environment_quarter_turns == initial_orientation)
	var observed_interpolation := false
	var observed_airframe_move := false
	var uses_wheels := model.has_meta("wheel_radius")
	var observed_wheel_move := false
	var uses_treads := model.has_meta("tread_player")
	var observed_tread_move := false
	if visual_id == "vehicle_terrestrial_military_09_anti_air_truck":
		assert(uses_wheels, "The anti-air truck needs its wheel animation")
	if visual_id == "vehicle_terrestrial_military_07_drone_command_halftrack":
		assert(uses_treads, "The command half-track needs its tread animation")
	var observed_walk := false
	var is_armor := visual_id in ["power_armor", "power_armor_aegis"]
	var needs_walk := is_armor or visual_id.begins_with("agent_") or visual_id.begins_with("enemy_giant_robot_")
	var captured_movement := false
	for frame in range(240):
		await RenderingServer.frame_post_draw
		if token.is_moving() and model.position.distance_to(origin) > 0.01:
			observed_interpolation = true
			if needs_walk:
				var player := model.get_meta("animation_player") as AnimationPlayer
				observed_walk = observed_walk or player.current_animation == "Walk"
			if is_armor:
				assert(token._health_bar_rect(false).end.y < token.native_health_top)
			if model.has_meta("vehicle_bounds"):
				var bounds: AABB = model.get_meta("vehicle_bounds")
				var projected_top := INF
				for corner in range(8):
					var point: Vector2 = board._environment_point_to_world(model.to_global(bounds.get_endpoint(corner)))
					projected_top = minf(projected_top, point.y - token.position.y)
				var bar: Rect2 = token._health_bar_rect(false)
				assert(bar.end.y < projected_top,
					"Health bar must clear the projected moving hull: %f >= %f" % [bar.end.y, projected_top])
			if airframe != null:
				var animation := model.get_meta("animation_player") as AnimationPlayer
				observed_airframe_move = observed_airframe_move or animation.current_animation == "Walk"
			if uses_wheels:
				var phase := float(model.get_meta("wheel_phase", 0.0))
				observed_wheel_move = observed_wheel_move or phase > 0.0
			if uses_treads:
				var phase := float(model.get_meta("tread_phase", 0.0))
				observed_tread_move = observed_tread_move or phase > 0.0
			if not captured_movement and model.position.distance_to(origin) >= 0.5:
				captured_movement = true
				if model.has_meta("health_vertices"):
					var pose_top := INF
					for mesh: MeshInstance3D in model.get_meta("pick_meshes"):
						var posed: Mesh = mesh.mesh if mesh.skin == null else mesh.bake_mesh_from_current_skeleton_pose()
						assert(posed != null)
						for surface in posed.get_surface_count():
							for vertex: Vector3 in posed.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
								var world: Vector2 = board._environment_point_to_world(mesh.to_global(vertex))
								pose_top = minf(pose_top, world.y - token.position.y)
					var bar: Rect2 = token._health_bar_rect(false)
					var gap: float = (pose_top - bar.end.y) / token._screen_pixel().y
					print("NATIVE_MOVING_HEALTH_GAP ", visual_id, " ", gap)
					assert(gap > 0.0 and gap < 35.0, "Health bar must remain close to the moving silhouette")
				assert(root.get_texture().get_image().save_png(output.path_join(visual_id + "-moving.png")) == OK)
		if not token.is_moving():
			await RenderingServer.frame_post_draw
			break
	assert(observed_interpolation and captured_movement and not token.is_moving())
	assert(airframe == null or observed_airframe_move)
	assert(not uses_wheels or observed_wheel_move)
	assert(not uses_treads or observed_tread_move)
	assert(not needs_walk or observed_walk)
	var expected := Vector3(route[-1].x + 0.5 - board.GRID_COLS * 0.5, 0.0,
		route[-1].y + 0.5 - board.GRID_ROWS * 0.5)
	assert(model.position.distance_to(expected) < 0.001)
	if turn_camera:
		assert(board.environment_quarter_turns == posmod(initial_orientation + 1, 4))
		var final_leg := route[-1] - route[-2]
		var expected_heading := atan2(final_leg.x, final_leg.y) + float(model.get_meta("facing_offset", 0.0))
		assert(absf(angle_difference(model.rotation.y, expected_heading)) < 0.01,
			"Camera rotation must preserve the unit's heading on the final leg")
		assert(is_equal_approx(scene._camera.zoom.x / scene._close_zoom(), zoom_fraction),
			"Rotating after a move must preserve the selected native zoom")
		assert(root.get_texture().get_image().save_png(output.path_join(visual_id + "-rotated.png")) == OK)
	print("TRACKED_COMBAT_MOVE_PASS ", visual_id, " ", route, " ap=", before_ap, "->", unit.ap)
	return true

func verify_interactions() -> void:
	var board=scene._battlefield
	var before := JSON.stringify([scene.player_units,scene.enemy_units,scene.cover_nodes,scene.objective])
	for unit: Dictionary in scene.player_units:
		var cell: Vector2i = scene._cell_position(unit)
		assert(board.world_to_cell(board.cell_to_world(cell))==cell)
		var uv := (Vector2(cell)+Vector2(.5,.5))/Vector2(40,28)
		assert(board.cell_to_world(cell).distance_to(board.uv_to_world(uv))<.01)
	var cursor := Vector2(root.size)*.5
	var point: Vector2 = scene._camera.position+(cursor-Vector2(root.size)*.5)/scene._camera.zoom.x
	scene._zoom_at(cursor,1.3)
	var after: Vector2 = scene._camera.position+(cursor-Vector2(root.size)*.5)/scene._camera.zoom.x
	assert(point.distance_to(after)<.01)
	assert(JSON.stringify([scene.player_units,scene.enemy_units,scene.cover_nodes,scene.objective])==before)

func stage_polish_scene() -> void:
	# Only QA fixture positions change; source maps and real collisions remain intact.
	var layout = load("res://scripts/map_wall_layout.gd")
	var arena: Array[Vector2i] = layout.largest_floor_region(scene._battlefield,Vector2i(18,14))
	var occupied: Array[Vector2i] = []
	for group: Array in [scene.player_units,scene.enemy_units]:
		for index in range(group.size()):
			var desired_players := [Vector2i(16,14),Vector2i(12,16),Vector2i(16,18)]
			var desired_enemies := [Vector2i(20,13),Vector2i(22,15),Vector2i(22,18)]
			var desired: Vector2i
			if group==scene.player_units:desired=desired_players[index] if index<3 else Vector2i(10+(index-3)*9,20)
			else:desired=desired_enemies[index%3]
			var best := Vector2i(-1,-1)
			var distance := 99999
			for cell: Vector2i in arena:
				var d := absi(cell.x-desired.x)+absi(cell.y-desired.y)
				if d<distance and cell not in occupied:
					best=cell;distance=d
			group[index]["position"]=best
			occupied.append(best)
	# Put the selected contact on a genuine open firing lane for target-card QA.
	var origin: Vector2i = scene._cell_position(scene.player_units[0])
	var preferred: Vector2 = scene._battlefield.cell_to_world(origin)+Vector2(scene._battlefield.iso_tw*3,0)
	var target_cell: Vector2i = scene._cell_position(scene.enemy_units[0])
	var best_score := INF
	for cell: Vector2i in arena:
		var distance := absi(cell.x-origin.x)+absi(cell.y-origin.y)
		if cell in occupied or distance<3 or distance>6: continue
		if not scene._battlefield.has_los(origin,cell): continue
		var score: float = scene._battlefield.cell_to_world(cell).distance_to(preferred)
		if score<best_score:
			target_cell=cell;best_score=score
	scene.enemy_units[0]["position"]=target_cell
	scene._resize_tokens()

func preview_polish_route() -> void:
	var board = scene._battlefield
	var origin: Vector2i = scene._cell_position(scene.player_units[0])
	var best := origin
	var distance := 0.0
	var occupied: Array[Vector2i] = scene._player_known_occupied_cells()
	for cell: Vector2i in board.reachable_cells(origin, 4, occupied):
		if scene._is_cell_occupied(cell,0,-1): continue
		var route: Array[Vector2i] = board.find_path(origin, cell, occupied)
		var score: float = board.cell_to_world(cell).x-board.cell_to_world(origin).x
		if route.size()==5 and score>distance:
			best=cell;distance=score
	board.hovered_cell=best
	scene._visual_cell_hovered(best)
	if best!=origin: assert(board._route_preview_geometry().cost==4)

func capture_polish_target(output: String, label: String) -> void:
	await verify_interactions()
	scene._frame_squad()
	scene.selected_action="Rifle Burst"
	scene.selected_target_index=0
	scene._sync_display()
	var actor: Node2D=scene._unit_tokens["p0"]
	var enemy: Node2D=scene._unit_tokens["e0"]
	# Simulate a player pan for the detail capture; zoom and projection stay exact.
	scene._camera.position=(actor.position+enemy.position)*.5+Vector2(0,scene.size.y*.07/scene._camera.zoom.y)
	var effect=scene._visual_fx
	effect.burst("plasma",actor.position-Vector2(0,actor._sh*.55),enemy.position-Vector2(0,enemy._sh*.5))
	effect.burst("heal",actor.position,actor.position)
	effect._process(.24)
	effect.set_process(false)
	await process_frame
	await RenderingServer.frame_post_draw
	if "--giant-target" in OS.get_cmdline_user_args():
		var bounds: Rect2 = scene._battlefield.actor_body_canvas_rect(enemy)
		assert(bounds.has_area())
		var panel: Rect2 = scene._hud.get_global_transform_with_canvas() * scene._hud._target_rect
		assert(panel.has_area() and not panel.intersects(bounds), "Target panel covers the projected giant")
		print("NATIVE_GIANT_TARGET_PANEL_PASS ", bounds, " panel=", panel)
	assert(root.get_texture().get_image().save_png(output.path_join(label+"-target-fx.png"))==OK)
	effect.effects.clear()
	effect.queue_redraw()
	if "--giant-target" in OS.get_cmdline_user_args():
		await verify_giant_target_edges(enemy, output, label)
	if label=="city_industrial_factory_floor-1920x1080" and "--effects-showcase" in OS.get_cmdline_user_args():
		for kind in ["fire","impact","explosion","heal","psi","melee"]:
			effect.effects.clear()
			effect.burst(kind,actor.position-Vector2(0,actor._sh*.55),enemy.position-Vector2(0,enemy._sh*.5))
			effect._process(.26)
			effect.set_process(false)
			await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png(output.path_join(label+"-"+kind+".png"))
		effect.effects.clear()
		effect.queue_redraw()


func verify_giant_target_edges(enemy: Node2D, output: String, label: String) -> void:
	var board = scene._battlefield
	var camera: Camera2D = scene._camera
	camera.zoom = Vector2.ONE * scene._close_zoom()
	camera.force_update_scroll()
	await process_frame
	var pixels := Vector2(root.size)
	var view := Rect2(Vector2.ZERO, pixels)
	for index in range(4):
		var left := index % 2 == 0
		var top := index < 2
		var desired := Vector2(62.0 if left else pixels.x - 62.0, 164.0 if top else pixels.y * .76)
		var bounds: Rect2 = board.actor_body_canvas_rect(enemy)
		camera.position += (bounds.get_center() - desired) / camera.zoom
		camera.force_update_scroll()
		await process_frame
		await RenderingServer.frame_post_draw
		bounds = board.actor_body_canvas_rect(enemy)
		assert(bounds.get_center().distance_to(desired) < 3.0, "Target must be framed by the chosen edge")
		var panel: Rect2 = scene._hud.get_global_transform_with_canvas() * scene._hud._target_rect
		assert(panel.has_area() and view.encloses(panel) and not panel.intersects(bounds),
			"Panel must stay on-screen and clear of the projected target at corner %d" % index)
		assert(root.get_texture().get_image().save_png(output.path_join("%s-giant-edge-%d.png" % [label, index])) == OK)
	scene._end_player_turn()
	await RenderingServer.frame_post_draw
	assert(scene.turn_side == "enemy" and scene._hud.target_info.is_empty() and not scene._hud._target_rect.has_area())
	assert(root.get_texture().get_image().save_png(output.path_join(label + "-giant-enemy-phase.png")) == OK)
	print("NATIVE_GIANT_TARGET_EDGES_PASS ", label)
