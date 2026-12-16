extends RefCounted
## Packed linear texture channels: brightness, roughness, height, wear.
static var textures: Dictionary = {}

static func texture_for(kind: String) -> Texture2D:
	if not textures.has(kind):
		var path := "res://cinematics/materials/studio_%s.png" % kind
		var image := Image.new()
		if image.load_png_from_buffer(FileAccess.get_file_as_bytes(path)) != OK:
			push_error("Missing surface data " + path)
			return null
		image.generate_mipmaps()
		textures[kind] = ImageTexture.create_from_image(image)
	return textures[kind]

static func garment(part: String, actor: String) -> String:
	if actor == "rook_studio.glb" and part.rstrip("0123456789._") in ["Storm padding","Storm collar","Jacket lining"]:
		return "twill"
	if actor == "null_studio.glb":
		if part.begins_with("Raised collar"):
			return "twill"
		if part.begins_with("Pocket slider") or part.begins_with("Zip tooth"):
			return "alloy"
		if part.begins_with("Pocket welt") or part.begins_with("Pocket pull"):
			return "hide"
	if part.begins_with("Zip tooth") and actor in ["rook_studio.glb","oracle_studio.glb"]:
		return "alloy"
	if part.begins_with("Storm padding"):
		return "canvas"
	if part.begins_with("Storm zip tape"):
		return "twill"
	if part.begins_with("Shin plate") or (part.begins_with("Boot cap") and actor == "oracle_studio.glb"):
		return "alloy"
	if part.begins_with("Thigh inset"):
		return "canvas" if actor == "oracle_studio.glb" else "hide"
	if part.begins_with("Slant welt") or part.begins_with("Flex dart"):
		return "canvas"
	if part == "Pocket tab" or part.begins_with("Pocket binding"):
		return "hide"
	if part.begins_with("Sole") or part.begins_with("Boot rim"):
		return "rubber"
	if part.begins_with("Boot shaft") and actor in ["null_studio.glb","oracle_studio.glb"]:
		return "canvas"
	if part.begins_with("Knee reinforcement") or part.begins_with("Knee pleat"):
		return "canvas"
	if part.begins_with("Shoulder return"):
		return "hide"
	if actor == "oracle_studio.glb":
		if part == "Rain pocket" or part.begins_with("Rain pocket_") or part.begins_with("Rain pocket."):
			return "canvas"
		for prefix in ["Jacket", "Rain flap", "Rain roll", "Collar facing", "Lapel", "Sleeve reinforcement"]:
			if part.begins_with(prefix):
				return "canvas"
	for prefix in ["Neck", "Crew", "Undersuit", "Ribbing", "Roll"]:
		if part.begins_with(prefix):
			return "knit"
	for prefix in ["Breastplate", "Panel edge", "Chevron", "Shoulder panels"]:
		if part.begins_with(prefix):
			return "alloy"
	if (part.begins_with("Shoulder") or part.begins_with("Collar guard")) and actor == "null_studio.glb":
		return "alloy"
	if part.begins_with("Boot") or part.begins_with("Gloves"):
		return "hide"
	for prefix in ["Jacket", "Collar", "Raised", "Storm", "Lapel", "Wind flap", "Yoke"]:
		if part.begins_with(prefix) and actor != "oracle_studio.glb":
			return "hide"
	return "twill"

static func arrival_basis() -> Basis:
	return Basis(Vector3.RIGHT,.12)*Basis(Vector3(-.975,.217,.048),Vector3(.158,.523,.837),Vector3(.157,.824,-.544)).orthonormalized()

static func arrival_finish() -> ShaderMaterial:
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://shaders/studio_alloy.gdshader")
	finish.set_shader_parameter("paint",Color("#485165"))
	finish.set_shader_parameter("surface_data",texture_for("alloy"))
	return finish
