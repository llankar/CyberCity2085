extends SceneTree

const VIEWER = preload("res://viewer.tscn")
const CLIPS = ["Idle", "Walk", "Run", "Shoot", "Melee", "CoverStudy", "CoverEnter",
	"CoverExit", "Hit", "Death", "PsiCast", "MedicalAid"]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or args.size() > 3 or (args.size() == 3 and args[2] != "--sequence"):
		push_error("Pass the retargeted GLB, optionally a capture directory and --sequence.")
		quit(2)
		return
	var viewer := VIEWER.instantiate()
	root.add_child(viewer)
	if not viewer.load_model(args[0]):
		quit(1)
		return
	var skeletons: Array[Node] = viewer.model.find_children("*", "Skeleton3D", true, false)
	if skeletons.is_empty() or viewer.players.is_empty():
		push_error("Missing skeleton or animation player")
		quit(1)
		return
	var skeleton := skeletons.front() as Skeleton3D
	var bone := skeleton.find_bone("mixamorig_Hips")
	if bone < 0:
		for index in skeleton.get_bone_count():
			if skeleton.get_bone_name(index).ends_with("Hips"):
				bone = index
				break
	if bone < 0:
		push_error("Missing target hips bone")
		quit(1)
		return
	var player: AnimationPlayer = viewer.players.front()
	var capture_sequence := args.size() == 3
	var passed := true
	for clip in CLIPS:
		if not player.has_animation(clip):
			push_error("Missing clip: " + clip)
			passed = false
			continue
		var animation := player.get_animation(clip)
		for index in viewer.tracks.size():
			if str(viewer.tracks[index].clip) == clip:
				viewer.clips.select(index)
				viewer.select_clip(index)
				break
		player.play(clip)
		player.advance(0.0)
		skeleton.force_update_all_bone_transforms()
		var first_pose: Array[Transform3D] = []
		for index in skeleton.get_bone_count():
			first_pose.append(skeleton.get_bone_global_pose(index))
		player.seek(animation.length * 0.4, true)
		player.pause()
		skeleton.force_update_all_bone_transforms()
		var transform := skeleton.get_bone_global_pose(bone)
		if animation.get_track_count() < 20 or not transform.is_finite():
			push_error("Invalid animation or pose: " + clip)
			passed = false
		if clip != "Idle" and not pose_changes(skeleton, first_pose):
			push_error("The clip has tracks but does not move the skeleton: " + clip)
			passed = false
		print("RETARGET_CLIP ", clip, " ", animation.get_track_count(), " tracks")
		if capture_sequence:
			for frame in 9:
				player.seek(animation.length * frame / 8.0, true)
				skeleton.force_update_all_bone_transforms()
				for index in skeleton.get_bone_count():
					if not skeleton.get_bone_global_pose(index).is_finite():
						push_error("Non-finite bone pose in %s, sample %d, bone %s"
							% [clip, frame, skeleton.get_bone_name(index)])
						passed = false
				await process_frame
				await RenderingServer.frame_post_draw
				var path := args[1].path_join("%s-%02d.png" % [clip, frame])
				var result := root.get_texture().get_image().save_png(path)
				passed = passed and result == OK
		elif args.size() > 1:
			await process_frame
			await RenderingServer.frame_post_draw
			var result := root.get_texture().get_image().save_png(args[1].path_join(clip + ".png"))
			passed = passed and result == OK
	if passed:
		print("RETARGET_NATIVE_OK ", CLIPS.size())
	quit(0 if passed else 1)

func pose_changes(skeleton: Skeleton3D, first_pose: Array[Transform3D]) -> bool:
	for index in first_pose.size():
		if not first_pose[index].is_equal_approx(skeleton.get_bone_global_pose(index)):
			return true
	return false


