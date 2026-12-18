extends "res://scripts/studio_stage.gd"
const Surfaces = preload("res://scripts/studio_materials.gd")
var skeleton: Skeleton3D
var face: MeshInstance3D
var fringe: Array[MeshInstance3D] = []
var shoulders := {}
var skin := ShaderMaterial.new()
var enamel: Array[StandardMaterial3D] = []

func setup_human(filename: String, lip_center := Vector2(.5,.706), span := .295, tint := Color.WHITE) -> void:
	var actor := load_actor(filename)
	if not actor:
		return
	skeleton = actor.find_children("*", "Skeleton3D", true, false).front()
	face = dress(actor, filename, skin, lip_center, span)
	if "--clay" not in OS.get_cmdline_user_args():
		for tooth: MeshInstance3D in actor.find_children("Incisors*","MeshInstance3D",true,false):
			var finish := tooth.get_active_material(0) as StandardMaterial3D
			if finish and finish.vertex_color_use_as_albedo:
				enamel.append(finish)
	fringe = moving_locks(actor)
	shoulders = shoulder_panels(actor)
	if face == null:
		push_error("Missing portrait morphs")
		get_tree().quit(1)
		return
	setup_stage(tint)
	print("STUDIO_READY ", face.name, " ", skeleton.get_bone_count())

static func shoulder_panels(actor: Node3D) -> Dictionary:
	var panels := {}
	for panel: MeshInstance3D in actor.find_children("Jacket*","MeshInstance3D",true,false):
		for side in ["L","R"]:
			if panel.get_blend_shape_count() and panel.find_blend_shape_by_name("Reach"+side) >= 0:
				if not panels.has(side):
					panels[side] = []
				panels[side].append(panel)
	return panels

static func gather_shoulders(rig: Skeleton3D, panels: Dictionary, full_reach := .37) -> void:
	if panels.is_empty():
		return
	# Measure the elbow in chest space so leaning or turning does not
	# compress both sleeves. Use the final pose, including blended stops.
	var chest := rig.find_bone("Chest")
	var local := rig.get_bone_global_rest(chest).basis * rig.get_bone_global_pose(chest).basis.inverse()
	for side: String in panels:
		var arm := rig.get_bone_global_pose(rig.find_bone("Arm"+side)).origin
		var elbow := rig.get_bone_global_pose(rig.find_bone("Forearm"+side)).origin
		var reach := (local*(elbow-arm).normalized()).z
		var amount := smoothstep(-.13,full_reach,reach)
		for panel: MeshInstance3D in panels[side]:
			panel.set_blend_shape_value(panel.find_blend_shape_by_name("Reach"+side),amount)
			var back := panel.find_blend_shape_by_name("Backswing"+side)
			if back >= 0:
				panel.set_blend_shape_value(back,1.0-smoothstep(-.26,.17,reach))

static func moving_locks(actor: Node3D) -> Array[MeshInstance3D]:
	var locks: Array[MeshInstance3D] = []
	for strand: MeshInstance3D in actor.find_children("Lock*","MeshInstance3D",true,false):
		if strand.find_blend_shape_by_name("Sway") >= 0:
			locks.append(strand)
	return locks

func settle_curl(t: float, onset: float, second: float) -> void:
	# Evaluate the damped response from shot time so a seek and playback
	# give the same pose. The smaller return follows the second gesture.
	var turn_time := maxf(0., t-onset-.10)
	var recovery := maxf(0., t-second-.08)
	var swing := sin(6.7*turn_time)*exp(-2.28*turn_time)
	var rebound := sin(7.1*recovery)*exp(-2.52*recovery)
	var curl := .30+.88*swing-.37*rebound
	for strand in fringe:
		var amount := curl
		if strand.name.begins_with("Lock Sweep"):
			# Oracle's taller tufts trail the short arch by up to 55 ms.
			# Use the rest mesh, independent of skinning and playback order.
			var loft := smoothstep(1.650,1.657,strand.mesh.get_aabb().end.y)
			var lift := maxf(0., t-onset-.045-.055*loft)
			var back := maxf(0., t-second-.04-.045*loft)
			amount = .30+1.04*sin(8.7*lift)*exp(-3.1*lift)-.46*sin(9.*back)*exp(-3.4*back)
		strand.set_blend_shape_value(strand.find_blend_shape_by_name("Sway"),clampf(amount,0,1))

static func sway(locks: Array[MeshInstance3D], weight: float, veil: float) -> void:
	for strand in locks:
		var amount := veil if strand.name.begins_with("Lock Veil") else weight
		strand.set_blend_shape_value(strand.find_blend_shape_by_name("Sway"),clampf(amount,0,1))

