extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	check_environment("wasteland", {
		"heavy": "enemy_giant_robot_03_missile_artillery",
		"elite": "enemy_giant_robot_16_twin_cannon",
		"commander": "enemy_giant_robot_20_command_titan",
	})
	check_environment("city", {
		"heavy": "enemy_giant_robot_04_riot_walker",
		"elite": "enemy_giant_robot_12_corp_security",
		"commander": "enemy_giant_robot_10_pacification_titan",
	})
	check_environment("city", {
		"heavy": "enemy_giant_robot_06_flame_unit",
		"elite": "enemy_giant_robot_13_salvage_warbot",
		"commander": "enemy_giant_robot_20_command_titan",
	}, "city_industrial_factory_floor")
	check_environment("wasteland", {
		"heavy": "enemy_giant_robot_15_stealth_mech",
		"elite": "enemy_giant_robot_05_railgun_sniper",
		"commander": "enemy_giant_robot_20_command_titan",
	}, "wasteland_inner_09_bunker_command_post")
	check_environment("city", {
		"heavy": "enemy_giant_robot_11_samurai_warbot",
		"elite": "enemy_giant_robot_14_killer_medic",
		"commander": "enemy_giant_robot_20_command_titan",
	}, "city_interior_blacksite_lab")
	check_environment("wasteland", {
		"heavy": "enemy_giant_robot_03_missile_artillery",
		"elite": "enemy_giant_robot_17_blade_hunter",
		"commander": "enemy_giant_robot_20_command_titan",
	}, "wasteland_outdoor_07_ashfield_ruins")
	check_story_quadruped()
	print("GIANT_ROBOT_ENCOUNTER_PASS")
	quit()

func check_story_quadruped() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var mission := {
		"id": "sm_act4_archive", "enemy_theme": "corp_samurai_robot",
		"risk_level": 9, "objective_type": "sabotage",
	}
	var handoff := {"mission": mission, "map": {"key": "city_underground_ai_node"}}
	seed(42)
	var story: Dictionary = generator.generate(handoff, 40, 28)
	mission.erase("id")
	seed(42)
	var baseline: Dictionary = generator.generate(handoff, 40, 28)
	var seen := 0
	for unit: Dictionary in story.enemy_units:
		if unit.has("visual_asset"):
			assert(unit["visual_asset"] == "enemy_giant_robot_02_quadruped_siege")
			unit.erase("visual_asset")
			assert(unit.enemy_subtype == "heavy")
			seen += 1
	assert(seen == 1)
	assert(story == baseline)

func check_environment(environment: String, models: Dictionary, map_key := "") -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var map := {"environment": environment, "key": map_key}
	var seen := {}
	for index in range(128):
		seed(index)
		var encounter: Dictionary = generator.generate({
			"map": map, "mission": {"enemy_theme": "robot", "risk_level": 10}
		}, 40, 28)
		var giants := 0
		for unit: Dictionary in encounter.enemy_units:
			if not unit.is_giant:
				assert(not unit.has("visual_asset"))
				continue
			giants += 1
			var subtype: String = unit.enemy_subtype
			var expected: String = models.get(subtype, "enemy_giant_robot_01_assault_mech")
			assert(unit.visual_asset == expected)
			seen[expected] = true
		assert(giants <= 1)
	assert(seen.size() == 4, str(seen.keys()))
