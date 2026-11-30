extends SceneTree

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var generator = load("res://scripts/encounter_generator.gd").new()
	var map := {"environment": "wasteland"}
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
			var expected: String = {
				"heavy": "enemy_giant_robot_03_missile_artillery",
				"elite": "enemy_giant_robot_16_twin_cannon",
				"commander": "enemy_giant_robot_20_command_titan",
			}.get(subtype, "enemy_giant_robot_01_assault_mech")
			assert(unit.visual_asset == expected)
			seen[expected] = true
		assert(giants <= 1)
	assert(seen.size() == 4, str(seen.keys()))
	print("GIANT_ROBOT_ENCOUNTER_PASS")
	quit()
