extends SceneTree

const AGENT_ACTION_CLIPS := {
	"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "melee": ["Melee"],
	"psi": ["PsiCast"], "heal": ["MedicalAid", "MedicalAidPrototype"],
	"cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
}
const ARMOR_ACTION_CLIPS := {
	"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "servo_punch": ["Melee"],
	"cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
}
const ROBOT_RECRUIT_ACTION_CLIPS := {
	"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "melee": ["Melee"],
	"cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
}
const SUPPORT_ACTION_CLIPS := {
	"power_armor": ARMOR_ACTION_CLIPS,
	"arcade_tripo_power_armor": ARMOR_ACTION_CLIPS,
	"power_armor_heavy": ARMOR_ACTION_CLIPS,
	"power_armor_aegis": ARMOR_ACTION_CLIPS,
	"robot_recruit_assault": ROBOT_RECRUIT_ACTION_CLIPS,
	"robot_recruit_sentinel": ROBOT_RECRUIT_ACTION_CLIPS,
	"robot_k9_breacher": {
		"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
		"missile_salvo": ["MissileSalvo"], "melee": ["Melee"],
	},
	"robot_titan_combat": {
		"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
		"missile_salvo": ["MissileSalvo"], "melee": ["Melee"],
	},
	"robot_combat": {
		"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "missile_salvo": ["MissileSalvo"],
		"cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"], "melee": ["Melee"],
	},
	"robot_support": {
		"idle": ["Rotor_Spin"], "move": ["Rotor_Spin"], "heal": ["MedicalAid"],
		"cover": ["CoverStudyRotor"], "hit": ["Hit"], "death": ["Death"], "fire": ["Shoot"],
	},
}
const PSI_ENEMY_MODELS := [
	"enemy_psi", "enemy_mutant_03_acid_psychic", "enemy_mutant_19_hive_scarred",
	"enemy_raider_10_dust_preacher", "enemy_novatek_hybrid_psi",
]
const THRUSTER_AIRFRAMES := [
	"vehicle_aerial_military_06_railgun_strike_craft",
	"vehicle_aerial_military_08_heavy_bomber_skimmer",
	"vehicle_aerial_military_09_electronic_warfare_drone",
	"vehicle_aerial_military_10_command_airship_platform",
]
const TRACKED_GUNS := ["vehicle_terrestrial_military_01_battle_tank", "vehicle_terrestrial_military_05_railgun_destroyer"]
const TRACKED_SCANNERS := ["vehicle_terrestrial_military_07_drone_command_halftrack", "vehicle_terrestrial_military_08_mine_clearer"]

