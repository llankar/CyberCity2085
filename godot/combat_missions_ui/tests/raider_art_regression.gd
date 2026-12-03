extends SceneTree

func _initialize() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {"enemy_theme": "raider", "risk_level": 7, "starting_enemy_count": 8}
	var handoff := {"mission": mission, "map": {"environment": "wasteland"}}
	seed(42)
	var baseline: Dictionary = generator.generate(handoff, 40, 28)
	var grunt_art := {}
	var heavy_art := {}
	var sniper_art := {}
	var psi_art := {}
	var elite_art := {}
	var commander_art := {}
	var passed := true
	for day in range(1, 13):
		mission["id"] = "road_relay_d%d_s1" % day
		seed(42)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in encounter.enemy_units:
			if unit.has("visual_asset"):
				match unit.enemy_subtype:
					"grunt": grunt_art[unit["visual_asset"]] = true
					"heavy": heavy_art[unit["visual_asset"]] = true
					"sniper": sniper_art[unit["visual_asset"]] = true
					"psi": psi_art[unit["visual_asset"]] = true
					"elite": elite_art[unit["visual_asset"]] = true
					"commander": commander_art[unit["visual_asset"]] = true
					_: passed = false
				unit.erase("visual_asset")
		passed = passed and encounter == baseline
	passed = passed and grunt_art.size() == 6 and grunt_art.has_all([
		"enemy_raider_07_wasteland_medic",
		"enemy_raider_14_armored_queen",
		"enemy_raider_19_oil_mechanic",
		"enemy_raider_11_drone_scavenger",
		"enemy_raider_12_explosive_thrower",
		"enemy_raider_05_bike_scout",
	])
	passed = passed and heavy_art.size() == 3 and heavy_art.has_all([
		"enemy_raider_02_tire_armor_brute",
		"enemy_raider_15_skull_helm_heavy",
		"enemy_raider_03_flame_lancer",
	])
	passed = passed and sniper_art.size() == 1 and sniper_art.has("enemy_raider_04_scrap_sniper")
	passed = passed and psi_art.size() == 1 and psi_art.has("enemy_raider_10_dust_preacher")
	passed = passed and elite_art.size() == 1 and elite_art.has("enemy_raider_13_nailgunner")
	passed = passed and commander_art.size() == 1 and commander_art.has("enemy_raider_16_harpoon_gunner")
	handoff["map"]["path"] = "wasteland_interior_tunnel.png"
	for day in range(1, 13):
		mission["id"] = "road_relay_d%d_s1" % day
		seed(42)
		var encounter: Dictionary = generator.generate(handoff, 40, 28)
		for unit: Dictionary in encounter.enemy_units:
			passed = passed and unit.get("visual_asset", "") != "enemy_raider_05_bike_scout"
	if not passed:
		push_error("Raider appearances must match their roles without changing the encounter")
	quit(0 if passed else 1)
