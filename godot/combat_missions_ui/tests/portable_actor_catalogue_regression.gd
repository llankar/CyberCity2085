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
const SUPPORT_ACTION_CLIPS := {
	"power_armor": ARMOR_ACTION_CLIPS,
	"power_armor_heavy": ARMOR_ACTION_CLIPS,
	"robot_combat": {
		"idle": ["Idle"], "move": ["Walk"], "fire": ["Shoot"], "missile_salvo": ["MissileSalvo"],
		"cover": ["CoverStudy"], "hit": ["Hit"], "death": ["Death"],
	},
	"robot_support": {
		"idle": ["Rotor_Spin"], "move": ["Rotor_Spin"], "heal": ["MedicalAid"],
		"cover": ["CoverStudyRotor"], "hit": ["Hit"], "death": ["Death"],
	},
}
const PSI_ENEMY_MODELS := ["enemy_psi", "enemy_mutant_03_acid_psychic", "enemy_raider_10_dust_preacher"]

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
	for key: String in index:
		# An empty fallback kind makes each ID prove its exact portable selection.
		var actor: Node3D = field._instantiate_actor_model("", key)
		if actor != null and not actor.find_children("*", "MeshInstance3D", true, false).is_empty():
			loaded += 1
			for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
				if not mesh.get_layer_mask_value(2):
					unlit_meshes += 1
			var player: AnimationPlayer
			if actor.has_meta("animation_player"):
				player = actor.get_meta("animation_player") as AnimationPlayer
			if player != null and not player.get_animation_list().is_empty():
				animated += 1
				if not key.begins_with("vehicle_") and not Array(player.get_animation_list()).any(
						func(clip: StringName) -> bool: return "death" in str(clip).to_lower()):
					missing_animations += 1
					push_error("Missing native death clip on combatant: " + key)
				var expected: Dictionary = AGENT_ACTION_CLIPS if key.begins_with("agent_") else SUPPORT_ACTION_CLIPS.get(key, {})
				var enemy_model := key.begins_with("enemy_")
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
	field.free()
	quit(0 if loaded == index.size() and missing_animations == 0 and unlit_meshes == 0 else 1)


func enemy_action_clips(key: String) -> Dictionary:
	var clips := {"idle": ["Idle"], "hit": ["Hit"], "death": ["Death"]}
	clips["move"] = ["Wheel_Roll"] if key == "enemy_raider_05_bike_scout" else ["Walk"]
	if key.begins_with("enemy_starver_") or key.begins_with("enemy_mutant_animal_"):
		clips["melee"] = ["Melee"]
	elif key in PSI_ENEMY_MODELS:
		clips["psi"] = ["PsiCast"]
	else:
		clips["fire"] = ["Shoot"]
	return clips
