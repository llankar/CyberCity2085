extends SceneTree
## Count visible oral surfaces through the lip seam in actual dialogue poses.
func _initialize() -> void:
	review.call_deferred()

func marker(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.albedo_color = color
	return material

func review() -> void:
	root.size = Vector2i(1920,1080)
	var teeth := marker(Color.RED)
	var mouth := marker(Color.GREEN)
	var skin := marker(Color.BLACK)
	# Check the open vowel as a positive control before testing every
	# resting pose, including the /b/ of Rook's final word.
	var vowels := {"longshot":90, "oracle":100, "null":52, "rook":101, "male47":104, "female08":104, "male07":104, "male20":104, "male25":104, "female29":104, "female44":104, "female39":104, "female02":104, "female04":104, "female07":104, "female10":104, "female01":104, "female03":104, "female05":104, "female09":104, "female11":104, "female12":104, "female13":104, "female14":104, "female15":104, "female16":104, "female17":104, "female18":104, "female19":104, "female20":104, "female21":104, "female22":104, "female23":104, "female24":104, "female25":104, "female26":104, "female27":104, "female28":104, "female30":104, "female31":104, "female32":104, "female33":104, "female34":104, "female35":104, "female36":104, "female37":104, "female38":104, "female40":104, "female41":104, "female42":104, "female43":104, "female45":104, "female46":104, "female47":104, "female48":104, "female49":104, "female50":104, "male01":104, "male02":104, "male03":104, "male04":104, "male05":104, "male06":104, "male08":104, "male09":104, "male10":104, "male11":104, "male12":104, "male13":104, "male15":104, "male17":104, "male18":104, "male19":104, "male21":104, "male22":104, "male23":104, "male24":104, "male26":104, "male27":104, "male28":104, "male29":104, "male30":104, "male31":104, "male32":104, "male33":104, "male34":104, "male35":104, "male36":104, "male37":104, "male38":104, "male39":104, "male40":104, "male41":104, "male42":104, "male43":104, "male44":104,"male45":104,"male46":104,"male48":104,"male50":104}
	var actors := vowels.keys()
	var requested := OS.get_cmdline_user_args()
	if not requested.is_empty():
		for actor in requested:
			if not actors.has(actor):
				push_error("Unknown studio actor: " + actor)
				quit(1)
				return
		actors.assign(Array(requested))
	for actor in actors:
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		shot.caption.hide()
		for part: MeshInstance3D in shot.find_children("*","MeshInstance3D",true,false):
			if part.name.begins_with("Incisors"):
				part.material_override = teeth
			elif part.name.begins_with("Mouth"):
				part.material_override = mouth
			else:
				part.material_override = skin
		var speak: int = shot.face.find_blend_shape_by_name("Speak")
		var pauses := 0
		var peak := 0
		for frame in range(1,169):
			shot.pose(frame/24.)
			if frame != vowels[actor] and shot.face.get_blend_shape_value(speak) > .005:
				continue
			await RenderingServer.frame_post_draw
			var image := root.get_texture().get_image().get_region(Rect2i(640,420,660,360))
			if frame != vowels[actor]:
				# Only the two oral materials have a saturated channel.
				# Removing alpha excludes the opaque background.
				image.convert(Image.FORMAT_RGB8)
				var visible := image.get_data().count(255)
				pauses += 1
				peak = maxi(peak,visible)
				if visible > 6:
					push_error("Exposed mouth on %s at frame %d: %d pixels" % [actor,frame,visible])
					quit(1)
					return
				continue
			var enamel := 0
			var inside := 0
			for i in image.get_width():
				for j in image.get_height():
					var c := image.get_pixel(i,j)
					if c.r > .8:
						enamel += 1
					if c.g > .8:
						inside += 1
			print("LIPS ",actor," ",frame," ",enamel," ",inside)
			if enamel < 200 or inside < 350:
				push_error("Missing open vowel on "+actor)
				quit(1)
				return
		print("PAUSES ",actor," ",pauses," max=",peak)
		shot.queue_free()
		await process_frame
	print("LIP_PAUSES_OK")
	quit()
