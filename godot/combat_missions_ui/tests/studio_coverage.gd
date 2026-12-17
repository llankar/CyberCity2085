extends SceneTree
## Highlight visible body below the collar using the rest height in SkinDetail.

func _initialize() -> void:
	review.call_deferred()

func visible_pixels() -> int:
	await RenderingServer.frame_post_draw
	var frame := root.get_texture().get_image()
	frame.convert(Image.FORMAT_L8)
	return frame.get_data().count(255)

func review() -> void:
	root.size = Vector2i(960,540)
	var mask := ShaderMaterial.new()
	mask.shader = Shader.new()
	mask.shader.code = """shader_type spatial;
	render_mode unshaded;
	void fragment() {
		float shoulder = step(.26,abs(COLOR.r-.5));
		ALBEDO = vec3(1.-step(.378+.114*shoulder,COLOR.g));
	}"""
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.cull_mode = BaseMaterial3D.CULL_DISABLED
	black.albedo_color = Color.BLACK
	var failed := false
	var actors := ["longshot","rook","null","oracle","male47","female08","male07","male20","male25","female29","female44","female39","female02","female04","female07","female10","female01","female03","female05","female09","female11","female12","female13","female14","female15","female16","female17","female18","female19","female20","female21","female22","female23","female24","female25","female26","female27","female28","female30","female31","female32","female33","female34","female35","female36","female37","female38","female40","female41","female42","female43","female45","female46","female47","female48","female49","female50","male01","male02","male03","male04","male05","male06","male08","male09","male10","male11","male12","male13","male15","male17","male18","male19","male21","male22","male23","male24","male26","male27","male28","male29","male30","male31","male32","male33","male34","male35","male36","male37","male38","male39","male40","male41","male42","male43","male44","male45","male46","male48","male50"]
	var requested := OS.get_cmdline_user_args()
	if not requested.is_empty():
		for actor in requested:
			if not actors.has(actor):
				push_error("Unknown studio actor: " + actor)
				quit(1)
				return
		actors.assign(Array(requested))
	for name in actors:
		var shot = load("res://scenes/"+name+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		shot.caption.hide()
		shot.pose(1./24.)
		var layer: MeshInstance3D = shot.find_child("Base layer",true,false)
		if not layer or not layer.skin:
			push_error("Missing fitted layer for "+name)
			quit(1)
			return
		for part: MeshInstance3D in shot.find_children("*","MeshInstance3D",true,false):
			part.material_override = mask if part == shot.face else black
		layer.hide()
		var control := await visible_pixels()
		# High collars can obscure the scoop at the opening angle.
		# Find an exposed control in the actual take before restoring the knit.
		for sample in [48,84,120,168]:
			if control >= 100:
				break
			shot.pose(sample/24.)
			control = maxi(control,await visible_pixels())
		layer.show()
		var peak := 0
		for frame in 168:
			shot.pose((frame+1)/24.)
			peak = maxi(peak,await visible_pixels())
		print("COVERAGE ",name," control=",control," peak=",peak)
		failed = failed or control < 100 or peak > 0
		shot.free()
	quit(1 if failed else 0)
