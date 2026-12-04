extends SceneTree

const VEHICLES := [
	"vehicle_terrestrial_military_01_battle_tank",
	"vehicle_terrestrial_military_05_railgun_destroyer",
	"vehicle_terrestrial_military_07_drone_command_halftrack",
	"vehicle_terrestrial_military_08_mine_clearer",
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() not in [1, 2, 3]:
		push_error("Expected a map GLB, optional candidate directory and optional scanner vehicle ID")
		quit(1)
		return
	var field = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(field)
	field.viewport_size = Vector2(1920, 1080)
	if not field.load_environment_model(args[0]):
		quit(1)
		return
	field._compute_rect()
	assert_bounds_exclude_origin_and_hidden_geometry(field)
	var visual_ids := VEHICLES
	if args.size() > 1:
		field._actor_root = args[1]
		visual_ids = [args[2] if args.size() == 3 else VEHICLES[2]]
	for visual_id: String in visual_ids:
		var token = load("res://scripts/unit_visual.gd").new()
		token.unit_data = {"role": "vehicle", "hp": 30, "visual_asset": visual_id}
		root.add_child(token)
		var tokens := {"v0": token}
		var start := Vector2i(16, 14)
		var path := [start, start + Vector2i.RIGHT, start + Vector2i.ONE]
		token.position = field.cell_to_world(start)
		field.sync_environment_actors(tokens, "v0")
		assert(not token.model_body_visible and field._actor_scenes.get("individual/" + visual_id) != null)
		var actor: Node3D = field._actor_models.v0.model
		var scanners := actor.find_children("CommandScanner_*", "MeshInstance3D", true, false)
		var expected_scanners := 2 if visual_id.ends_with("halftrack") else (1 if visual_id.ends_with("mine_clearer") else 0)
		assert(scanners.size() == expected_scanners, visual_id)
		var animation := actor.get_meta("animation_player") as AnimationPlayer
		var tread := actor.get_meta("tread_player") as AnimationPlayer if actor.has_meta("tread_player") else null
		if args.size() > 1:
			assert(tread != null and not tread.is_playing())
		for leg in range(1, path.size()):
			var source: Vector2 = field.cell_to_world(path[leg - 1])
			var destination: Vector2 = field.cell_to_world(path[leg])
			token.play_action("move", destination)
			var actor_start := actor.position
			var tread_start := tread.current_animation_position if tread != null else 0.0
			token.position = source.lerp(destination, 0.5)
			field.sync_environment_actors(tokens, "v0")
			assert(is_equal_approx(actor.position.distance_to(actor_start), 0.5), visual_id)
			assert(actor.basis.x.normalized().dot(actor_start.direction_to(actor.position)) > 0.99, visual_id)
			var floor := INF
			var floor_mesh := ""
			for mesh: MeshInstance3D in actor.find_children("*", "MeshInstance3D", true, false):
				if not mesh.is_visible_in_tree() or mesh.mesh == null or mesh.skin != null:
					continue
				for surface in mesh.mesh.get_surface_count():
					for vertex: Vector3 in mesh.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
						var height := (mesh.global_transform * vertex).y
						if height < floor:
							floor = height
							floor_mesh = str(mesh.name)
			print("TRACKED_FLOOR ", visual_id, " ", floor, " ", floor_mesh)
			assert(absf(floor) < 0.03, "Running gear must stay near the ground: " + visual_id)
			if tread != null:
				assert(not is_equal_approx(tread.current_animation_position, tread_start))
			if not scanners.is_empty():
				assert(animation.current_animation == "Idle", visual_id)
				animation.seek(0.0, true)
				var scanner_bases: Array[Basis] = []
				for scanner: MeshInstance3D in scanners:
					scanner_bases.append(scanner.basis)
				animation.seek(0.6, true)
				for index in scanners.size():
					assert(not scanners[index].basis.is_equal_approx(scanner_bases[index]), visual_id)
			token.position = destination
			token.play_action("idle")
			field.sync_environment_actors(tokens, "v0")
			assert(is_equal_approx(actor.position.distance_to(actor_start), 1.0), visual_id)
			var settled := actor.position
			var settled_phase := tread.current_animation_position if tread != null else 0.0
			field.sync_environment_actors(tokens, "v0")
			assert(actor.position.is_equal_approx(settled), visual_id)
			if tread != null:
				assert(is_equal_approx(tread.current_animation_position, settled_phase))
		# Repositioning an idle token is not travelled distance or a turn.
		var settled_heading := actor.basis
		var settled_phase := tread.current_animation_position if tread != null else 0.0
		token.position = field.cell_to_world(start + Vector2i(3, 0))
		field.sync_environment_actors(tokens, "v0")
		assert(actor.basis.is_equal_approx(settled_heading), "Idle repositioning turned the hull: " + visual_id)
		if tread != null:
			assert(is_equal_approx(tread.current_animation_position, settled_phase), "Idle repositioning spins the tracks: " + visual_id)
		print("TRACKED_IDLE_REPOSITION_PASS ", visual_id)
		field.sync_environment_actors({}, "")
		token.queue_free()
		print("TRACKED_MOVE_PASS ", visual_id)
	quit(0)


func assert_bounds_exclude_origin_and_hidden_geometry(field) -> void:
	var hull := MeshInstance3D.new()
	hull.mesh = BoxMesh.new()
	hull.position.y = 2.0
	root.add_child(hull)
	var hidden := MeshInstance3D.new()
	hidden.mesh = BoxMesh.new()
	hidden.hide()
	root.add_child(hidden)
	var meshes: Array[Node] = [hidden, hull]
	var bounds: AABB = field._visible_mesh_bounds(meshes)
	assert(is_equal_approx(bounds.position.y, 1.5))
	hull.queue_free()
	hidden.queue_free()