static func dress(actor: Node3D, filename: String, skin_material: ShaderMaterial, lip_center: Vector2, span: float) -> MeshInstance3D:
	# The raincoat family shares the same cloth layers and seam names.
	var identity := filename.trim_suffix("_studio.glb")
	var slate := filename == "male47_studio.glb"
	var magenta := filename in ["female08_studio.glb","female03_studio.glb","female13_studio.glb","female18_studio.glb","female23_studio.glb"]
	var brushed_audio := filename == "female23_studio.glb"
	var fuchsia := filename in ["female03_studio.glb","female13_studio.glb"]
	var violet := filename in ["female29_studio.glb","female39_studio.glb","female07_studio.glb","female09_studio.glb","female17_studio.glb","female19_studio.glb","female20_studio.glb","female21_studio.glb","female22_studio.glb","female26_studio.glb","female27_studio.glb","female28_studio.glb","female30_studio.glb","female31_studio.glb","female32_studio.glb","female33_studio.glb","female34_studio.glb","female35_studio.glb","female36_studio.glb","female37_studio.glb","female38_studio.glb","female40_studio.glb","female41_studio.glb","female42_studio.glb","female43_studio.glb","female45_studio.glb","female46_studio.glb","female47_studio.glb","female48_studio.glb","female49_studio.glb","female50_studio.glb"]
	var receiver := filename in ["female02_studio.glb","female10_studio.glb","female01_studio.glb","female11_studio.glb","female12_studio.glb","female13_studio.glb","female16_studio.glb"]
	var platinum := filename in ["female01_studio.glb","female05_studio.glb","female11_studio.glb","female16_studio.glb"]
	var ash := filename in ["female05_studio.glb","female15_studio.glb","female25_studio.glb"]
	var oxide := filename == "female25_studio.glb"
	var cool_iris := filename in ["female17_studio.glb","female18_studio.glb","female20_studio.glb","female21_studio.glb","female22_studio.glb","female26_studio.glb","female27_studio.glb","female28_studio.glb"]
	var petrol := filename == "female30_studio.glb"
	var amber_headset := filename == "female31_studio.glb"
	var cyan_sweep := filename == "female32_studio.glb"
	var magenta_sweep := filename == "female33_studio.glb"
	var jade_braid := filename == "female34_studio.glb"
	var dark_bob := filename == "female35_studio.glb"
	var platinum_sweep := filename == "female36_studio.glb"
	var cyan_comms := filename == "female37_studio.glb"
	var rose_tie := filename == "female38_studio.glb"
	var blue_crop := filename == "female40_studio.glb"
	var gold_headset := filename == "female41_studio.glb"
	var teal_scarf := filename == "female42_studio.glb"
	var pink_comms := filename == "female43_studio.glb"
	var scarlet_crop := filename == "female45_studio.glb"
	var rose_platinum := filename == "female46_studio.glb"
	var rain_ponytail := filename == "female47_studio.glb"
	var lime_circuit := filename == "female48_studio.glb"
	var violet_comms := filename == "female49_studio.glb"
	var blue_radio := filename == "female50_studio.glb"
	var silver_headset := filename == "female16_studio.glb"
	var burgundy := filename == "female15_studio.glb"
	var lime := filename in ["female44_studio.glb","female04_studio.glb","female14_studio.glb","female24_studio.glb"]
	var tag := filename == "female04_studio.glb"
	if magenta or violet or lime or receiver or ash:
		filename = "null_studio.glb"
	var amber_armor := filename == "male01_studio.glb"
	var teal_oilskin := filename == "male02_studio.glb"
	var rose_glasses := filename == "male03_studio.glb"
	var copper_green := filename == "male04_studio.glb"
	var scarlet_collar := filename == "male05_studio.glb"
	var ochre_pockets := filename == "male06_studio.glb"
	var lime_regulator := filename == "male08_studio.glb"
	var violet_circuit := filename == "male09_studio.glb"
	var wet_curls := filename == "male10_studio.glb"
	var ochre_curls := filename == "male11_studio.glb"
	var teal_storm := filename == "male12_studio.glb"
	var magenta_crest := filename == "male13_studio.glb"
	var lime_warnings := filename == "male15_studio.glb"
	var wired_comms := filename == "male17_studio.glb"
	var amber_coil := filename == "male18_studio.glb"
	var violet_markers := filename == "male19_studio.glb"
	var bronze_latches := filename == "male21_studio.glb"
	var petrol_glasses := filename == "male22_studio.glb"
	var neon_lapel := filename == "male23_studio.glb"
	var green_optics := filename == "male24_studio.glb"
	var olive_radio := filename == "male26_studio.glb"
	var cyan_buckles := filename == "male27_studio.glb"
	var acid_facing := filename == "male28_studio.glb"
	var copper_scars := filename == "male29_studio.glb"
	var black_oilskin := filename == "male30_studio.glb"
	var amber_shells := filename == "male31_studio.glb"
	var teal_earring := filename == "male32_studio.glb"
	var pink_seams := filename == "male33_studio.glb"
	var copper_optics := filename == "male34_studio.glb"
	var lime_shoulders := filename == "male35_studio.glb"
	var ochre_harness := filename == "male36_studio.glb"
	var ash_sidecut := filename == "male37_studio.glb"
	var gold_buckles := filename == "male38_studio.glb"
	var violet_visor := filename == "male39_studio.glb"
	var teal_hardware := filename == "male40_studio.glb"
	var bronze_guard := filename == "male41_studio.glb"
	var plum_or_teal_coat := filename in ["male42_studio.glb","male43_studio.glb","male44_studio.glb","male45_studio.glb","male46_studio.glb","male48_studio.glb","male50_studio.glb"]
	var steel_blue := filename == "male07_studio.glb"
	var rain := filename == "male20_studio.glb"
	var signal_jacket := filename == "male25_studio.glb"
	if slate or steel_blue or rain or signal_jacket or amber_armor or teal_oilskin or rose_glasses or copper_green or scarlet_collar or ochre_pockets or lime_regulator or violet_circuit or wet_curls or ochre_curls or teal_storm or magenta_crest or lime_warnings or wired_comms or amber_coil or violet_markers or bronze_latches or petrol_glasses or neon_lapel or green_optics or olive_radio or cyan_buckles or acid_facing or copper_scars or black_oilskin or amber_shells or teal_earring or pink_seams or copper_optics or lime_shoulders or ochre_harness or ash_sidecut or gold_buckles or violet_visor or teal_hardware or bronze_guard or plum_or_teal_coat:
		filename = "oracle_studio.glb"
	var portrait_mesh: MeshInstance3D
	var insignia: ImageTexture
	if filename == "longshot_studio.glb":
		var ink := Image.new()
		if ink.load_svg_from_buffer(FileAccess.get_file_as_bytes("res://cinematics/materials/longshot_ink.svg")) == OK:
			ink.generate_mipmaps()
			insignia = ImageTexture.create_from_image(ink)
		else:
			push_error("Missing Longshot shoulder art")
	var rebuilt := actor.find_child("FacialLabHead",true,false) != null
	for model: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
		# The animated sleeve can swing into a tight crop before its rest
		# bounds do. Keep cuffs and their separate fasteners visible together.
		if model.skin:
			model.extra_cull_margin = .5
		if model.get_blend_shape_count() > 0 and model.find_blend_shape_by_name("RelaxL") >= 0:
			model.set_blend_shape_value(model.find_blend_shape_by_name("RelaxL"),1.0)
			model.set_blend_shape_value(model.find_blend_shape_by_name("RelaxR"),1.0)
		if rebuilt and model.name.begins_with("Lock Atelier"):
			var strands := ShaderMaterial.new()
			strands.shader = preload("res://shaders/studio_strands.gdshader")
			model.material_override = strands
		elif rebuilt and model.name.begins_with("Workshop lens"):
			var lens := ShaderMaterial.new()
			lens.shader = preload("res://shaders/lens.gdshader")
			model.material_override = lens
		elif rebuilt and model.name.begins_with("Workshop "):
			continue
		elif rebuilt and (model.name.begins_with("Silver ") or model.name == "Choker"):
			continue
		elif rebuilt and model.name == "Nape":
			var nape := ShaderMaterial.new()
			nape.shader = preload("res://shaders/echo_nape.gdshader")
			preload("res://scripts/neck.gd").apply(nape,identity)
			model.material_override = nape
		elif rebuilt and (model.name.ends_with("Body") or model.name in ["Neck weave","Collar welt"]):
			model.material_override = preload("res://scripts/studio_rebuilt.gd").cloth()
		elif model.name == "FacialLabHead":
			portrait_mesh = model
			preload("res://scripts/studio_rebuilt.gd").dress(model,skin_material,identity)
		elif model.get_blend_shape_count() > 0 and model.find_blend_shape_by_name("Blink") >= 0:
			portrait_mesh = model
			skin_material.shader = preload("res://shaders/studio_skin.gdshader")
			skin_material.set_shader_parameter("reject_gray_backdrop",brushed_audio)
			skin_material.set_shader_parameter("trimmed_beard",identity in ["male43","male46","male50"])
			skin_material.set_shader_parameter("chin_beard",identity == "male48")
			skin_material.set_shader_parameter("soft_beard",identity in ["male46","male50"])
			skin_material.set_shader_parameter("copper_stubble",identity == "male44")
			skin_material.set_shader_parameter("portrait", model.mesh.surface_get_material(0).albedo_texture)
			var lid_centers := {
				"longshot_studio.glb": Vector3(.5,.427,.126),
				"rook_studio.glb": Vector3(.512,.400,.152),
				"oracle_studio.glb": Vector3(.5,.362,.157)
			}
			skin_material.set_shader_parameter("lid_center",lid_centers.get(filename,Vector3.ZERO))
			if magenta or violet or lime or receiver or ash:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.383,.169))
			if blue_radio:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.417,.108))
			if violet_comms:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.403,.108))
			if lime_circuit:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.420,.105))
			if rain_ponytail:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.425,.107))
			if rose_platinum:
				skin_material.set_shader_parameter("lid_center",Vector3(.512,.392,.105))
			if scarlet_crop:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.410,.112))
			if pink_comms:
				skin_material.set_shader_parameter("lid_center",Vector3(.518,.409,.108))
			if teal_scarf:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.445,.113))
			if gold_headset:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.431,.104))
			if blue_crop:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.431,.105))
			if rose_tie:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.421,.102))
			if cyan_comms:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.403,.108))
			if platinum_sweep:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.396,.103))
			if dark_bob:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.420,.117))
			if jade_braid:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.390,.095))
			if magenta_sweep:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.427,.126))
			if cyan_sweep:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.433,.135))
			if amber_headset:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.425,.121))
			if petrol:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.45,.133))
			if rain or signal_jacket:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.369,.165))
			if amber_armor:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.448,.112))
			if teal_oilskin:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.405,.109))
			if rose_glasses:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.397,.106))
			if copper_green:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.395,.106))
			if scarlet_collar:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if ochre_pockets:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if lime_regulator:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if violet_circuit:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if wet_curls:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if ochre_curls:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if teal_storm:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if magenta_crest:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if lime_warnings:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if wired_comms:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if amber_coil:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if violet_markers:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if bronze_latches:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.413,.108))
			if petrol_glasses:
				skin_material.set_shader_parameter("lid_center",Vector3(.516,.410,.114))
			if neon_lapel:
				skin_material.set_shader_parameter("lid_center",Vector3(.503,.418,.109))
			if green_optics:
				skin_material.set_shader_parameter("lid_center",Vector3(.506,.375,.104))
			if olive_radio:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.388,.106))
			if cyan_buckles:
				skin_material.set_shader_parameter("lid_center",Vector3(.503,.361,.110))
			if acid_facing:
				skin_material.set_shader_parameter("lid_center",Vector3(.503,.380,.108))
			if copper_scars:
				skin_material.set_shader_parameter("lid_center",Vector3(.503,.395,.108))
			if black_oilskin:
				skin_material.set_shader_parameter("lid_center",Vector3(.502,.397,.108))
			if amber_shells:
				skin_material.set_shader_parameter("lid_center",Vector3(.505,.394,.109))
			if teal_earring:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.358,.108))
			if pink_seams:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.348,.108))
			if copper_optics:
				skin_material.set_shader_parameter("lid_center",Vector3(.503,.357,.109))
			if lime_shoulders:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.367,.109))
			if ochre_harness:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.368,.109))
			if ash_sidecut:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.383,.109))
			if gold_buckles:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.362,.109))
			if violet_visor:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.386,.109))
			if teal_hardware:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.368,.109))
			if bronze_guard:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.374,.109))
			if plum_or_teal_coat:
				skin_material.set_shader_parameter("lid_center",Vector3(.504,.383,.109))
			if steel_blue:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.375,.164))
			if slate:
				skin_material.set_shader_parameter("lid_center",Vector3(.5,.372,.165))
				skin_material.set_shader_parameter("socket_shade",1.)
				skin_material.set_shader_parameter("lip_shadow_span",Vector2(.14,.014))
			if filename == "null_studio.glb":
				skin_material.set_shader_parameter("complexion", Vector3(.65,.402,.262))
				skin_material.set_shader_parameter("bounce", .205)
			if filename == "oracle_studio.glb":
				skin_material.set_shader_parameter("neck_grain",true)
				skin_material.set_shader_parameter("complexion", Vector3(.565,.345,.216))
				skin_material.set_shader_parameter("bounce", .153)
			if insignia:
				skin_material.set_shader_parameter("shoulder_ink",insignia)
				skin_material.set_shader_parameter("has_ink",true)
			skin_material.set_shader_parameter("lip_center", lip_center)
			skin_material.set_shader_parameter("portrait_width", span)
			# Source strip along the jaw, short of the ears and implants.
			var jaw_strips := {"longshot_studio.glb":Vector2(.175,.228),
				"oracle_studio.glb":Vector2(.246,.318),"rook_studio.glb":Vector2(.192,.253)}
			skin_material.set_shader_parameter("jaw_strip", Vector2.ZERO if steel_blue or rain or signal_jacket or amber_armor or teal_oilskin or rose_glasses or copper_green or scarlet_collar or ochre_pockets or lime_regulator or violet_circuit or wet_curls or ochre_curls or teal_storm or magenta_crest or lime_warnings or wired_comms or amber_coil or violet_markers or bronze_latches or petrol_glasses or neon_lapel or green_optics or olive_radio or cyan_buckles or acid_facing or copper_scars or black_oilskin or amber_shells or teal_earring or pink_seams or copper_optics or lime_shoulders or ochre_harness or ash_sidecut or gold_buckles or violet_visor or teal_hardware or bronze_guard or plum_or_teal_coat else jaw_strips.get(filename,Vector2.ZERO))
			preload("res://scripts/studio_face_fit.gd").fit(model, skin_material, identity)
			model.material_override = skin_material
		else:
			var source := model.mesh.surface_get_material(0) as StandardMaterial3D
			source.specular_mode = BaseMaterial3D.SPECULAR_SCHLICK_GGX
			source.metallic_specular = 0.15
			if model.name.begins_with("Globe") or model.name.begins_with("Iris") or model.name.begins_with("Pupil"):
				var ocular := ShaderMaterial.new()
				ocular.shader = preload("res://shaders/studio_eye.gdshader")
				if burgundy:
					ocular.set_shader_parameter("pigment",Vector3(.24,.16,.086))
				elif oxide:
					ocular.set_shader_parameter("pigment",Vector3(.28,.225,.093))
				elif ash:
					ocular.set_shader_parameter("pigment",Vector3(.19,.23,.27))
				elif silver_headset:
					ocular.set_shader_parameter("pigment",Vector3(.17,.22,.28))
				elif receiver and not fuchsia:
					ocular.set_shader_parameter("pigment",Vector3(.09,.33,.31))
				elif blue_radio:
					ocular.set_shader_parameter("pigment",Vector3(.09,.23,.36))
				elif violet_comms:
					ocular.set_shader_parameter("pigment",Vector3(.29,.156,.103))
				elif lime_circuit:
					ocular.set_shader_parameter("pigment",Vector3(.11,.31,.095))
				elif rain_ponytail:
					ocular.set_shader_parameter("pigment",Vector3(.11,.22,.35))
				elif rose_platinum:
					ocular.set_shader_parameter("pigment",Vector3(.25,.275,.104))
				elif scarlet_crop:
					ocular.set_shader_parameter("pigment",Vector3(.29,.158,.073))
				elif pink_comms:
					ocular.set_shader_parameter("pigment",Vector3(.31,.185,.092))
				elif teal_scarf:
					ocular.set_shader_parameter("pigment",Vector3(.11,.33,.32))
				elif gold_headset:
					ocular.set_shader_parameter("pigment",Vector3(.41,.21,.062))
				elif blue_crop:
					ocular.set_shader_parameter("pigment",Vector3(.11,.25,.38))
				elif rose_tie:
					ocular.set_shader_parameter("pigment",Vector3(.11,.31,.11))
				elif cyan_comms:
					ocular.set_shader_parameter("pigment",Vector3(.25,.217,.097))
				elif platinum_sweep:
					ocular.set_shader_parameter("pigment",Vector3(.29,.194,.095))
				elif dark_bob:
					ocular.set_shader_parameter("pigment",Vector3(.25,.112,.062))
				elif jade_braid:
					ocular.set_shader_parameter("pigment",Vector3(.32,.159,.079))
				elif magenta_sweep:
					ocular.set_shader_parameter("pigment",Vector3(.365,.168,.072))
				elif cyan_sweep:
					ocular.set_shader_parameter("pigment",Vector3(.117,.29,.098))
				elif cool_iris or petrol or amber_headset:
					ocular.set_shader_parameter("pigment",Vector3(.12,.25,.35))
				elif lime:
					ocular.set_shader_parameter("pigment",Vector3(.14,.28,.049))
				elif fuchsia:
					ocular.set_shader_parameter("pigment",Vector3(.32,.23,.062))
				elif brushed_audio:
					ocular.set_shader_parameter("pigment",Vector3(.22,.26,.12))
				elif magenta:
					ocular.set_shader_parameter("pigment",Vector3(.24,.23,.073))
				elif amber_armor:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif teal_oilskin:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif rose_glasses:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif copper_green:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif scarlet_collar:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif ochre_pockets:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif lime_regulator:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif violet_circuit:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif wet_curls:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif ochre_curls:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif teal_storm:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif magenta_crest:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif lime_warnings:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif wired_comms:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif amber_coil:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif violet_markers:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif bronze_latches:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif petrol_glasses:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif neon_lapel:
					ocular.set_shader_parameter("pigment",Vector3(.34,.182,.080))
				elif green_optics:
					ocular.set_shader_parameter("pigment",Vector3(.09,.265,.223))
				elif olive_radio:
					ocular.set_shader_parameter("pigment",Vector3(.24,.118,.053))
				elif cyan_buckles:
					ocular.set_shader_parameter("pigment",Vector3(.124,.229,.260))
				elif acid_facing:
					ocular.set_shader_parameter("pigment",Vector3(.30,.149,.063))
				elif copper_scars:
					ocular.set_shader_parameter("pigment",Vector3(.13,.239,.278))
				elif black_oilskin:
					ocular.set_shader_parameter("pigment",Vector3(.26,.13,.057))
				elif amber_shells:
					ocular.set_shader_parameter("pigment",Vector3(.26,.13,.057))
				elif teal_earring:
					ocular.set_shader_parameter("pigment",Vector3(.126,.265,.279))
				elif pink_seams:
					ocular.set_shader_parameter("pigment",Vector3(.28,.136,.059))
				elif copper_optics:
					ocular.set_shader_parameter("pigment",Vector3(.18,.24,.18))
				elif lime_shoulders:
					ocular.set_shader_parameter("pigment",Vector3(.12,.225,.264))
				elif ochre_harness:
					ocular.set_shader_parameter("pigment",Vector3(.274,.138,.059))
				elif ash_sidecut:
					ocular.set_shader_parameter("pigment",Vector3(.124,.221,.260))
				elif gold_buckles:
					ocular.set_shader_parameter("pigment",Vector3(.18,.20,.27))
				elif violet_visor:
					ocular.set_shader_parameter("pigment",Vector3(.19,.16,.28))
				elif teal_hardware:
					ocular.set_shader_parameter("pigment",Vector3(.20,.117,.052))
				elif bronze_guard:
					ocular.set_shader_parameter("pigment",Vector3(.24,.114,.044))
				elif identity == "male48":
					ocular.set_shader_parameter("pigment",Vector3(.228,.143,.044))
				elif identity == "male50":
					ocular.set_shader_parameter("pigment",Vector3(.19,.328,.405))
				elif identity == "male46":
					ocular.set_shader_parameter("pigment",Vector3(.158,.175,.109))
				elif identity == "male45":
					ocular.set_shader_parameter("pigment",Vector3(.113,.046,.017))
				elif identity == "male44":
					ocular.set_shader_parameter("pigment",Vector3(.16,.33,.41))
				elif plum_or_teal_coat:
					ocular.set_shader_parameter("pigment",Vector3(.24,.114,.044))
				elif steel_blue:
					ocular.set_shader_parameter("pigment",Vector3(.19,.28,.36))
				elif filename in ["oracle_studio.glb","null_studio.glb"]:
					ocular.set_shader_parameter("pigment",Vector3(.21,.125,.061))
				ocular.set_shader_parameter("iris", model.name.begins_with("Iris"))
				ocular.set_shader_parameter("pupil", model.name.begins_with("Pupil"))
				model.material_override = ocular
			elif model.name.begins_with("Mouth") or model.name.begins_with("Incisors"):
				# Keep oral surfaces free of garment weave and textile rim light.
				source.cull_mode = BaseMaterial3D.CULL_DISABLED
				source.roughness = .68
				source.metallic_specular = .035
				if model.mesh.surface_get_format(0) & Mesh.ARRAY_FORMAT_COLOR:
					source.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
					source.vertex_color_use_as_albedo = true
					source.vertex_color_is_srgb = false
					source.albedo_color = Color.WHITE if model.name.begins_with("Mouth") else Color(.23,.18,.17)
			elif model.name == "Base layer":
				var knit := ShaderMaterial.new()
				knit.shader = preload("res://shaders/studio_base_layer.gdshader")
				knit.set_shader_parameter("surface_data",Surfaces.texture_for("knit"))
				knit.set_shader_parameter("long_sleeves",filename == "longshot_studio.glb")
				if insignia:
					knit.set_shader_parameter("insignia",insignia)
				var trim := {"longshot_studio.glb":Color("#a36692"),"rook_studio.glb":Color("#598577"),
						"oracle_studio.glb":Color("#bb9254"),"null_studio.glb":Color("#548498")}
				knit.set_shader_parameter("trim",Color("#40879a") if slate else trim[filename])
				model.material_override = knit
			elif model.name.begins_with("Stud lime"):
				var lime_led := StandardMaterial3D.new()
				lime_led.albedo_color = Color("#84e927")
				lime_led.emission_enabled = true
				lime_led.emission = Color("#75ff12")
				lime_led.emission_energy_multiplier = .8
				model.material_override = lime_led
			elif tag and model.name == "Stud tag lens":
				var lens := StandardMaterial3D.new()
				lens.albedo_color = Color("#99f01e")
				lens.emission_enabled = true
				lens.emission = Color("#8dff11")
				lens.emission_energy_multiplier = .8
				model.material_override = lens
			elif model.name.begins_with("Stud braid collar beacon"):
				var beacon := StandardMaterial3D.new()
				beacon.albedo_color = Color("#20cfff")
				beacon.emission_enabled = true
				beacon.emission = Color("#189fff")
				beacon.emission_energy_multiplier = .7
				model.material_override = beacon
			elif receiver and (model.name == "Stud receiver inset" or model.name.begins_with("Stud headphone trim") or model.name.begins_with("Stud collar beacon")):
				var led := StandardMaterial3D.new()
				led.albedo_color = Color("#20ddc6")
				led.emission_enabled = true
				led.emission = Color("#17ffe8")
				led.emission_energy_multiplier = .7
				model.material_override = led
			elif signal_jacket and model.name.begins_with("Signal stripe"):
				var strip := StandardMaterial3D.new()
				strip.albedo_color = Color("#d83829")
				strip.emission_enabled = true
				strip.emission = Color("#ff2211")
				strip.emission_energy_multiplier = .9
				model.material_override = strip
			elif not (model.name.begins_with("Stud") or model.name.begins_with("Buckle")):
				var fabric := ShaderMaterial.new()
				fabric.shader = preload("res://shaders/studio_fabric.gdshader")
				fabric.set_shader_parameter("dye", source.albedo_color)
				var hair := model.name.begins_with("Lock") or model.name.begins_with("Undercut")
				fabric.set_shader_parameter("hair", hair)
				if hair and identity == "female29" and model.name.begins_with("Lock Veil"):
					fabric.set_shader_parameter("dye", Color("#26143a"))
				if hair and identity == "male44":
					fabric.set_shader_parameter("copper",true)
				if hair and filename == "oracle_studio.glb" and identity not in ["male43","male44"]:
					fabric.set_shader_parameter("charcoal",true)
				if hair and filename == "longshot_studio.glb":
					fabric.set_shader_parameter("auburn",true)
				if hair and filename == "rook_studio.glb":
					fabric.set_shader_parameter("copper",true)
				if hair and ((platinum and (not silver_headset or source.albedo_color.r < 1.65*source.albedo_color.g)) or (not (magenta or violet or lime or receiver or burgundy or oxide) and filename == "null_studio.glb")):
					fabric.set_shader_parameter("platinum",true)
				if model.name.begins_with("Undercut fade"):
					fabric.set_shader_parameter("cropped",true)
					fabric.set_shader_parameter("feathered",filename in ["null_studio.glb","oracle_studio.glb","rook_studio.glb"])
					var short_cut := filename in ["longshot_studio.glb","rook_studio.glb","oracle_studio.glb","null_studio.glb"]
					fabric.set_shader_parameter("temple_fade",short_cut)
					if filename == "longshot_studio.glb":
						var tone := Vector3(.51,.305,.212)*Vector3(.905,1.015,1.08)
						fabric.set_shader_parameter("scalp_albedo",tone*.72)
						fabric.set_shader_parameter("scalp_bounce",tone*.18)
					if filename == "null_studio.glb":
						var tone := Vector3(.65,.402,.262)
						fabric.set_shader_parameter("scalp_albedo",tone*.72)
						fabric.set_shader_parameter("scalp_bounce",tone*.205)
					if filename in ["rook_studio.glb","oracle_studio.glb"]:
						var oracle := filename == "oracle_studio.glb"
						var tone := Vector3(.565,.345,.216) if oracle else Vector3(.51,.305,.212)
						fabric.set_shader_parameter("scalp_albedo",tone*.72)
						fabric.set_shader_parameter("scalp_bounce",tone*(.153 if oracle else .11))
					fabric.set_shader_parameter("surface_data",Surfaces.texture_for("hide" if short_cut else "twill"))
				elif not hair:
					var kind := Surfaces.garment(model.name, filename)
					if identity == "male44" and model.name.begins_with("Neck knit"):
						fabric.set_shader_parameter("dye",Color("#087435"))
					if identity in ["male43","male44","male50"] and str(model.name).rstrip("0123456789._") in [
							"Jacket", "Jacket wrap", "Jacket saddle", "Jacket epaulette",
							"Lapel blade", "Lapel", "Collar facing", "Sleeve reinforcement"]:
						kind = "hide"
						fabric.set_shader_parameter("bottle_hide",true)
					if filename == "oracle_studio.glb":
						var cut := str(model.name).rstrip("0123456789._")
						if identity == "male46" and cut in ["Collar facing","Raised collar","Rain liner","Lapel blade"]:
							fabric.set_shader_parameter("dye",Color("#414027"))
						if (steel_blue or rain or signal_jacket) and cut == "Patch":
							fabric.set_shader_parameter("dye",Color("#a63b34") if signal_jacket else (Color("#34776e") if rain else Color("#327083")))
						fabric.set_shader_parameter("rank_patch",cut == "Patch" and not (slate or steel_blue or rain or signal_jacket))
						fabric.set_shader_parameter("storm_facing",cut == "Collar facing")
						fabric.set_shader_parameter("quilt_lining",cut in ["Raised collar","Rain liner"])
						fabric.set_shader_parameter("webbing",cut in ["Webbing","Harness tab","Harness sleeve"])
						fabric.set_shader_parameter("oilskin",kind == "canvas" and cut in [
							"Jacket","Jacket wrap","Jacket saddle","Rain flap","Rain roll","Rain pocket",
							"Rain flap back","Lapel","Collar facing","Sleeve reinforcement"])
					if filename == "null_studio.glb":
						fabric.set_shader_parameter("quilt_lining", model.name.begins_with("Raised collar"))
						if magenta and not brushed_audio and model.name.begins_with("Webbing"):
							fabric.set_shader_parameter("dye",Color("#a3265b") if fuchsia else Color("#854c2e"))
						fabric.set_shader_parameter("ochre_tape",not (magenta or violet or lime or receiver or ash) and model.name.begins_with("Safety stripe"))
						fabric.set_shader_parameter("webbing",model.name.begins_with("Webbing"))
						fabric.set_shader_parameter("graphite_hide",not (magenta or violet or lime or receiver) and kind == "hide" and
								str(model.name).rstrip("0123456789._") in ["Jacket","Jacket wrap",
								"Jacket saddle","Collar facing","Collar lip","Collar roll"])
					if filename == "rook_studio.glb":
						var cut := str(model.name).rstrip("0123456789._")
						fabric.set_shader_parameter("quilt_lining",cut in ["Storm padding","Storm collar","Jacket lining"])
						fabric.set_shader_parameter("bottle_hide",cut in ["Jacket","Jacket wrap","Jacket saddle",
								"Jacket bracer","Jacket epaulette","Storm collar binding","Storm back","Jacket sleeve cap"])
						fabric.set_shader_parameter("bracer",cut == "Jacket bracer")
						fabric.set_shader_parameter("sleeve_hide",cut == "Jacket")
					if filename == "longshot_studio.glb":
						# Imported Blender duplicates may end in .001 or _001.
						var panel := str(model.name).rstrip("0123456789._")
						fabric.set_shader_parameter("jersey",panel in ["Neck knit","Undersuit"])
						fabric.set_shader_parameter("vest_hide",panel in ["Jacket","Yoke","Raised lapel"])
						fabric.set_shader_parameter("lapel",panel == "Raised lapel")
						fabric.set_shader_parameter("yoke",panel == "Yoke")
						fabric.set_shader_parameter("webbing",panel in ["Harness","Harness band","Harness fold"])
					fabric.set_shader_parameter("surface_data", Surfaces.texture_for(kind))
					fabric.set_shader_parameter("plate", kind == "alloy")
					fabric.set_shader_parameter("leather", kind == "hide")
					fabric.set_shader_parameter("glove",model.name == "Gloves")
					if model.name == "Gloves":
						var trims := {
							"longshot_studio.glb": Color("#a26795"),
							"rook_studio.glb": Color("#498774"),
							"oracle_studio.glb": Color("#a59a63"),
							"null_studio.glb": Color("#c69246"),
						}
						fabric.set_shader_parameter("glove_trim",Color("#40879a") if slate else trims[filename])
					fabric.set_shader_parameter("waxed", kind == "canvas")
					fabric.set_shader_parameter("rubber", kind == "rubber")
					fabric.set_shader_parameter("trousers", model.name in ["Trousers","Field pocket","Pocket flap"])
					fabric.set_shader_parameter("density", 3.7 if kind == "knit" else (5.6 if kind == "twill" else 3.5))
				model.material_override = fabric
		if model.get_blend_shape_count() > 0 and model.find_blend_shape_by_name("PortraitSculpt") >= 0:
			model.set_blend_shape_value(model.find_blend_shape_by_name("PortraitSculpt"),1.)
		if "--clay" in OS.get_cmdline_user_args():
			var clay := StandardMaterial3D.new()
			clay.albedo_color = Color("#898989")
			clay.roughness = 0.96
			model.material_override = clay
	return portrait_mesh

