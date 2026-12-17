extends SceneTree
## Verify the baked geometry and the original shader inputs for every rigid pivot.
const Robot = preload("res://scripts/studio_tactical_robot.gd")
const Panels = preload("res://scripts/studio_robot_panels.gd")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	for profile: String in Robot.MODELS.values():
		var state := GLTFState.new()
		var doc := GLTFDocument.new()
		if doc.append_from_file(ProjectSettings.globalize_path("res://cinematics/%s_studio.glb"%profile),state) != OK:
			quit(1)
			return
		var model := doc.generate_scene(state) as Node3D
		var optics: Array[StandardMaterial3D] = []
		Robot.Studio.coat(model,optics,true,profile)
		var before := model.find_children("*","MeshInstance3D",true,false)
		var sources := {}
		for mesh: MeshInstance3D in before:
			var key := [mesh.get_parent(),mesh.material_override]
			if not sources.has(key):
				sources[key] = []
			sources[key].append([mesh.transform,mesh.mesh])
		Panels.combine(model)
		var after := model.find_children("*","MeshInstance3D",true,false)
		if after.size()*2 >= before.size():
			quit(1)
			return
		for mesh: MeshInstance3D in after:
			var key := [mesh.get_parent(),mesh.material_override]
			var arrays := mesh.mesh.surface_get_arrays(0)
			if arrays[Mesh.ARRAY_CUSTOM0] == null:
				sources[key].erase([mesh.transform,mesh.mesh])
			elif not verify(arrays,sources[key]):
				push_error("Panel mismatch "+profile+" "+mesh.name)
				quit(1)
				return
		for remaining in sources.values():
			if not remaining.is_empty():
				push_error("Lost geometry "+profile)
				quit(1)
				return
		print("PLATES ",profile," ",before.size()," -> ",after.size())
		model.free()
	quit()

func verify(data: Array, sources: Array) -> bool:
	var original: PackedVector3Array = data[Mesh.ARRAY_CUSTOM0].to_byte_array().to_vector3_array()
	var normals: PackedVector3Array = data[Mesh.ARRAY_CUSTOM1].to_byte_array().to_vector3_array()
	var offset := 0
	var indices := 0
	for source in sources.duplicate():
		var mesh: Mesh = source[1]
		var arrays := mesh.surface_get_arrays(0)
		if arrays[Mesh.ARRAY_VERTEX] != original.slice(offset,offset+arrays[Mesh.ARRAY_VERTEX].size()):
			continue
		var xform: Transform3D = source[0]
		for i in arrays[Mesh.ARRAY_VERTEX].size():
			if not (xform * original[offset+i]).is_equal_approx(data[Mesh.ARRAY_VERTEX][offset+i]):
				return false
			if normals[offset+i] != arrays[Mesh.ARRAY_NORMAL][i] or arrays[Mesh.ARRAY_COLOR][i] != data[Mesh.ARRAY_COLOR][offset+i]:
				return false
		for index in arrays[Mesh.ARRAY_INDEX]:
			if data[Mesh.ARRAY_INDEX][indices] != index+offset:
				return false
			indices += 1
		offset += arrays[Mesh.ARRAY_VERTEX].size()
		sources.erase(source)
	return offset == original.size() and indices == data[Mesh.ARRAY_INDEX].size()