func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2:
		push_error("Expected the portable actor directory and the source actor index")
		quit(1)
		return
	var index = JSON.parse_string(FileAccess.get_file_as_string(args[1]))
	if not index is Dictionary or index.is_empty():
		push_error("Invalid source actor index")
		quit(1)
		return
	OS.unset_environment("CYBERCITY_3D_INDIVIDUAL_MODELS")
	var field = load("res://scripts/visual_battlefield.gd").new()
	field._actor_root = args[0]
	field._environment_view = SubViewport.new()
	field._environment_view.add_child(Camera3D.new())
	field.add_child(field._environment_view)
	root.add_child(field)
	var loaded := 0
	var animated := 0
	var missing_animations := 0
	var unlit_meshes := 0
	var actions_checked := 0
	var enemy_actions_checked := 0
	var enemies_checked := 0
	var vehicles_checked := 0
	for key: String in index:
		var actor: Node3D = field._instantiate_actor_model("", key)
		if actor != null and actor.get_meta("catalogue_model_key", "") == "individual/" + key and not actor.find_children("*", "MeshInstance3D", true, false).is_empty():
			loaded += 1
			for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
				if not mesh.get_layer_mask_value(2):
					unlit_meshes += 1
			var player: AnimationPlayer
			if actor.has_meta("animation_player"):
				player = actor.get_meta("animation_player") as AnimationPlayer
			if key.begins_with("vehicle_"):
				if check_vehicle(field, actor, player, key):
					vehicles_checked += 1
				else:
					missing_animations += 1
					push_error("Native vehicle animation contract failed: " + key)
			if player != null and not player.get_animation_list().is_empty():
				animated += 1
				if not key.begins_with("vehicle_") and not Array(player.get_animation_list()).any(
						func(clip: StringName) -> bool: return "death" in str(clip).to_lower()):
					missing_animations += 1
					push_error("Missing native death clip on combatant: " + key)
				var is_agent := key.begins_with("agent_") or key.begins_with("arcade_tripo_agent_")
				var expected: Dictionary = AGENT_ACTION_CLIPS if is_agent else SUPPORT_ACTION_CLIPS.get(key, {})
				var arcade_armor := key.begins_with("arcade_tripo_power_armor")
				if arcade_armor:
					expected = ARMOR_ACTION_CLIPS
				var enemy_model := key.begins_with("enemy_")
				if arcade_armor or key.begins_with("robot_recruit_") or key in ["enemy_corp_37_sniper", "enemy_corp_samurai_sniper"]:
					if not actor.has_meta("weapon_muzzle_socket") and not actor.has_meta("weapon_muzzle_skeleton"):
						missing_animations += 1
						push_error("Missing native firing socket: " + key)
				if enemy_model:
					expected = enemy_action_clips(key)
					enemies_checked += 1
				for action: String in expected:
					player.stop()
					field._update_actor_clip(actor, action, true)
					if not player.is_playing() or player.assigned_animation not in expected[action]:
						missing_animations += 1
						push_error("Native action %s fell back on %s: %s" % [action, key, player.assigned_animation])
					elif enemy_model:
						enemy_actions_checked += 1
					else:
						actions_checked += 1
			elif not (key.begins_with("vehicle_aerial_") and key.ends_with("_crashed")):
				missing_animations += 1
				push_error("Missing animation on non-wreck actor: " + key)
			print("PORTABLE_ACTOR_LOADED ", key, " ", player.get_animation_list() if player != null else [])
		else:
			push_error("Missing exact portable actor or geometry: " + key)
		if actor != null:
			actor.free()
		field._actor_scenes.clear()
	print("PORTABLE_ACTORS ", loaded, "/", index.size(), " with animation: ", animated,
		"; meshes missing actor lighting layer: ", unlit_meshes)
	print("PORTABLE_AGENT_AND_SUPPORT_ACTIONS ", actions_checked)
	print("PORTABLE_ENEMY_ACTIONS ", enemy_actions_checked, " across ", enemies_checked, " models")
	print("PORTABLE_VEHICLE_MODELS ", vehicles_checked)
	field.free()
	quit(0 if loaded == index.size() and missing_animations == 0 and unlit_meshes == 0 else 1)


func enemy_action_clips(key: String) -> Dictionary:
	var clips := {"idle": ["Idle"], "hit": ["Hit"], "death": ["Death"]}
	clips["move"] = ["Wheel_Roll"] if key == "enemy_raider_05_bike_scout" else ["Walk"]
	if key.begins_with("enemy_starver_") or key.begins_with("enemy_mutant_animal_"):
		clips["melee"] = ["Melee"]
	elif key in PSI_ENEMY_MODELS or (key.begins_with("enemy_corp_") and key.ends_with("_psi")):
		clips["psi"] = ["PsiCast"]
	else:
		clips["fire"] = ["Shoot"]
	return clips


func check_vehicle(field, actor: Node3D, player: AnimationPlayer, key: String) -> bool:
	if key.ends_with("_crashed"):
		return player == null
	if player == null:
		return false
	if key.begins_with("vehicle_aerial_"):
		var idle := "Idle" if key in THRUSTER_AIRFRAMES else "Rotor_Spin"
		field._update_actor_clip(actor, "idle", true)
		if player.current_animation != idle or player.get_animation(idle).loop_mode != Animation.LOOP_LINEAR:
			return false
		if key in THRUSTER_AIRFRAMES:
			field._update_actor_clip(actor, "move", true)
			return player.current_animation == "Walk"
		return true
	if key in TRACKED_SCANNERS or actor.has_meta("tread_player"):
		var treads := actor.get_meta("tread_player", null) as AnimationPlayer
		if treads == null or player.current_animation != "Idle":
			return false
		var period := float(actor.get_meta("tread_cycle_distance"))
		field._seek_distance_cycle(actor, treads, "Wheel_Roll", "tread_phase", period * 0.25, period)
		if not is_equal_approx(treads.current_animation_position, treads.get_animation("Wheel_Roll").length * 0.25):
			return false
		if key in TRACKED_GUNS:
			field._update_actor_clip(actor, "fire", true)
			return player.current_animation == "Shoot"
		return true
	var radius := float(actor.get_meta("wheel_radius", 0.0))
	if radius <= 0.0:
		return false
	field._update_actor_clip(actor, "move", true)
	if player.current_animation != "Wheel_Roll":
		return false
	field._sync_wheel_roll(actor, TAU * radius * 0.25, radius)
	if player.is_playing() or not is_equal_approx(player.current_animation_position, player.get_animation("Wheel_Roll").length * 0.25):
		return false
	if key in TRACKED_GUNS:
		field._update_actor_clip(actor, "fire", true)
		return player.current_animation == "Shoot"
	return true
