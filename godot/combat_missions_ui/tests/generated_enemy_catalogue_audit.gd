extends SceneTree
## Compare sampled production encounter identities with the packaged individual GLBs.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 3, "Expected package directory, theme JSON and report path")
	var themes: Array = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	var generator = preload("res://scripts/encounter_generator.gd").new()
	var identities := {}
	var encounters := 0
	for theme: String in themes:
		for location in ["city", "industrial", "lab", "bunker", "ruins", "wasteland", "sewer", "facility"]:
			for risk: int in [2, 5, 8, 11]:
				for sample in 16:
					seed(sample)
					var result: Dictionary = generator.generate({
						"mission": {"id": "coverage_%d" % sample, "enemy_theme": theme, "risk_level": risk},
						"map": {"key": location, "environment": location},
					}, 40, 28)
					encounters += 1
					for unit: Dictionary in result.enemy_units:
						_record(unit, identities)
					for vehicle: Dictionary in result.vehicles.values():
						if not vehicle.is_empty():
							_record(vehicle, identities)
	for id in generator.STORY_HEAVY_ROBOT_ART:
		for theme in generator.STORY_HEAVY_ROBOT_ART[id]:
			for sample in 16:
				seed(sample)
				var encounter: Dictionary = generator.generate({
					"mission": {"id": id, "enemy_theme": theme, "risk_level": 11},
				}, 40, 28)
				encounters += 1
				for unit: Dictionary in encounter.enemy_units:
					_record(unit, identities)
	var missing_explicit: Array[String] = []
	var missing_derived: Array[String] = []
	var unresolved: Array[String] = []
	var aliases: Dictionary = load("res://scripts/visual_battlefield.gd").LEGACY_SPECIALIST_MODELS
	for key: String in identities:
		var row: Dictionary = identities[key]
		row["exact_file"] = FileAccess.file_exists(args[0].path_join("actors_3d/individual/%s.glb" % key))
		if not row.exact_file:
			if row.explicit > 0:
				missing_explicit.append(key)
			if row.derived > 0:
				missing_derived.append(key)
			var alias := str(aliases.get(key, ""))
			if not alias.is_empty() and FileAccess.file_exists(args[0].path_join("actors_3d/individual/%s.glb" % alias)):
				row["alias_file"] = alias
			else:
				unresolved.append(key)
	var file := FileAccess.open(args[2], FileAccess.WRITE)
	file.store_string(JSON.stringify({"encounters": encounters, "identities": identities,
		"missing_explicit": missing_explicit, "missing_derived": missing_derived, "unresolved": unresolved}, "  "))
	file.close()
	print("GENERATED_CATALOGUE ", encounters, " encounters, ", identities.size(),
		" identities, explicit missing: ", missing_explicit, ", derived missing: ", missing_derived,
		", unresolved: ", unresolved)
	quit(0 if missing_explicit.is_empty() and unresolved.is_empty() else 1)

func _record(unit: Dictionary, identities: Dictionary) -> void:
	var key := str(unit.get("visual_asset", ""))
	var kind := "explicit"
	if key.is_empty():
		kind = "derived"
		var theme := str(unit.get("enemy_theme", "generic"))
		var subtype := str(unit.get("enemy_subtype", "grunt"))
		key = "enemy_%s" % subtype if theme == "generic" else "enemy_%s_%s" % [theme, subtype]
	if not identities.has(key):
		identities[key] = {"explicit": 0, "derived": 0}
	identities[key][kind] += 1