func turn(label: String, angles: Vector3) -> void:
	var index := skeleton.find_bone(label)
	var rest := skeleton.get_bone_rest(index).basis
	var axis := skeleton.get_bone_global_rest(index).basis
	var rotation := axis.inverse() * Basis.from_euler(angles) * axis
	skeleton.set_bone_pose_rotation(index, (rest * rotation).get_rotation_quaternion())

func accent(t: float, start: float, peak: float, end: float) -> float:
	return smoothstep(start,peak,t)*(1.-smoothstep(peak,end,t))

func articulate(t: float, beats: Array[Vector3], release := 0.) -> void:
	# Blend through the crossing of adjacent vowels. The lips change
	# shape faster than the jaw. Sampling in seconds also supports seeks.
	var centre := articulation_at(t, beats)
	var sides := articulation_at(t-.05, beats) + articulation_at(t+.05, beats)
	apply_speech(.40*centre.x+.30*sides.x+release, .64*centre.y+.18*sides.y)

static func articulation_at(t: float, beats: Array[Vector3]) -> Vector2:
	var speech := 0.0
	var rounded := 0.0
	for beat in beats:
		var strength := 1.0 - smoothstep(.025, .21, absf(t-beat.x))
		speech = maxf(speech, beat.y * strength)
		rounded = maxf(rounded, beat.z * strength)
	return Vector2(speech,rounded)

func apply_speech(speech: float, rounded: float) -> void:
	face.set_blend_shape_value(face.find_blend_shape_by_name("Round"), rounded)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Speak"), speech)
	skin.set_shader_parameter("opening", speech)
	# The lips screen the indirect light during rounded vowels.
	var exposure := smoothstep(.02,.62,speech)*(1.-.52*rounded)
	for finish in enamel:
		finish.albedo_color = Color(.23,.18,.17).lerp(Color.WHITE,exposure)

func expression(t: float, beats: Array[float], squint: float, concern: float) -> void:
	var blink := squint * float(face.get_meta("rest_squint_gain",1.0))
	for beat in beats:
		blink = maxf(blink,1.0-smoothstep(.016,.095 if t < beat else .151,absf(t-beat)))
	set_blink(blink)
	face.set_blend_shape_value(face.find_blend_shape_by_name("Concern"),concern)

func set_blink(amount: float) -> void:
	face.set_blend_shape_value(face.find_blend_shape_by_name("Blink"),amount)
	skin.set_shader_parameter("lid_closure",smoothstep(.17,.96,amount))
