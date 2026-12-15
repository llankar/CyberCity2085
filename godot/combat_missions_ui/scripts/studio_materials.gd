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
	for prefix in ["Neck", "Crew", "Undersuit", "Ribbing", "Roll"]:
		if part.begins_with(prefix):
			return "knit"
	for prefix in ["Breastplate", "Panel edge", "Chevron", "Shoulder panels"]:
		if part.begins_with(prefix):
			return "alloy"
	if part.begins_with("Shoulder") and actor == "null_studio.glb":
		return "alloy"
	if part.begins_with("Boot") or part.begins_with("Gloves"):
		return "hide"
	for prefix in ["Jacket", "Collar", "Raised", "Storm", "Lapel", "Wind flap", "Yoke"]:
		if part.begins_with(prefix) and actor != "oracle_studio.glb":
			return "hide"
	return "twill"
