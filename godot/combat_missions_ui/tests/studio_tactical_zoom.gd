extends SceneTree
## Capture the actual tactical viewport before any arrival or animation override.
## Arguments: handoff JSON, output prefix, optional --lower for a shallower angle.

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or args.size() > 3 or (args.size() == 3 and args[2] != "--lower"):
		quit(2)
		return
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = args[0]
	root.add_child(scene)
	await create_timer(.15).timeout
	var field = scene._battlefield
	var stage: SubViewport = field._environment_view
	var cam := stage.get_camera_3d()
	if not cam or cam.projection != Camera3D.PROJECTION_ORTHOGONAL:
		quit(1)
		return
	var direction := cam.global_basis.z if args.size() == 2 else Vector3(10,12,39).normalized()
	scene.process_mode = Node.PROCESS_MODE_DISABLED
	stage.size = Vector2i(1600,1200)
	stage.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var count := 0
	for entry in field._actor_models.values():
		var actor: Node3D = entry.model
		if not actor.has_meta("studio_identity") or not actor.is_visible_in_tree():
			continue
		var agent: String = actor.get_meta("studio_identity")
		var robot := agent == "wraith-7"
		var focus := actor.global_position + Vector3(0,1.84 if robot else 1.56,.04)
		cam.position = focus + direction*1.8
		cam.look_at(focus)
		cam.size = .71 if robot else .625
		await process_frame
		await RenderingServer.frame_post_draw
		var picture := stage.get_texture().get_image()
		if picture.save_png(args[1]+agent+".png") != OK:
			quit(1)
			return
		count += 1
	print("TACTICAL_ZOOM ",count)
	quit(0 if count else 1)
