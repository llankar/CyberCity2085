extends SceneTree

func _initialize() -> void:
	var head := preload("res://scripts/longshot_head.gd").new()
	root.add_child(head)
	head.build(ImageTexture.create_from_image(Image.create(4, 4, false, Image.FORMAT_RGBA8)))
	var arrays := head.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var weights: PackedColorArray = arrays[Mesh.ARRAY_COLOR]
	assert(points.size() > 20000)
	assert(weights[0].b == 0.0)
	assert(weights[-1].b == 1.0)
	var shoulder := Vector3(0, 1.414, 0)
	for tilt in [-0.2, 0.0, 0.2]:
		head.position = Vector3(0.052, 1.631, 0.006)
		head.rotation.z = tilt
		head.anchor_neck(shoulder)
		var offset: Vector3 = head.material_override.get_shader_parameter("neck_offset")
		var base := Vector3(0, (214.0 - 610.0) * head.SCALE, 0)
		assert(head.to_global(base + offset).is_equal_approx(shoulder))
	print("LONGSHOT_NECK_ANCHORED")
	quit()
