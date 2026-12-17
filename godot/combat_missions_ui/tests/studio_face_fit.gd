extends SceneTree
## Verify real imported morph targets, including the rest-shape correction.
const Fit = preload("res://scripts/studio_face_fit.gd")
const Marks = preload("res://scripts/studio_landmarks.gd")

func _initialize() -> void:
	var requested := OS.get_cmdline_user_args()
	if requested.is_empty():
		requested = PackedStringArray(Marks.DATA.keys())
	for key in requested:
		if not check_actor(key):
			push_error("Face fit failed: "+key)
			quit(1)
			return
		print("FACE_FIT ",key)
	quit()

func check_actor(key: String) -> bool:
	var loader := GLTFDocument.new()
	var state := GLTFState.new()
	var path := ProjectSettings.globalize_path("res://cinematics/"+key+"_studio.glb")
	if loader.append_from_file(path,state) != OK:
		return false
	var actor := loader.generate_scene(state)
	var passed := false
	for model: MeshInstance3D in actor.find_children("*","MeshInstance3D",true,false):
		if model.get_blend_shape_count() > 0 and model.find_blend_shape_by_name("Blink") >= 0:
			passed = check_mesh(model,key)
			break
	actor.free()
	return passed

func check_mesh(model: MeshInstance3D, key: String) -> bool:
	var original := model.mesh as ArrayMesh
	if original.get_surface_count() != 1 or original.blend_shape_mode != Mesh.BLEND_SHAPE_MODE_NORMALIZED:
		return false
	var skin := ShaderMaterial.new()
	skin.shader = preload("res://shaders/studio_skin.gdshader")
	Fit.fit(model,skin,key)
	var fitted := model.mesh as ArrayMesh
	var old := original.surface_get_arrays(0)
	var current := fitted.surface_get_arrays(0)
	var base: PackedVector3Array = old[Mesh.ARRAY_VERTEX]
	var rest: PackedVector3Array = current[Mesh.ARRAY_VERTEX]
	var before := original.surface_get_blend_shape_arrays(0)
	var after := fitted.surface_get_blend_shape_arrays(0)
	if before.size() != after.size() or before.is_empty() or rest.size() != base.size():
		return false
	var changed := 0
	var remapped := 0
	for i in base.size():
		var delta := rest[i]-base[i]
		if delta.length() > .00001:
			changed += 1
			if base[i].y < 1.38 or delta.length() > .0065:
				return false
		if old[Mesh.ARRAY_TEX_UV][i].distance_to(current[Mesh.ARRAY_TEX_UV][i]) > .001:
			remapped += 1
		for j in before.size():
			var offset: Vector3 = after[j][Mesh.ARRAY_VERTEX][i]-before[j][Mesh.ARRAY_VERTEX][i]
			if offset.distance_to(delta) > .000001:
				push_error("Expression drift: "+original.get_blend_shape_name(j))
				return false
	return changed > 100 and remapped > 1000
