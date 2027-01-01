extends SceneTree

const SIDEARMS := [
	"agent_diverse_09_blue_mohawk_scout",
	"agent_diverse_13_silver_pistol",
	"agent_diverse_18_red_enforcer",
]
const RETIRED_ACTOR_MODELS = preload("res://scripts/retired_actor_models.json").data
const INCLINED_SIDEARMS := [
	"agent_diverse_03_magenta_pistol",
	"agent_diverse_17_yellow_strike",
	"agent_diverse_25_redline_runner",
]

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var args := OS.get_cmdline_user_args()
	assert(args.size() == 2 or (args.size() == 3 and args[2] == "--inclined"),
		"Expected catalogue, evidence directory and optional inclined sidearms")
	var sidearms := INCLINED_SIDEARMS if "--inclined" in args else SIDEARMS
	root.size = Vector2i(1920, 1080)
	var handoff := args[1].path_join("handoff.json")
	var file := FileAccess.open(handoff, FileAccess.WRITE)
	const MAP := "city_interior_server_room"
	file.store_string(JSON.stringify({
		"asset_base_dir": ProjectSettings.globalize_path("res://../.."),
		"audio": {"enabled": false},
		"map": {"path": "assets/maps/" + MAP + ".png", "environment": "interior",
			"model_3d": args[0].path_join("maps_3d/" + MAP + ".glb")},
		"mission": {"title": "Sidearm muzzle review", "starting_enemy_count": 1},
		"squad": [{"name": "Sidearm operator", "role": "samurai", "visual_asset": sidearms[0],
			"available_actions": ["Move", "Pistol Shot"], "aim": 10}],
	}))
	file.close()
	var scene = load("res://scenes/combat_mission_ui.tscn").instantiate()
	scene.handoff_path = handoff
	root.add_child(scene)
	await create_timer(.25).timeout
	var board = scene._battlefield
	assert(board.has_environment_model())
	var shooter: Dictionary = scene.player_units[0]
	var target: Dictionary = scene.enemy_units[0]
	var origin: Vector2i = shooter.position
	var destination := origin
	for cell: Vector2i in board.reachable_cells(origin, 6):
		var offset := cell - origin
		if absi(offset.x) + absi(offset.y) >= 4 and board.has_los(origin, cell, []):
			destination = cell
			break
	assert(destination != origin)
	var audio: Array[String] = []
	scene.get_node("/root/CombatSignals").audio_event.connect(func(event: String): audio.append(event))
	for key: String in sidearms:
		var replacement := str(RETIRED_ACTOR_MODELS.get(key, ""))
		var has_tripo := not replacement.is_empty()
		var expected := replacement if has_tripo else key
		var action := "Magnum Shot" if has_tripo else "Pistol Shot"
		shooter.merge({"ap": 4, "visual_asset": key, "available_actions": ["Move", action],
			"primary_visual": "katana" if has_tripo else "",
			"sidearm_visual": "heavy_pistol" if has_tripo else "",
			"sidearm_action": action if has_tripo else ""}, true)
		target.merge({"position": destination, "hp": 100, "max_hp": 100}, true)
		scene._spawn_all_tokens()
		scene._update_player_visibility()
		scene._sync_display()
		scene._camera.position = board.cell_to_world(origin).lerp(board.cell_to_world(destination), 0.5)
		scene._camera.zoom = Vector2.ONE * scene._close_zoom()
		scene._camera.force_update_scroll()
		board.sync_environment_actors(scene._unit_tokens, "p0")
		var model: Node3D = board._actor_models.p0.model
		assert(model.visible and model.get_meta("catalogue_model_key") == "individual/" + expected)
		assert(not scene._unit_tokens.p0.model_body_visible and not scene._unit_tokens.e0.model_body_visible)
		audio.clear()
		scene._on_action_pressed(action)
		seed(1)
		scene._on_unit_clicked(0, true)
		var muzzle: Vector2 = board.weapon_muzzle_position("p0", scene._unit_tokens)
		var trail: Array = scene._visual_fx.effects.filter(func(effect: Dictionary): return effect.kind == "fire")
		assert(muzzle.is_finite() and trail.size() == 1 and muzzle.distance_to(trail[0].from) < 0.5, key)
		assert(shooter.ap == 3 and (target.hp < 100 if has_tripo else target.hp == 96 and audio.has("fire_pistol")), key)
		await create_timer(.05).timeout
		await RenderingServer.frame_post_draw
		assert(root.get_texture().get_image().save_png(args[1].path_join(key + ".png")) == OK)
		print("NATIVE_SIDEARM_MUZZLE_PASS ", key, " damage=", 100 - target.hp, " muzzle=", muzzle)
		await create_timer(.65).timeout
	quit()
