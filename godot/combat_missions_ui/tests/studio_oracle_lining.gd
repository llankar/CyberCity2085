extends SceneTree
## An opaque silhouette pass isolates the back flap behind Oracle's collar.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	root.size = Vector2i(1920,1080)
	var actor = load("res://scenes/oracle_studio.tscn").instantiate()
	root.add_child(actor)
	actor.set_process(false)
	actor.caption.hide()
	var count := 0
	for part: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		var marker := part.name.begins_with("Rain flap back")
		var mat := StandardMaterial3D.new()
		mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mat.albedo_color = Color.WHITE if marker else Color.BLACK
		part.material_override = mat
		if marker:
			count += 1
	if count != 2:
		push_error("Missing halves of Oracle back flap")
		quit(1)
		return
	# Check the marker is detectable from the back before trusting a
	# completely dark result from the dialogue camera.
	actor.camera.position = Vector3(0,1.65,-1.2)
	actor.camera.look_at(Vector3(0,1.34,0))
	await RenderingServer.frame_post_draw
	var back := root.get_texture().get_image()
	back.convert(Image.FORMAT_L8)
	if back.get_data().count(255) < 1000:
		push_error("Back flap is missing or marker is not visible")
		quit(1)
		return
	var leaks := 0
	for frame in 168:
		actor.pose(frame/24.)
		await RenderingServer.frame_post_draw
		var shot := root.get_texture().get_image().get_region(Rect2i(480,360,960,590))
		shot.convert(Image.FORMAT_L8)
		if shot.get_data().has(255):
			leaks += 1
	print("ORACLE_COLLAR 168 leaks=",leaks)
	quit(1 if leaks else 0)
