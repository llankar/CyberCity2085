extends SceneTree

const VIEWER = preload("res://viewer.tscn")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or args.size() > 2:
		push_error("Pass a GLB path and, optionally, a PNG path for the native capture.")
		quit(2)
		return
	var viewer := VIEWER.instantiate()
	root.add_child(viewer)
	if not viewer.load_model(args[0]):
		quit(1)
		return
	var mesh_count := 0
	var skinned_count := 0
	var triangle_count := 0
	for node in viewer.model.find_children("*", "MeshInstance3D", true, false):
		var instance := node as MeshInstance3D
		if instance.mesh == null:
			continue
		mesh_count += 1
		var skeleton := instance.get_node_or_null(instance.skeleton) as Skeleton3D
		if instance.skin != null and skeleton != null and skeleton.get_bone_count() > 0:
			skinned_count += 1
		var array_mesh := instance.mesh as ArrayMesh
		if array_mesh == null:
			continue
		for surface in array_mesh.get_surface_count():
			if array_mesh.surface_get_primitive_type(surface) != Mesh.PRIMITIVE_TRIANGLES:
				continue
			var indices := array_mesh.surface_get_array_index_len(surface)
			var vertices := array_mesh.surface_get_array_len(surface)
			triangle_count += floori((vertices if indices <= 0 else indices) / 3.0)
	if skinned_count == 0 or triangle_count == 0:
		push_error("Expected a visible skinned triangle mesh")
		quit(1)
		return
	if args.size() == 2:
		await process_frame
		await RenderingServer.frame_post_draw
		var error := root.get_texture().get_image().save_png(args[1])
		if error != OK:
			push_error("Capture failed: " + error_string(error))
			quit(1)
			return
	print("TRIPO_AGENT_NATIVE_OK meshes=%d skinned=%d triangles=%d clips=%d"
		% [mesh_count, skinned_count, triangle_count, viewer.tracks.size()])
	quit()
