@warning_ignore("unused_private_class_variable")
extends RefCounted

const PREVIEWS := [
	["Gros plan", "", Vector3.ZERO],
	["Carrefour du centre-ville", "cybercity_street_01_downtown_intersection", Vector3.ZERO],
	["Marché néon", "cybercity_street_02_neon_market_alley", Vector3.ZERO],
	["Tunnel de maintenance", "cybercity_inner_12_maintenance_tunnel", Vector3.ZERO],
]

static func catalogue_root() -> String:
	var catalogue := OS.get_environment("CYBERCITY_DEV_3D_CATALOGUE")
	if catalogue.is_empty():
		catalogue = "E:/CyberCity2085-3d-runtime/current-catalogue"
	elif catalogue.get_extension() == "json":
		catalogue = catalogue.get_base_dir()
	return catalogue

static func map_path(index: int) -> String:
	var catalogue := catalogue_root()
	var index_file := FileAccess.open(catalogue.path_join("maps_3d.json"), FileAccess.READ)
	if index_file == null:
		return ""
	var maps: Variant = JSON.parse_string(index_file.get_as_text())
	if maps is Dictionary:
		var relative := str(maps.get(PREVIEWS[index][1], ""))
		if not relative.is_empty():
			return catalogue.path_join(relative)
	return ""

