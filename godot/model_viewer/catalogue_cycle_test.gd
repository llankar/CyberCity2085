extends SceneTree

const LOADER = preload("res://glb_loader.gd")
const CLIPS = ["Idle", "Walk", "Run", "Shoot", "Melee", "CoverStudy", "CoverEnter",
	"CoverExit", "Hit", "Death", "PsiCast", "MedicalAid"]
const SAMPLES = 17

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 2 or not args[1].is_valid_int() or int(args[1]) < 1:
		push_error("Expected a GLB directory and the expected number of models.")
		quit(2)
		return
	var paths := DirAccess.get_files_at(args[0])
	var checked := 0
	var clips := 0
	var failures := 0
	for file in paths:
		if file.get_extension().to_lower() != "glb":
			continue
		var actor := LOADER.load_model(args[0].path_join(file))
		if actor == null:
			push_error("GLB load failed: " + file)
			failures += 1
			continue
		root.add_child(actor)
		var rigs: Array[Node] = actor.find_children("*", "Skeleton3D", true, false)
		var players: Array[Node] = actor.find_children("*", "AnimationPlayer", true, false)
		var attachments: Array[Node] = actor.find_children("Equipment*", "Node3D", true, false)
		if rigs.is_empty() or players.is_empty():
			push_error("Missing native skeleton or player: " + file)
			failures += 1
			actor.free()
			continue
		var player := players.front() as AnimationPlayer
		for clip in CLIPS:
			if not player.has_animation(clip):
				push_error("Missing clip %s/%s" % [file, clip])
				failures += 1
				continue
			var animation := player.get_animation(clip)
			player.play(clip)
			player.advance(0.0)
			player.pause()
			var first: Array[Transform3D] = []
			var changed := false
			var finite := is_finite(animation.length) and animation.length > 0.0
			for i in SAMPLES:
				player.seek(animation.length * i / (SAMPLES - 1), true)
				var index := 0
				for rig: Skeleton3D in rigs:
					rig.force_update_all_bone_transforms()
					for bone in rig.get_bone_count():
						var pose := rig.get_bone_global_pose(bone)
						finite = finite and pose.is_finite()
						if i == 0:
							first.append(pose)
						else:
							changed = changed or not first[index].is_equal_approx(pose)
						index += 1
				for prop: Node3D in attachments:
					finite = finite and prop.global_transform.is_finite()
			if finite and (changed or clip == "Idle"):
				clips += 1
				print("CYCLE_PASS ", file.get_basename(), " ", clip, " samples=", SAMPLES,
					" bones=", first.size(), " attachments=", attachments.size())
			else:
				push_error("Invalid cycle %s/%s finite=%s changed=%s" % [file, clip, finite, changed])
				failures += 1
		checked += 1
		actor.free()
	print("CYCLE_SUMMARY models=", checked, " clips=", clips, " poses=", clips * SAMPLES, " failures=", failures)
	quit(0 if checked == int(args[1]) and failures == 0 else 1)
