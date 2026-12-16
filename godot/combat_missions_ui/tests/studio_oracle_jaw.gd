extends SceneTree
## Compare the visible lower face with and without the storm collar.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	root.size = Vector2i(960,540)
	var actor = load("res://scenes/oracle_studio.tscn").instantiate()
	root.add_child(actor)
	actor.set_process(false)
	actor.caption.hide()
	var trim: Array[MeshInstance3D] = []
	var black := StandardMaterial3D.new()
	black.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	black.albedo_color = Color.BLACK
	black.cull_mode = BaseMaterial3D.CULL_DISABLED
	var jaw := ShaderMaterial.new()
	jaw.shader = Shader.new()
	jaw.shader.code = """
shader_type spatial;
render_mode unshaded;
varying float height;
void vertex() { height = (MODEL_MATRIX * vec4(VERTEX,1.)).y; }
// The same height band also includes the neck behind the jaw.
// Restrict the mask to the forward surface using its rest depth.
void fragment() { ALBEDO = vec3(step(1.403,height) * step(height,1.485) * step(.1,UV2.x)); }
"""
	for part: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		part.material_override = jaw if part == actor.face else black
		var cut := str(part.name).rstrip("0123456789._")
		if cut.begins_with("Rain ") or cut in ["Raised collar","Collar facing","Closure","Binding","Seam","Stud"]:
			trim.append(part)
	if trim.size() < 12:
		quit(1)
		return
	var worst := 0
	for frame in 168:
		actor.pose(frame/24.)
		var counts := []
		for show_trim in [true,false]:
			for part in trim:
				part.visible = show_trim
			await RenderingServer.frame_post_draw
			var shot := root.get_texture().get_image().get_region(Rect2i(300,180,360,290))
			shot.convert(Image.FORMAT_L8)
			counts.append(shot.get_data().count(255))
		if counts[1] < 1000:
			push_error("Missing jaw mask at frame %s" % frame)
			quit(1)
			return
		worst = maxi(worst,counts[1]-counts[0])
	print("ORACLE_JAW 168 lost=",worst)
	quit(1 if worst > 0 else 0)
