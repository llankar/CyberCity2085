extends SceneTree

class OverlappingBattlefield extends Node2D:
	var ally := Node2D.new()
	var battlefield_rect := Rect2(0, 0, 800, 600)
	var move_range_cells: Array[Vector2i] = [Vector2i(1, 2)]

	func world_to_cell(point: Vector2) -> Vector2i:
		return Vector2i(point / 40.0)

	func pick_native_combatant(_screen_point: Vector2) -> Node2D:
		return ally

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() != 1:
		push_error("Expected a combat handoff JSON")
		quit(1)
		return
	var mission = load("res://scenes/combat_mission_ui.tscn").instantiate()
	mission.handoff_path = args[0]
	root.add_child(mission)
	var original_field = mission._battlefield
	var field := OverlappingBattlefield.new()
	mission.add_child(field)
	field.add_child(field.ally)
	mission._battlefield = field
	mission.turn_side = "player"
	mission.visual_mode = true
	var ground := root.get_canvas_transform() * Vector2(60, 100)
	var occupied := root.get_canvas_transform() * Vector2(60, 60)
	mission.selected_action = "Move"
	var passed: bool = mission._pick_map_unit(ground) == null \
		and mission._pick_map_unit(occupied) == field.ally
	mission.selected_action = "First Aid"
	passed = passed and mission._pick_map_unit(ground) == field.ally
	mission._battlefield = original_field
	if passed:
		print("MOVE_CLICK_PRIORITY_PASS")
	else:
		push_error("Move destination must beat the overlapping silhouette, while unit targeting stays available")
	quit(0 if passed else 1)
