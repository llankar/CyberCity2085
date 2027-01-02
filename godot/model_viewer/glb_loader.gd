extends RefCounted

class TangentRepair extends GLTFDocumentExtension:
	func _import_preflight(state: GLTFState, _extensions: PackedStringArray) -> Error:
		for mesh in state.json.get("meshes", []):
			for primitive in mesh.get("primitives", []):
				var attributes: Dictionary = primitive.get("attributes", {})
				# Godot can rebuild tangents from the imported normals and UVs.
				if attributes.has("NORMAL") and attributes.has("TEXCOORD_0"):
					attributes.erase("TANGENT")
		return OK

static func load_model(path: String) -> Node3D:
	if not FileAccess.file_exists(path):
		return null
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	# This Tripo export triggers an indexed tangent decode error in Godot.
	var repair: GLTFDocumentExtension
	if path.get_file().to_lower() == "cyberpunk soldier 3d model.glb":
		repair = TangentRepair.new()
		GLTFDocument.register_gltf_document_extension(repair, true)
	var result := document.append_from_file(path, state)
	if repair != null:
		GLTFDocument.unregister_gltf_document_extension(repair)
	if result != OK:
		return null
	for node: Dictionary in state.json.get("nodes", []):
		if node.get("name", "") == "PreserveRestAnimationTracks":
			return document.generate_scene(state, 30.0, false, false) as Node3D
	return document.generate_scene(state) as Node3D

