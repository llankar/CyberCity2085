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
	if args.size() != 1:
		push_error("Expected the native map GLB")
		quit(1)
		return
	var field = load("res://scripts/visual_battlefield.gd").new()
	root.add_child(field)
	field.viewport_size = Vector2(1920, 1080)
	if not field.load_environment_model(args[0]):
		quit(1)
		return
	field._compute_rect()
	for visual_id: String in VEHICLES:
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
		for leg in range(1, path.size()):
			var source: Vector2 = field.cell_to_world(path[leg - 1])
			var destination: Vector2 = field.cell_to_world(path[leg])
			token.play_action("move", destination)
			var actor_start := actor.position
			token.position = source.lerp(destination, 0.5)
			field.sync_environment_actors(tokens, "v0")
			assert(is_equal_approx(actor.position.distance_to(actor_start), 0.5), visual_id)
			assert(actor.basis.x.normalized().dot(actor_start.direction_to(actor.position)) > 0.99, visual_id)
			token.position = destination
			token.play_action("idle")
			field.sync_environment_actors(tokens, "v0")
			assert(is_equal_approx(actor.position.distance_to(actor_start), 1.0), visual_id)
			var settled := actor.position
			field.sync_environment_actors(tokens, "v0")
			assert(actor.position.is_equal_approx(settled), visual_id)
		field.sync_environment_actors({}, "")
		token.queue_free()
		print("TRACKED_MOVE_PASS ", visual_id)
	quit(0)
