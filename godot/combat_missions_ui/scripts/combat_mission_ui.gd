extends Control
## CombatRoot — owns all game state, builds the scene tree programmatically,
## and coordinates Battlefield / UnitToken / HudController / PhaseBanner /
## AudioManager / MissionResults via CombatSignals.
## All combat logic (unit building, AI, damage, initiative) is preserved intact.

# ─── Palette ──────────────────────────────────────────────────────────────────
const PANEL      := Color(0.02, 0.05, 0.08, 0.94)
const NEON       := Color(0.10, 0.95, 0.72, 1.0)
const TEXT       := Color(0.84, 0.95, 0.92, 1.0)
const WARN       := Color(1.00, 0.72, 0.22, 1.0)
const PLAYER_COL := Color(0.10, 0.95, 0.72, 1.0)
const ENEMY_COL  := Color(1.00, 0.34, 0.30, 1.0)
const ROLE_SNIPER  := Color(0.56, 0.88, 1.0,  1.0)
const ROLE_PSI     := Color(0.76, 0.56, 1.0,  1.0)
const ROLE_SAMURAI := Color(0.28, 1.0,  0.74, 1.0)

const ACTIONS: Array[String] = ["MOVE", "MELEE", "FIRE", "PSI", "DEFEND", "OVERWATCH", "END TURN"]
const GUARD_DEFENSE_BONUS := 3
const GUARD_HIT_PENALTY := 12
const GUARD_DAMAGE_REDUCTION := 1

# Named actions implemented by the tactical client. The handoff can also
# contain equipment names whose bonuses are already included in agent stats.
const _ACTION_DEFS: Dictionary = {
	"Precision Shot": {"type":"FIRE","range":36,"damage":11,"heal":0,"ap":2},
	"Shotgun Blast": {"type":"FIRE","range":8,"damage":9,"heal":0,"ap":1},
	"SMG Spray": {"type":"FIRE","range":10,"damage":5,"heal":0,"ap":1},
	"Plasma Shot": {"type":"FIRE","range":12,"damage":6,"heal":0,"ap":1},
	"Magnum Shot": {"type":"FIRE","range":12,"damage":6,"heal":0,"ap":1},
	"Gravity Shot": {"type":"FIRE","range":30,"damage":12,"heal":0,"ap":2},
	"Arc Discharge": {"type":"FIRE","range":24,"damage":7,"heal":0,"ap":2},
	"Fire Spray": {"type":"FIRE","range":10,"damage":7,"heal":0,"ap":2},
	"Shock Burst": {"type":"FIRE","range":18,"damage":7,"heal":0,"ap":1},
	"Minigun Spray": {"type":"FIRE","range":24,"damage":9,"heal":0,"ap":2},
	"Rail Shot": {"type":"FIRE","range":36,"damage":12,"heal":0,"ap":2},
	"Rocket Volley": {"type":"FIRE_AOE","range":24,"damage":10,"heal":0,"ap":2,"aoe_radius":2},
	"Grenade": {"type":"FIRE_AOE","range":12,"damage":8,"heal":0,"ap":2,"aoe_radius":2},
	"EMP Pulse": {"type":"FIRE","range":18,"damage":5,"heal":0,"ap":1},
	"Sensor Lock": {"type":"FIRE","range":9,"damage":3,"heal":0,"ap":1,"hit_bonus":20},
	"Stun Strike": {"type":"MELEE","range":1,"damage":4,"heal":0,"ap":1},
	"Silent Kill": {"type":"MELEE","range":1,"damage":6,"heal":0,"ap":1},
	"Shield Bash": {"type":"MELEE","range":1,"damage":6,"heal":0,"ap":1},
	"Move":          {"type": "MOVE",     "range": 0, "damage": 0, "heal": 0, "ap": 0},
	"Defend":        {"type": "DEFEND",   "range": 0, "damage": 0, "heal": 0, "ap": 1},
	"Overwatch":     {"type": "OVERWATCH","range": 0, "damage": 0, "heal": 0, "ap": 1},
	"Pistol Shot":   {"type": "FIRE",     "range": 10, "damage": 4, "heal": 0, "ap": 1},
	"Rifle Burst":   {"type": "FIRE",     "range": 24, "damage": 7, "heal": 0, "ap": 1},
	"Plasma Burst":  {"type": "FIRE",     "range": 18, "damage": 9, "heal": 0, "ap": 2},
	"Katana Slash":  {"type": "MELEE",    "range": 1, "damage": 7, "heal": 0, "ap": 1},
	"Blade Strike":  {"type": "MELEE",    "range": 1, "damage": 5, "heal": 0, "ap": 1},
	"Servo Punch":   {"type": "MELEE",    "range": 1, "damage": 9, "heal": 0, "ap": 1},
	"Mind Spike":    {"type": "PSI",      "range": 12,"damage": 7, "heal": 0, "ap": 1},
	"Psi Focus":     {"type": "PSI_HEAL", "range": 0, "damage": 0, "heal": 0, "ap": 1, "stress_relief": 25},
	"First Aid":    {"type": "ALLY_AID", "range": 1, "damage": 0, "heal": 2, "ap": 1},
	"Trauma Patch":  {"type": "HEAL",     "range": 0, "damage": 0, "heal": 12,"ap": 1},
	"Med Kit Pro":   {"type": "HEAL",     "range": 0, "damage": 0, "heal": 16,"ap": 1},
	"Nano-Repair Kit": {"type": "HEAL",   "range": 0, "damage": 0, "heal": 18,"ap": 1},
	"Missile Salvo": {"type": "FIRE_AOE", "range": 24, "damage": 10, "heal": 0, "ap": 2, "aoe_radius": 2},
	"VTOL Heavy Strike": {"type": "FIRE_AOE", "range": 999, "damage": 14, "heal": 0, "ap": 0, "aoe_radius": 2},
}
const GRID_COLS := 40
const RETREAT_PROMPT := "Confirm retreat — R or Enter: confirm / Esc: cancel / click RETREAT."
const END_TURN_PROMPT := "Confirm end turn — T or Enter: confirm / Esc: cancel / click END TURN."
const GRID_ROWS := 28
const TOP_BAR_H    : float = 44.0
const RIGHT_PANEL_W: float = 340.0
const STRIP_H      : float = 158.0
const LEFT_MARGIN  : float = 70.0

# ─── Script preloads (avoid class_name registration order issues) ─────────────
const _BFScript  = preload("res://scripts/battlefield.gd")
const _HUDScript = preload("res://scripts/hud_controller.gd")
const _BNRScript = preload("res://scripts/phase_banner.gd")
const _AUDScript = preload("res://scripts/audio_manager.gd")
const _RESScript = preload("res://scripts/mission_results.gd")
const _TOKScript = preload("res://scripts/unit_token.gd")
const _ENCScript = preload("res://scripts/encounter_generator.gd")
const _FOGScript = preload("res://scripts/fog_of_war.gd")

# ─── Component refs (untyped to avoid class-name scope errors) ────────────────
var _battlefield                 = null   # Battlefield
var _gamepad_cell := Vector2i(-1, -1)
var _units_layer   : Node2D      = null
var _hud                         = null   # HudController
var _hud_layer     : CanvasLayer = null
var _banner                      = null   # PhaseBanner
var _audio                       = null   # AudioManager
var _results                     = null   # MissionResults
var visual_mode := true
var visual_quality := 2
var environment_depth_enabled := true
var _depth_occlusion_clock := 0.0
var _pending_camera_rotation := 0
var _visual_fx = null
var _visual_obstacles: Array[Node2D] = []
var _visual_lighting: Node2D
var _unit_tokens   : Dictionary  = {}    # "p0" / "e1" → UnitToken instance

# ─── Handoff + assets ─────────────────────────────────────────────────────────
var handoff         : Dictionary = {}
var _checkpoint_queued := false
var _checkpoint_signature := ""
var _checkpoint_warning := false
var _recovery_error := ""
var _session_control_clock := 0.0
var _audio_released := false
var _audio_release_clock := 0.0
var handoff_path    := "runtime/godot_combat/mission_handoff.json"
var project_root    : String = ""
var unit_textures   : Dictionary = {}
var _visual_asset_keys: Dictionary = {}
var _visual_enemy_portraits: Dictionary = {}
var portrait_textures: Dictionary = {}
var map_texture     : Texture2D = null

# ─── Game state ───────────────────────────────────────────────────────────────
var status_line   := "Waiting for CyberCity handoff."
var battle_started: bool  = false
var battle_ended  : bool  = false
var initial_enemy_count: int=0
var elapsed_time  : float = 0.0
var selected_action: String = "MOVE"
var heavy_strike_available: bool = false
var heavy_strike_used: bool = false
var pending_end_turn_confirmation: bool = false
var pending_retreat_confirmation: bool = false
var show_combat_log: bool = false
var turn_side     : String = "player"
var turn_number   : int    = 1
var active_player_index: int = 0
var _queued_player_index: int = -1
var selected_target_index: int = 0
var enemy_turn_timer  : float = 0.0
var _pending_player_impacts := 0
var _enemy_handoff_pending := false
var _enemy_feedback_until := 0.0
var _enemy_ranged_delay := 0.0
var _enemy_impact_queues: Dictionary = {}
const ENEMY_SHOT_SPACING := 0.13
const ENEMY_MAX_SHOT_DELAY := 0.52
const ORDERED_BULLET_TRAVEL := 0.17
const ENEMY_FEEDBACK_BEAT := 0.18
const FINAL_IMPACT_BEAT := 0.32
const VisualFX = preload("res://scripts/combat_visual_fx.gd")
var enemy_turn_duration: float = 0.45
var combat_log    : Array[String] = []
var deploy_rect   : Rect2 = Rect2()
var battlefield_rect: Rect2 = Rect2()
var objective           : Dictionary = {}   # cell, type, label, action_key, …
var objective_progress  : int        = 0
var objective_completed : bool       = false
var player_units    : Array[Dictionary] = []
var enemy_units     : Array[Dictionary] = []
var vehicle_units   : Array[Dictionary] = []   # decorative only; not in combat
var initiative_entries: Array[Dictionary] = []
var overwatch_indices: Array[int] = []
var defend_indices   : Array[int] = []
var cover_nodes      : Array[Dictionary] = []
var _player_visible_cells: Dictionary = {}
var _explored_cells: Dictionary = {}

# ─── IPC to Python ────────────────────────────────────────────────────────────
var ipc_pipe_path  : String = ""   # Unix pipe path for IPC signal to Python

# ─── Camera / zoom / pan ──────────────────────────────────────────────────────
const _ZOOM_MIN        := 0.10
# Only automatic framing uses this ceiling. Manual zoom is cursor anchored.
const _AUTO_FRAME_MAX := 3.0
const _NATIVE_3D_CLOSE_TILE_WIDTH := 152.0
const _NATIVE_3D_START_TILE_WIDTH := 69.0
const _REFERENCE_TILE_WIDTH := 280.0
const BASE_VISION_RANGE := 15
const _DRAG_THRESHOLD  := 8.0   # pixels moved before a click becomes a pan
var _camera       : Camera2D  = null
var _map_root     : Node2D    = null
var _pressed_map_unit: Node2D = null
var _pan_active   : bool      = false
var _drag_started : bool      = false
var _pan_start_screen: Vector2 = Vector2.ZERO
var _pan_start_cam   : Vector2 = Vector2.ZERO

# ─── Lifecycle ────────────────────────────────────────────────────────────────

func _ready() -> void:
	set_process(true)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Set the scene clear colour here so it is unaffected by Camera2D transforms.
	# draw_rect inside _draw() is subject to the camera's world-space transform,
	# which makes it appear as a scaled rectangle rather than a full-screen fill.
	RenderingServer.set_default_clear_color(Color(0.005, 0.015, 0.025, 1.0))
	var graphics_config := ConfigFile.new()
	if graphics_config.load("user://combat_visual.cfg") == OK:
		visual_quality = clampi(int(graphics_config.get_value("graphics", "quality", 2)), 0, 2)
		environment_depth_enabled = bool(graphics_config.get_value("graphics","environment_depth",true))
	_read_args()
	_load_handoff()
	var saved: Variant = handoff.get("resume_snapshot")
	if saved is Dictionary and saved.get("camera") is Dictionary and saved.camera.get("visual_mode") is bool:
		var native_requested := not str(handoff.get("resume_model_3d", "")).is_empty() \
			or not str(_map_data().get("model_3d", "")).is_empty()
		visual_mode = "--legacy-visuals" not in OS.get_cmdline_user_args() \
			and (saved.camera.visual_mode or native_requested)
	_load_unit_textures()
	_load_map_and_portraits()
	_build_children()
	_audio.configure_soundtrack(handoff.get("audio", {}),project_root,not handoff.get("session",{}).has("audio_path"))
	_connect_signals()
	_seed_combat_state()
	call_deferred("_start_combat", "AUTO-DEPLOY")
	call_deferred("_announce_session_ready")
	queue_redraw()

func _announce_session_ready() -> void:
	await get_tree().process_frame
	if _recovery_error.is_empty():
		preload("res://scripts/session_mailbox.gd").status(handoff.get("session", {}), "combat_started")

func _session_superseded() -> bool:
	var session: Dictionary = handoff.get("session", {})
	var path := str(session.get("control_path", ""))
	if path.is_empty() or not FileAccess.file_exists(path): return false
	var command: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	return command is Dictionary and command.get("protocol_version") == 2 and command.get("session_id") == session.get("session_id") and command.get("event") == "superseded"

func _queue_tactical_checkpoint() -> void:
	if _checkpoint_queued or not battle_started or battle_ended or turn_side == "ended" or not _recovery_error.is_empty(): return
	if not handoff.get("session", {}).has("snapshot_path"): return
	_checkpoint_queued = true
	call_deferred("_write_tactical_checkpoint")

func _write_tactical_checkpoint() -> void:
	_checkpoint_queued = false
	if not battle_started or battle_ended or turn_side == "ended" or _session_superseded(): return
	var snapshot := preload("res://scripts/tactical_checkpoint.gd").capture(self)
	var signature := JSON.stringify(snapshot)
	if signature == _checkpoint_signature: return
	if preload("res://scripts/session_mailbox.gd").publish(str(handoff.session.snapshot_path), snapshot):
		_checkpoint_signature = signature
	elif not _checkpoint_warning:
		_checkpoint_warning = true
		_log_event("Tactical checkpoint unavailable; current combat continues, recovery is not guaranteed.")

func _poll_audio_release(delta: float) -> void:
	if _audio_released: return
	_audio_release_clock += delta
	if _audio_release_clock < 0.1: return
	_audio_release_clock = 0.0
	var session: Dictionary = handoff.get("session", {})
	var path := str(session.get("audio_path", ""))
	if path.is_empty() or not FileAccess.file_exists(path): return
	var message: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not message is Dictionary: return
	if message.get("protocol_version") != 2 or message.get("session_id") != session.get("session_id") or message.get("mission_id") != session.get("mission_id"): return
	if message.get("event") != "audio_released" or not message.get("audio") is Dictionary: return
	_audio.configure_soundtrack(message.audio, project_root)
	_audio_released = true

func _process(delta: float) -> void:
	_session_control_clock += delta
	if _session_control_clock >= 0.2:
		_session_control_clock = 0.0
		if _session_superseded():
			var runtime=get_node_or_null("/root/PersistentCombatRuntime")
			if runtime!=null:runtime.finish_mission(self)
			else:get_tree().quit()
			return
	_poll_audio_release(delta)
	if not battle_started:
		elapsed_time += delta
		queue_redraw()
		return
	elapsed_time += delta
	if visual_mode and _battlefield.has_environment_model():
		if _pending_camera_rotation != 0:
			_apply_pending_camera_rotation()
	if visual_mode and environment_depth_enabled and visual_quality>0 and not battle_ended:
		_depth_occlusion_clock+=delta
		if _depth_occlusion_clock>=.05:
			_depth_occlusion_clock=0
			_update_prop_occlusion()
	if turn_side == "enemy":
		if _enemy_handoff_pending:
			_try_finish_enemy_turn()
		else:
			enemy_turn_timer = maxf(0.0, enemy_turn_timer - delta)
			if enemy_turn_timer <= 0.0 and _pending_player_impacts == 0:
				_resolve_enemy_turn()
	if visual_mode and _battlefield.has_environment_model():
		# Enemy movement can reveal units during this frame.
		_battlefield.sync_environment_actors(_unit_tokens, "p%d" % active_player_index, selected_action if turn_side == "player" else "")

func _notification(what: int) -> void:
	if what == NOTIFICATION_RESIZED and _battlefield != null and not battle_ended:
		_battlefield.resize(size * 4.0)
		if _hud != null:
			_fit_hud_viewport()
		# Re-centre the camera whenever the window is resized (e.g. Win32 overlay
		# repositions the window to match Arcade's client area).  iso_tw changes
		# with the new viewport size so the camera must be recalculated.
		if _camera != null:
			_frame_squad()
		if battle_started:
			_resize_tokens()
			_build_visual_obstacles()
			_sync_display()

# ─── Child-node construction ──────────────────────────────────────────────────

func _build_children() -> void:
	# MapRoot: single transform node wrapping battlefield + units.
	# Camera2D lives here so zoom/pan affects only the map, not the HUD.
	_map_root = Node2D.new()
	_map_root.name = "MapRoot"
	add_child(_map_root)

	_camera = Camera2D.new()
	_camera.name = "Camera2D"
	_map_root.add_child(_camera)
	_camera.make_current()

	# Battlefield draws map + grid (behind units)
	_battlefield = preload("res://scripts/visual_battlefield.gd").new() if visual_mode else _BFScript.new()
	if visual_mode:
		_battlefield.top_down = "--isometric" not in OS.get_cmdline_user_args()
		var presentation := preload("res://scripts/map_presentation.gd")
		_battlefield.human_height_ratio = presentation.human_height_ratio(_map_data())
		var surface: Dictionary = presentation.entry_for(_map_data()).get("surface", {})
		var map_path := str(_map_data().get("path", ""))
		if not surface.is_empty() and map_texture != null and preload("res://scripts/environment_catalog.gd").matches_source(map_path, _asset_path(map_path), Vector2i(map_texture.get_size())):
			var rect: Array = surface.uv_rect
			var sample: Array = surface.get("sample_uv_rect", [0, 0, 1, 1])
			_battlefield.surface_texture = _load_tex(surface.path) if surface.has("path") else map_texture
			_battlefield.surface_uv = Rect2(rect[0], rect[1], rect[2], rect[3])
			_battlefield.surface_sample_uv = Rect2(sample[0], sample[1], sample[2], sample[3])
			_battlefield.surface_vertical = bool(surface.get("vertical", false))
			_battlefield.surface_feather = float(surface.get("feather", 0.0))
	_battlefield.name = "Battlefield"
	_map_root.add_child(_battlefield)
	var model_path := str(_map_data().get("model_3d", ""))
	var resume_model := str(handoff.get("resume_model_3d", ""))
	if visual_mode:
		var native_loaded := false
		if handoff.has("resume_snapshot") and not resume_model.is_empty():
			native_loaded = _battlefield.load_environment_model(_asset_path(resume_model))
			if not native_loaded:
				push_warning("Could not load recovery GLB: " + resume_model)
		var loaded_model := resume_model if native_loaded else model_path
		if not native_loaded and not model_path.is_empty():
			native_loaded = _battlefield.load_environment_model(_asset_path(model_path))
		var map_key := str(_map_data().get("key", _map_data().get("path", "")))
		if native_loaded:
			print("Combat renderer: native 3D | map: %s | GLB: %s" % [map_key, loaded_model])
		else:
			var reason := "no map GLB in handoff" if model_path.is_empty() else "map GLB could not be loaded: " + model_path
			push_warning("Combat renderer: 2.5D fallback | map: %s | %s" % [map_key, reason])

	# Units layer: parent for all UnitToken nodes
	_units_layer = Node2D.new()
	_units_layer.name = "UnitsLayer"
	_map_root.add_child(_units_layer)
	_units_layer.y_sort_enabled = visual_mode
	_visual_fx = VisualFX.new()
	_visual_fx.z_index = 50
	_map_root.add_child(_visual_fx)

	# HUD on CanvasLayer 1 — hidden until combat starts
	_hud_layer = CanvasLayer.new()
	_hud_layer.layer   = 1
	_hud_layer.visible = false
	add_child(_hud_layer)
	_hud = preload("res://scripts/visual_hud.gd").new() if visual_mode else _HUDScript.new()
	_hud.name = "HudController"
	_hud_layer.add_child(_hud)
	_configure_visual_hud()

	# Phase banner on CanvasLayer 2
	var banner_layer := CanvasLayer.new()
	banner_layer.layer = 2
	add_child(banner_layer)
	_banner = _BNRScript.new()
	var reduced_motion := bool(handoff.get("accessibility", {}).get("reduced_motion", false))
	_banner.reduced_motion = reduced_motion
	_banner.name = "PhaseBanner"
	banner_layer.add_child(_banner)

	# Audio manager (Node, no CanvasLayer needed)
	_audio = _AUDScript.new()
	_audio.name = "AudioManager"
	add_child(_audio)

	# Mission results on CanvasLayer 3
	var results_layer := CanvasLayer.new()
	results_layer.layer = 3
	add_child(results_layer)
	_results = _RESScript.new()
	_results.reduced_motion = reduced_motion
	_results.name    = "MissionResults"
	_results.visible = false
	results_layer.add_child(_results)

	# CRT post-FX on CanvasLayer 10
	var crt_layer := CanvasLayer.new()
	crt_layer.layer = 10
	crt_layer.visible = not visual_mode
	add_child(crt_layer)
	var crt_rect := ColorRect.new()
	crt_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	crt_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var crt_shader := load("res://shaders/crt.gdshader")
	if crt_shader != null:
		var crt_mat := ShaderMaterial.new()
		crt_mat.shader = crt_shader as Shader
		crt_rect.material = crt_mat
	crt_layer.add_child(crt_rect)

func _connect_signals() -> void:
	CombatSignals.action_pressed.connect(_on_action_pressed)
	CombatSignals.cell_clicked.connect(_on_cell_clicked)
	CombatSignals.unit_clicked.connect(_on_unit_clicked)
	CombatSignals.fx_at.connect(func(kind: String, pos: Vector2):
		if visual_mode: _visual_fx.burst(kind,pos,pos,0.2 if kind == "impact" else 0.0))
	CombatSignals.cell_hovered.connect(_on_pointer_cell_hovered)
	CombatSignals.unit_hovered.connect(_visual_unit_hovered)

# ─── Display sync ─────────────────────────────────────────────────────────────

func _sync_display(refresh_visibility: bool = true) -> void:
	if battle_ended: return
	if turn_side == "ended" and _banner is _BNRScript:
		_banner.dismiss()
	if refresh_visibility:
		_update_player_visibility()
	if visual_mode:
		_battlefield.toxin_markers.clear()
		for index in range(enemy_units.size()):
			var unit := enemy_units[index]
			for field in ["sludge_cell", "sludge_aim"]:
				var coords: Array = unit.get(field, [])
				if coords.size() != 2:
					continue
				var cell := Vector2i(int(coords[0]), int(coords[1]))
				if _player_visible_cells.has(cell) and (field == "sludge_cell" or _is_enemy_visible_to_player(index)):
					_battlefield.toxin_markers[cell] = field == "sludge_cell" or _battlefield.toxin_markers.get(cell, false)
	_queue_tactical_checkpoint()
	_refresh_initiative()

	# Objective proximity hint — overrides status line when actionable.
	if turn_side == "player" and selected_action != "First Aid" \
			and not pending_end_turn_confirmation and not pending_retreat_confirmation \
			and not objective.is_empty() \
			and objective.get("needs_marker", false) and objective.get("interactive", true) \
			and not objective_completed and _objective_interaction_available():
		var active := _current_active_player()
		if not active.is_empty() and int(active.get("ap", 0)) > 0:
			var apos     := _cell_position(active)
			var obj_cell := objective["cell"] as Vector2i
			var dist     := absi(obj_cell.x - apos.x) + absi(obj_cell.y - apos.y)
			var needed   := int(objective.get("progress_needed", 1))
			if dist <= int(objective.get("interact_range", 1)):
				var label := str(objective.get("label", "interact"))
				if _objective_under_guard(active):
					if _objective_can_detour():
						status_line = "%s is contested. Click to reroute through a field proxy (1 AP, one extra step)." % label
					else:
						status_line = "%s is contested. Clear nearby hostiles first." % label
				else:
					status_line = "[%s] Click marker: %s (1 AP, %d/%d)" % [
						str(active.get("name", "Agent")), label, objective_progress, needed]

	# Battlefield range highlights
	if turn_side == "player":
		var active := _current_active_player()
		if not active.is_empty():
			var origin := _cell_position(active)
			var atype  := _action_type(selected_action)
			var available_ap := maxi(0, int(active.get("ap", 0)))
			if available_ap == 0:
				_battlefield.clear_highlights()
			elif atype == "MOVE":
				var budget := _player_move_budget(active)
				_battlefield.show_move_range(_battlefield.reachable_cells(origin, budget, _player_known_occupied_cells()), origin)
			elif atype in ["FIRE", "MELEE", "PSI", "FIRE_AOE"]:
				var rng := _action_range(selected_action)
				if rng == 0:
					rng = _role_attack_range(str(active.get("role", "")), selected_action)
				_battlefield.show_attack_range(_battlefield.reachable_cells(origin, rng))
			else:
				_battlefield.clear_highlights()
		else:
			_battlefield.clear_highlights()
	else:
		_battlefield.clear_highlights()

	# Token data + flags (NOT position — position is managed by spawn/move code)
	var medic := _current_active_player()
	var selecting_aid: bool = turn_side == "player" and selected_action == "First Aid" \
		and "First Aid" in medic.get("available_actions", []) \
		and int(medic.get("ap", 0)) >= _action_ap_cost("First Aid")
	for i in range(player_units.size()):
		var key := "p%d" % i
		if not _unit_tokens.has(key): continue
		var tok = _unit_tokens[key]
		if not is_instance_valid(tok): _unit_tokens.erase(key); continue
		var u   := player_units[i] as Dictionary
		tok.update_data(u)
		tok.set_active(i == active_player_index and turn_side == "player")
		tok.has_overwatch = i in overwatch_indices
		if visual_mode:
			tok.sync_defend_pose(i in defend_indices)
		else:
			tok.has_defend = i in defend_indices
		tok.set_targeted(selecting_aid and _first_aid_reachable(medic, u) \
			and (_first_aid_amount(u) > 0 or "bleeding" in u.get("status_effects", [])))
		if visual_mode:
			tok.visible = tok.displayed_hp() > 0 or tok._death
		else:
			tok.visible = int(u.get("hp", 0)) > 0
	for j in range(enemy_units.size()):
		var key := "e%d" % j
		if not _unit_tokens.has(key): continue
		var tok = _unit_tokens[key]
		if not is_instance_valid(tok): _unit_tokens.erase(key); continue
		var u   := enemy_units[j] as Dictionary
		var currently_visible := _is_enemy_visible_to_player(j)
		tok.update_data(u)
		tok.set_active(false)
		tok.has_overwatch = currently_visible and _raider_can_react(u)
		tok.set_targeted(currently_visible and j == selected_target_index \
						  and _action_type(selected_action) in ["FIRE", "MELEE", "PSI", "FIRE_AOE"] \
						  and turn_side == "player")
		if visual_mode:
			tok.visible = currently_visible and (tok.displayed_hp() > 0 or tok._death)
		else:
			tok.visible = currently_visible and int(u.get("hp", 0)) > 0

	_update_visual_context()
	var reaction_weapon := _overwatch_weapon(_current_active_player())
	if active_player_index in overwatch_indices:
		_hud.action_tooltips["Overwatch"] = "Cancel overwatch without spending AP."
	elif not reaction_weapon.is_empty():
		var reach := mini(_action_range(reaction_weapon), _vision_range(_current_active_player()))
		_hud.action_tooltips["Overwatch"] = "%d AP. Fire %s once when a moving hostile enters this unit's line of sight within %d tiles." % [
			_action_ap_cost("Overwatch"), reaction_weapon, reach]
	else:
		_hud.action_tooltips.erase("Overwatch")
	_hud.show_log = show_combat_log
	_hud.update_state(player_units, _visible_enemy_units_for_hud(), initiative_entries,
					  active_player_index, selected_action,
					  turn_side, turn_number, combat_log,
					  portrait_textures, status_line)
	queue_redraw()

func _apply_pending_camera_rotation() -> void:
	if _pending_camera_rotation == 0:
		return
	# Routes use projected waypoints, so keep their projection until the tween ends.
	for token in _unit_tokens.values():
		if is_instance_valid(token) and token.has_method("is_moving") and token.is_moving():
			return
	var steps := _pending_camera_rotation
	_pending_camera_rotation = 0
	var zoom_fraction := _camera.zoom.x / _close_zoom() if _battlefield.has_environment_model() else 0.0
	_battlefield.rotate_environment(steps)
	_resize_tokens()
	_sync_display()
	_frame_squad(zoom_fraction)
	_camera.force_update_scroll()
	if visual_mode:
		await RenderingServer.frame_post_draw
		for label: Label in get_tree().get_nodes_in_group("combat_impact_labels"):
			if label.get_viewport() == get_viewport() and label.is_visible_in_tree() and label.modulate.a >= 0.1:
				label.get_parent().reflow_impact(label)

func _resize_tokens() -> void:
	# Called after NOTIFICATION_RESIZED: update every live token's card dimensions
	# and world position to match the new iso_tw.
	var cs := Vector2(_battlefield.iso_tw * 2.0, _battlefield.iso_tw * 2.0)
	for key in _unit_tokens.keys():
		var tok = _unit_tokens[key]
		if not is_instance_valid(tok):
			_unit_tokens.erase(key)
			continue
		tok.cell_size = cs
		if visual_mode:
			tok.terrain_scale=_battlefield.token_terrain_scale()
			tok.facing_y_scale=_battlefield.iso_tw/maxf(.001,_battlefield.iso_th) if _battlefield.top_down else 2.0
		tok._recalc_dims()
		tok.queue_redraw()
	for i in range(player_units.size()):
		var k := "p%d" % i
		if _unit_tokens.has(k) and is_instance_valid(_unit_tokens[k]):
			_unit_tokens[k].position = _battlefield.cell_to_world(_cell_position(player_units[i]))
	for j in range(enemy_units.size()):
		var k := "e%d" % j
		if _unit_tokens.has(k) and is_instance_valid(_unit_tokens[k]):
			_unit_tokens[k].position = _battlefield.cell_to_world(_cell_position(enemy_units[j]))
	for vi in range(vehicle_units.size()):
		var k := "v%d" % vi
		if _unit_tokens.has(k) and is_instance_valid(_unit_tokens[k]):
			_unit_tokens[k].position = _battlefield.cell_to_world(_cell_position(vehicle_units[vi]))

func _spawn_all_tokens() -> void:
	var reduced_motion := bool(handoff.get("accessibility", {}).get("reduced_motion", false))
	# Destroy old tokens first
	for key in _unit_tokens.keys():
		var tok = _unit_tokens[key]
		if is_instance_valid(tok):
			tok.queue_free()
	_unit_tokens.clear()

	# Use isometric tile dimensions so token radius scales to the diamond tile,
	# not the rectangular cell bounding box.
	var cell_size := Vector2(
		_battlefield.iso_tw * 2.0,   # full iso tile width
		_battlefield.iso_tw * 2.0    # treat as square; token uses x for radius
	)

	for i in range(player_units.size()):
		var u    := player_units[i] as Dictionary
		var tkey := _unit_texture_key(u, false)
		var tex  := unit_textures.get(tkey, null) as Texture2D
		var tok  = preload("res://scripts/unit_visual.gd").new() if visual_mode else _TOKScript.new()
		tok.name = "Player%d" % i
		_units_layer.add_child(tok)
		if visual_mode:
			tok.reduced_motion = reduced_motion
			tok.terrain_scale=_battlefield.token_terrain_scale()
			tok.facing_y_scale=_battlefield.iso_tw/maxf(.001,_battlefield.iso_th) if _battlefield.top_down else 2.0
		tok.setup(u, i, false, tex, cell_size)
		if visual_mode: tok.configure_animation(str(_visual_asset_keys.get(tkey,tkey)), project_root)
		var wp0 : Vector2 = _battlefield.cell_to_world(_cell_position(u))
		tok.position = wp0
		_unit_tokens["p%d" % i] = tok

	for j in range(enemy_units.size()):
		var u    := enemy_units[j] as Dictionary
		var tkey := _unit_texture_key(u, true)
		var tex  := unit_textures.get(tkey, null) as Texture2D
		var tok  = preload("res://scripts/unit_visual.gd").new() if visual_mode else _TOKScript.new()
		tok.name = "Enemy%d" % j
		_units_layer.add_child(tok)
		if visual_mode:
			tok.reduced_motion = reduced_motion
			tok.terrain_scale=_battlefield.token_terrain_scale()
			tok.facing_y_scale=_battlefield.iso_tw/maxf(.001,_battlefield.iso_th) if _battlefield.top_down else 2.0
		tok.setup(u, j, true, tex, cell_size)
		if visual_mode: tok.configure_animation(str(_visual_asset_keys.get(tkey,tkey)), project_root)
		var wp1 : Vector2 = _battlefield.cell_to_world(_cell_position(u))
		tok.position = wp1
		_unit_tokens["e%d" % j] = tok

	# Decorative vehicle tokens — use id ≥ 1000 so click handler ignores them.
	for vi in range(vehicle_units.size()):
		var v    := vehicle_units[vi] as Dictionary
		var is_ev := str(v.get("kind", "player")) == "enemy"
		var vkey := _unit_texture_key(v, is_ev) if visual_mode else str(v.get("vehicle_key", "vehicle_agent_vtol"))
		var tex  := unit_textures.get(vkey, null) as Texture2D
		var tok  = preload("res://scripts/unit_visual.gd").new() if visual_mode else _TOKScript.new()
		tok.name = "Vehicle%d" % vi
		_units_layer.add_child(tok)
		# id ≥ 1000 signals "vehicle" to _on_unit_clicked so it is silently ignored.
		if visual_mode:
			tok.reduced_motion = reduced_motion
			tok.terrain_scale=_battlefield.token_terrain_scale()
			tok.facing_y_scale=_battlefield.iso_tw/maxf(.001,_battlefield.iso_th) if _battlefield.top_down else 2.0
		tok.setup(v, 1000 + vi, is_ev, tex, cell_size)
		if visual_mode: tok.configure_animation(str(_visual_asset_keys.get(vkey,vkey)), project_root)
		tok.position = _battlefield.cell_to_world(_cell_position(v))
		_unit_tokens["v%d" % vi] = tok

# ─── Handoff & assets ─────────────────────────────────────────────────────────

func _read_args() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	for index in range(args.size()):
		if args[index] == "--handoff" and index + 1 < args.size():
			handoff_path = args[index + 1]
		elif args[index] == "--flat-environment":
			environment_depth_enabled=false
		elif args[index] == "--environment-depth":
			environment_depth_enabled=true
		elif args[index] == "--legacy-visuals":
			visual_mode = false
		elif args[index] == "--ipc_pipe" and index + 1 < args.size():
			ipc_pipe_path = args[index + 1]

func _load_handoff() -> void:
	var text := FileAccess.get_file_as_string(handoff_path)
	var parsed = JSON.parse_string(text)
	if typeof(parsed) != TYPE_DICTIONARY:
		status_line = "Handoff JSON unreadable."
		return
	handoff = parsed
	ipc_pipe_path = str(handoff.get("ipc_pipe_path", ipc_pipe_path))
	var base_from_json := str(handoff.get("asset_base_dir", "")).strip_edges()
	if handoff.has("resume_snapshot"):
		base_from_json = str(handoff.get("resume_asset_base_dir", base_from_json)).strip_edges()
	if base_from_json != "":
		project_root = base_from_json
	else:
		project_root = handoff_path.get_base_dir().get_base_dir().get_base_dir()
	status_line = ""

func _load_unit_textures() -> void:
	unit_textures = {}
	# ── Agent tokens: 25 diverse sprites, one per roster slot via name hash ──
	var _agent_names: Array[String] = [
		"neon_blade", "longcoat_gunner", "magenta_pistol", "trench_sniper",
		"psi_doctor", "street_medic", "hooded_infiltrator", "holo_hacker",
		"blue_mohawk_scout", "ronin_duelist", "rail_sniper", "violet_fixer",
		"silver_pistol", "armored_vanguard", "chrome_medic", "heavy_breacher",
		"yellow_strike", "red_enforcer", "drone_handler", "cyber_doc",
		"twin_blade_adept", "veteran_inquisitor", "dreadlock_rifle",
		"hooded_psion", "redline_runner",
	]
	for i in range(_agent_names.size()):
		var n  := i + 1
		var key  := "agent_diverse_%02d" % n
		var hi   := "assets/units/agent_diverse_%02d_%s_512.png" % [n, _agent_names[i]]
		var lo   := "assets/units/agent_diverse_%02d_%s.png"     % [n, _agent_names[i]]
		_try_load_tex(key, hi)
		if not unit_textures.has(key):
			_try_load_tex(key, lo)
	# Role-based legacy fallbacks.
	_try_load_tex("agent_samurai", "assets/units/agent_samurai_512.png")
	if not unit_textures.has("agent_samurai"):
		_try_load_tex("agent_samurai", "assets/units/agent_samurai.png")
	_try_load_tex("agent_psi", "assets/units/agent_psi_512.png")
	if not unit_textures.has("agent_psi"):
		_try_load_tex("agent_psi", "assets/units/agent_psi.png")
	_try_load_tex("robot_combat", "assets/units/robot_combat_512.png")
	if not unit_textures.has("robot_combat"):
		_try_load_tex("robot_combat", "assets/units/robot_combat.png")

	# ── Enemy generic fallbacks ───────────────────────────────────────────────
	var base: Dictionary = {
		"enemy_grunt":     "assets/units/enemy_grunt_512.png",
		"enemy_heavy":     "assets/units/enemy_heavy_512.png",
		"enemy_elite":     "assets/units/enemy_elite_512.png",
		"enemy_commander": "assets/units/enemy_commander_512.png",
		"enemy_sniper":    "assets/units/enemy_sniper_512.png",
		"enemy_psi":       "assets/units/enemy_psi_512.png",
	}
	for key: String in base:
		_try_load_tex(key, str(base[key]))
		if not unit_textures.has(key):
			_try_load_tex(key, str(base[key]).replace("_512.png", ".png"))

	# Agent VTOL is always present in every mission regardless of enemy faction.
	_try_load_tex("vehicle_agent_vtol",
				  "assets/units/vehicle_aerial_military_01_vtol_gunship_512.png")

	var theme := str(_mission_data().get("enemy_theme", "")).to_lower().replace(" ", "_")
	if theme == "" or theme == "generic":
		return

	# Standard subtypes — themed sprites exist for all factions.
	for sub: String in ["grunt", "heavy", "elite", "commander"]:
		_try_load_tex("enemy_%s_%s" % [theme, sub],
					  "assets/units/enemy_%s_%s_512.png" % [theme, sub])
		if not unit_textures.has("enemy_%s_%s" % [theme, sub]):
			_try_load_tex("enemy_%s_%s" % [theme, sub],
						  "assets/units/enemy_%s_%s.png" % [theme, sub])

	# Sniper variant — named sprites where available, else reuse elite.
	var sniper_sprite: Dictionary = {
		"raider":       "assets/units/enemy_raider_04_scrap_sniper.png",
		"mutant":       "assets/units/enemy_mutant_02_spine_stalker.png",
		"starver":      "assets/units/enemy_starver_elite_512.png",
		"corp_37":      "assets/units/enemy_corp_37_elite_512.png",
		"corp_samurai": "assets/units/enemy_corp_samurai_elite_512.png",
	}
	if sniper_sprite.has(theme):
		_try_load_tex("enemy_%s_sniper" % theme, str(sniper_sprite[theme]))
	if not unit_textures.has("enemy_%s_sniper" % theme):
		var elite_key := "enemy_%s_elite" % theme
		if unit_textures.has(elite_key):
			unit_textures["enemy_%s_sniper" % theme] = unit_textures[elite_key]

	# Psi variant — named sprites where available, else reuse elite.
	var psi_sprite: Dictionary = {
		"mutant":       "assets/units/enemy_mutant_03_acid_psychic.png",
		"raider":       "assets/units/enemy_raider_10_dust_preacher.png",
		"starver":      "assets/units/enemy_starver_07_gasmask.png",
		"corp_37":      "assets/units/enemy_corp_37_robot_support.png",
		"corp_samurai": "assets/units/enemy_corp_samurai_robot_support.png",
	}
	if psi_sprite.has(theme):
		_try_load_tex("enemy_%s_psi" % theme, str(psi_sprite[theme]))
	if not unit_textures.has("enemy_%s_psi" % theme):
		var elite_key := "enemy_%s_elite" % theme
		if unit_textures.has(elite_key):
			unit_textures["enemy_%s_psi" % theme] = unit_textures[elite_key]

	# Faction-specific enemy ground vehicles (agent VTOL already loaded above).
	var vehicle_map: Dictionary = preload("res://scripts/encounter_generator.gd").FACTION_GROUND_VEHICLE_ART
	for vk: String in vehicle_map:
		_try_load_tex(vk, "assets/units/%s_512.png" % vehicle_map[vk])

func _asset_path(rel: String) -> String:
	if rel.begins_with("/") or (rel.length() > 1 and rel[1] == ":"):
		return rel
	if project_root == "":
		return rel
	return project_root.path_join(rel)

func _load_tex(path: String) -> Texture2D:
	var full := _asset_path(path)
	if not FileAccess.file_exists(full):
		return null
	return preload("res://scripts/runtime_texture_cache.gd").load_texture(full)

func _try_load_tex(key: String, path: String) -> void:
	var highres := path.get_basename() + "_512.png"
	var tex := _load_tex(highres) if visual_mode and FileAccess.file_exists(_asset_path(highres)) else _load_tex(path)
	if tex != null:
		unit_textures[key] = tex
		_visual_asset_keys[key] = path.get_file().get_basename().trim_suffix("_512")

func _unit_texture_key(unit: Dictionary, is_enemy: bool) -> String:
	if visual_mode:
		var vehicle_key := str(unit.get("vehicle_key", ""))
		if not vehicle_key.is_empty():
			var vehicle_art := str(unit.get("visual_asset", ""))
			if vehicle_art.begins_with("vehicle_terrestrial_") and vehicle_art.is_valid_identifier():
				if not unit_textures.has(vehicle_art):
					_try_load_tex(vehicle_art, "assets/units/%s_512.png" % vehicle_art)
				if unit_textures.has(vehicle_art):
					return vehicle_art
			if unit_textures.has(vehicle_key):
				return vehicle_key
		var explicit_art := str(unit.get("visual_asset", ""))
		if explicit_art.is_valid_identifier():
			if not unit_textures.has(explicit_art):
				_try_load_tex(explicit_art, "assets/units/%s.png" % explicit_art)
			if unit_textures.has(explicit_art):
				return explicit_art
		if not is_enemy and str(unit.get("role", "")) in ["power_armor","heavy_armor"]:
			var is_heavy := str(unit.get("asset_type", unit.get("role", ""))) == "heavy_armor"
			var suit_key := "power_armor_heavy" if is_heavy else "power_armor"
			if not unit_textures.has(suit_key):
				_try_load_tex(suit_key, "assets/units/%s.png" % suit_key)
			if unit_textures.has(suit_key):
				return suit_key
			var armor_key := "visual_power_armor"
			if not unit_textures.has(armor_key): _try_load_tex(armor_key,"assets/units/enemy_corp_37_power_armor_grunt.png")
			if unit_textures.has(armor_key): return armor_key
	if not is_enemy:
		var role := str(unit.get("role", "samurai")).to_lower()
		if role == "robot":
			if str(unit.get("asset_type", "")) == "support_robot":
				if not unit_textures.has("robot_support"):
					_try_load_tex("robot_support", "assets/units/robot_support.png")
				if unit_textures.has("robot_support"):
					return "robot_support"
			if unit_textures.has("robot_combat"):
				return "robot_combat"
		# Deterministic token: same agent name always maps to the same sprite.
		var agent_name := str(unit.get("name", "")).strip_edges()
		if agent_name != "":
			var idx := (agent_name.hash() & 0x7FFFFFFF) % 25 + 1
			var key := "agent_diverse_%02d" % idx
			if unit_textures.has(key):
				return key
		# Fallback: role-based sprite.
		for candidate: String in ["agent_%s" % role, "agent_psi", "agent_samurai"]:
			if unit_textures.has(candidate):
				return candidate
		return "agent_samurai"
	var theme := str(unit.get("enemy_theme", "")).to_lower().replace(" ", "_")
	var sub   := str(unit.get("enemy_subtype", "grunt")).to_lower()
	# Themed key first (covers all subtypes including sniper/psi loaded above).
	if theme != "" and theme != "generic":
		var themed := "enemy_%s_%s" % [theme, sub]
		if unit_textures.has(themed):
			return themed
	# Generic fallback (enemy_grunt / enemy_heavy / enemy_elite /
	# enemy_commander / enemy_sniper / enemy_psi).
	var generic := "enemy_%s" % sub
	if unit_textures.has(generic):
		return generic
	return "enemy_grunt"

func _load_map_and_portraits() -> void:
	var map_path := str(_map_data().get("path", ""))
	if map_path != "":
		map_texture = _load_tex(map_path)
	portrait_textures = {}
	for group_name: String in ["squad","support_assets"]:
		var entries: Variant = handoff.get(group_name,[])
		if entries is not Array: continue
		for entry: Variant in entries:
			if entry is not Dictionary: continue
			var data: Dictionary = entry
			var agent_name := str(data.get("name",""))
			if agent_name.is_empty(): continue
			var tex := _load_tex(str(data.get("portrait_path","")))
			var role := str(data.get("role",data.get("asset_type","agent"))).to_lower()
			if tex == null:
				var fallback := "assets/ui/portraits/agent_%02d.png" % ((agent_name.hash() & 0x7fffffff)%124+1)
				if "robot" in role: fallback = "assets/ui/portraits/robot_combat.png"
				elif "armor" in role: fallback = "assets/ui/portraits/power_armor_01.png"
				tex = _load_tex(fallback)
			if tex == null: tex = _load_tex("assets/ui/portraits/agent_01.png")
			if tex != null: portrait_textures[agent_name] = tex

# ─── Layout helper (kept for handoff scene) ──────────────────────────────────

func _layout_combat_hud() -> void:
	battlefield_rect = Rect2(
		LEFT_MARGIN, TOP_BAR_H + 8.0,
		maxf(300.0, size.x - RIGHT_PANEL_W - LEFT_MARGIN - 10.0),
		maxf(200.0, size.y - TOP_BAR_H - STRIP_H - 20.0))

# ─── Draw entry ───────────────────────────────────────────────────────────────

func _draw() -> void:
	if battle_started:
		return   # components handle all remaining drawing
	_draw_panel(Rect2(42, 36, size.x - 84, size.y - 72))
	_draw_handoff_scene()
	_draw_text(status_line, Vector2(74, size.y - 74), 15, NEON)

func _draw_panel(rect: Rect2) -> void:
	draw_rect(rect, PANEL, true)
	draw_rect(rect, NEON, false, 2.0)

# ─── Handoff scene ────────────────────────────────────────────────────────────

func _draw_handoff_scene() -> void:
	var mission  := _mission_data()
	var campaign := _campaign_data()
	var map_data := _map_data()
	_draw_text("CYBERCITY 2085 // TACTICAL DEPLOYMENT", Vector2(72, 82), 26, NEON)
	_draw_text(str(mission.get("title", "TACTICAL INSERTION")).to_upper(), Vector2(72, 126), 34, TEXT)
	_draw_text("%s • Risk %s • %s" % [
			mission.get("target_faction", "Unknown"), mission.get("risk_level", "?"),
			map_data.get("label", "unmapped site")], Vector2(74, 166), 18, WARN)
	_draw_text(str(mission.get("objective_text", "Complete the objective.")),
			   Vector2(74, 208), 20, TEXT)
	_draw_text("Campaign: %s / %s" % [
			campaign.get("corp_name", "AEGIS"), campaign.get("city_name", "Neo-Chrome City")],
			   Vector2(74, 246), 16, TEXT)
	_draw_squad(Vector2(74, 308))
	_draw_actions_preview(Vector2(size.x - 410, 308))
	_draw_deploy_prompt()

func _draw_deploy_prompt() -> void:
	var rect := Rect2(72, size.y - 166, 260, 44)
	deploy_rect = rect
	draw_rect(rect, Color(0.04, 0.22, 0.17, 0.95), true)
	draw_rect(rect, NEON, false, 1.5)
	_draw_text("DEPLOY  [Enter]", rect.position + Vector2(16, 28), 16, TEXT)
	_draw_text("Click to begin combat.", Vector2(74, size.y - 116), 14, WARN)

func _draw_squad(origin: Vector2) -> void:
	_draw_text("DEPLOYED AGENTS", origin, 20, NEON)
	var squad: Array = handoff.get("squad", [])
	if squad.is_empty():
		_draw_text("No agents assigned.", origin + Vector2(0, 38), 16, WARN)
		return
	for index in range(mini(squad.size(), 6)):
		var agent: Dictionary = squad[index]
		var y: float = origin.y + 42 + index * 48
		_draw_text("%s  [%s]  HP %s/%s  Stress %s" % [
				agent.get("name", "Agent"), agent.get("role", "unit"),
				agent.get("hp", 0), agent.get("max_hp", 0), agent.get("stress", 0)],
				Vector2(origin.x, y), 17, TEXT)

func _draw_actions_preview(origin: Vector2) -> void:
	_draw_text("TACTICAL DECK", origin, 20, NEON)
	for index in range(ACTIONS.size()):
		var rect := Rect2(origin.x, origin.y + 36 + index * 38, 260, 28)
		draw_rect(rect, Color(0.03, 0.08, 0.08, 0.6), true)
		draw_rect(rect, Color(0.25, 0.7, 0.62, 0.5), false, 1.0)
		_draw_text(ACTIONS[index], rect.position + Vector2(10, 19), 13, TEXT)

# ─── Input ────────────────────────────────────────────────────────────────────

func _gui_input(event: InputEvent) -> void:
	if battle_ended:return
	if event is InputEventKey and event.pressed and not event.echo:
		var ke := event as InputEventKey
		match ke.keycode:
			KEY_ESCAPE:
				# Escape dismisses overlays; only mission results may leave combat.
				_cancel_tactical_confirmation()
				show_combat_log = false
				if is_instance_valid(_hud):
					if "settings_open" in _hud:_hud.settings_open = false
					_hud.show_log = false
					_hud.queue_redraw()
				accept_event()
			KEY_TAB:
				if battle_started and turn_side == "player":
					_cycle_active_unit()
				accept_event()
			KEY_HOME:
				_frame_squad()
				accept_event()
			KEY_Q, KEY_E:
				if visual_mode and _battlefield.has_environment_model():
					_pending_camera_rotation = posmod(_pending_camera_rotation + (-1 if ke.keycode == KEY_Q else 1), 4)
					_apply_pending_camera_rotation()
					accept_event()
			KEY_F11:
				if visual_mode and not _battlefield.has_environment_model():
					_battlefield.top_down = not _battlefield.top_down
					_battlefield.resize(size*4.0)
					_resize_tokens()
					_build_visual_obstacles()
					_sync_display()
					_frame_squad()
				accept_event()
			KEY_F10:
				environment_depth_enabled = not environment_depth_enabled
				_build_visual_obstacles()
				_update_visual_context()
				accept_event()
			KEY_F9:
				_toggle_visual_interface()
				accept_event()
			KEY_L:
				show_combat_log = not show_combat_log
				if _hud != null:
					_hud.show_log = show_combat_log
					_hud.queue_redraw()
				queue_redraw()
				accept_event()
			KEY_T:
				if battle_started and turn_side == "player":
					_execute_action("END TURN")
				accept_event()
			KEY_R:
				if battle_started and turn_side == "player":
					_execute_action("RETREAT")
				accept_event()
			KEY_ENTER, KEY_KP_ENTER:
				_confirm_tactical_action("ENTER")
				accept_event()

	if event is InputEventMouseButton and event.pressed \
			and event.button_index == MOUSE_BUTTON_LEFT:
		var me    := event as InputEventMouseButton
		var point := me.position
		if not battle_started:
			if deploy_rect.has_point(point):
				_start_combat("DEPLOY")
				accept_event()

# ─── Camera zoom / pan ───────────────────────────────────────────────────────
# _input() runs before _unhandled_input() on all nodes, so consuming a
# LEFT-UP here prevents battlefield / token _unhandled_input() from treating
# a drag-release as a cell/unit click.

func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion or event is InputEventMouseButton:
		_clear_gamepad_cursor()
		if _hud != null and _hud.gamepad_hints:
			_hud.close_gamepad_actions()
			_hud.gamepad_hints = false
			_hud.queue_redraw()
	if not battle_started or battle_ended or _camera == null: return
	if event is InputEventMouseButton:
		var mbe := event as InputEventMouseButton
		match mbe.button_index:
			MOUSE_BUTTON_WHEEL_UP:
				if mbe.pressed:
					_zoom_at(mbe.position, 1.12)
					get_viewport().set_input_as_handled()
			MOUSE_BUTTON_WHEEL_DOWN:
				if mbe.pressed:
					_zoom_at(mbe.position, 1.0 / 1.12)
					get_viewport().set_input_as_handled()
			MOUSE_BUTTON_LEFT:
				if mbe.pressed:
					_pressed_map_unit = null
					if _hud.has_method("blocks_map_input") and _hud.blocks_map_input(mbe.position):
						_pan_active = false
						_drag_started = false
						return
					var picked: Node2D = _pick_map_unit(mbe.position)
					if picked != null:
						_pressed_map_unit = picked
						_pan_start_screen = mbe.position
						_pan_active = false
						_drag_started = false
						get_viewport().set_input_as_handled()
						return
					_pan_active   = true
					_drag_started = false
					_pan_start_screen = mbe.position
					_pan_start_cam    = _camera.position
					# Don't consume — could still be a plain click.
				else:
					if is_instance_valid(_pressed_map_unit):
						var picked := _pressed_map_unit
						_pressed_map_unit = null
						if mbe.position.distance_to(_pan_start_screen) <= _DRAG_THRESHOLD*1.5:
							_on_unit_clicked(int(picked.get("unit_id")),bool(picked.get("is_enemy")))
						get_viewport().set_input_as_handled()
						return
					if _drag_started:
						# Was a drag; consume release so children don't fire a click.
						_battlefield.pan_lock = false
						get_viewport().set_input_as_handled()
					_pan_active   = false
					_drag_started = false
	elif event is InputEventMouseMotion and _pan_active:
		var mme  := event as InputEventMouseMotion
		var dist := (mme.position - _pan_start_screen).length()
		if _drag_started or dist > _DRAG_THRESHOLD:
			if not _drag_started:
				_drag_started = true
				_battlefield.pan_lock = true
				if _action_type(selected_action) == "FIRE_AOE":
					_visual_cell_hovered(Vector2i(-1, -1))
			var delta := (mme.position - _pan_start_screen) / _camera.zoom.x
			_camera.position = _pan_start_cam - delta
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and _action_type(selected_action) == "FIRE_AOE":
		_preview_area_at_pointer(event.position)

func _zoom_at(cursor_screen: Vector2, factor: float) -> void:
	var old_zoom := _camera.zoom.x
	var new_zoom := maxf(old_zoom * factor, _ZOOM_MIN)
	# Camera2D stores the zoom in a Vector2 (single precision).
	if not (Vector2.ONE * new_zoom).is_finite():
		return
	if is_equal_approx(new_zoom, old_zoom): return
	var vp_center   := size * 0.5
	# World point that must stay under the cursor before and after the zoom.
	var world_under := _camera.position + (cursor_screen - vp_center) / old_zoom
	_camera.zoom     = Vector2(new_zoom, new_zoom)
	_camera.position = world_under - (cursor_screen - vp_center) / new_zoom
	_refresh_native_camera_resolution()

func _refresh_native_camera_resolution() -> void:
	if visual_mode and _battlefield.has_environment_model():
		_camera.force_update_scroll()
		_battlefield._update_environment_resolution()

# ─── Signal handlers from CombatSignals ──────────────────────────────────────

func _on_action_pressed(action: String) -> void:
	_execute_action(action)

func _on_cell_clicked(cell: Vector2i, require_exact_target: bool = false) -> void:
	if not battle_started or battle_ended or turn_side != "player":
		return
	if _cancel_tactical_confirmation():
		return

	var atype := _action_type(selected_action)
	var attack_selected := atype in ["FIRE", "MELEE", "PSI", "FIRE_AOE"]
	var visible_target := _enemy_at_cell(cell) if attack_selected else -1

	# Objective interaction: clicking the objective cell when the active player
	# is within interact_range and has AP triggers the mission-specific action.
	# A visible hostile or an explicitly aimed blast takes priority over the marker.
	if not objective.is_empty() and objective.get("needs_marker", false) \
			and objective.get("interactive", true) and not objective_completed and visible_target < 0 \
			and atype not in ["ALLY_AID", "FIRE_AOE"]:
		var obj_cell := objective["cell"] as Vector2i
		if cell == obj_cell:
			var active := _current_active_player()
			if not active.is_empty() and int(active.get("ap", 0)) > 0:
				var apos := _cell_position(active)
				var dist := absi(cell.x - apos.x) + absi(cell.y - apos.y)
				if dist <= int(objective.get("interact_range", 1)):
					_interact_with_objective()
					return

	for index in range(player_units.size()):
		if int(player_units[index].get("hp",0)) > 0 and _cell_position(player_units[index]) == cell:
			_on_unit_clicked(index,false)
			return

	if atype == "MOVE":
		_move_active_unit_to(cell)
	elif atype in ["FIRE", "MELEE", "PSI"]:
		var ti := visible_target
		if ti >= 0:
			selected_target_index = ti
			_attack_enemy(ti, selected_action)
		elif not require_exact_target:
			_resolve_selected_attack()
		else:
			status_line = "No live target on this cell."
			_sync_display()
	elif atype == "FIRE_AOE":
		_apply_missile_salvo(cell)
	elif atype == "PSI_HEAL":
		_apply_psi_focus()
	elif atype == "HEAL":
		_apply_medical_utility(selected_action)
	elif atype in ["DEFEND", "OVERWATCH"]:
		_execute_action(selected_action)

func _on_unit_clicked(unit_id: int, is_enemy: bool) -> void:
	_clear_squad_cutaway()
	if battle_started and not battle_ended and turn_side == "enemy" and not is_enemy:
		if unit_id >= 0 and unit_id < player_units.size() and int(player_units[unit_id].get("hp",0)) > 0:
			_queued_player_index = unit_id
			status_line = "%s will act when the player turn resumes." % str(player_units[unit_id].get("name","Agent"))
			_sync_display()
		return
	if not battle_started or battle_ended or turn_side != "player":
		return
	if _cancel_tactical_confirmation():
		return
	if unit_id >= 1000:
		return   # vehicle token — decorative, not a combat target
	if is_enemy:
		var atype := _action_type(selected_action)
		if atype in ["FIRE", "MELEE", "PSI"]:
			selected_target_index = unit_id
			_attack_enemy(unit_id, selected_action)
		elif atype == "FIRE_AOE":
			if unit_id >= 0 and unit_id < enemy_units.size():
				_apply_missile_salvo(_cell_position(enemy_units[unit_id]))
	else:
		if _action_type(selected_action) == "ALLY_AID":
			_apply_first_aid(unit_id)
		elif unit_id >= 0 and unit_id < player_units.size() \
				and int(player_units[unit_id].get("hp", 0)) > 0:
			_activate_player_from_portrait(unit_id)

func _interact_with_objective() -> void:
	var active := _current_active_player()
	if active.is_empty(): return
	var ap := int(active.get("ap", 0))
	if ap <= 0: return
	if not _objective_interaction_available():
		status_line = "Charge armed. Survive the counterpush." if objective.has("hold_until_turn") \
			else "Objective in progress. Continue next squad turn."
		_sync_display()
		return

	var label      := str(objective.get("label",           "Interact"))
	var needed     := int(objective.get("progress_needed", 1))
	var action_key := str(objective.get("action_key",      ""))
	var guarded := _objective_under_guard(active)
	var can_detour := _objective_can_detour()
	if guarded and not can_detour:
		status_line = "%s is contested. Clear nearby hostiles first." % label
		_sync_display()
		return

	# Spend 1 AP per interaction tick.
	_spend_player_ap(active, 1)
	active["objective_contribution"] = int(active.get("objective_contribution", 0)) + 1
	player_units[active_player_index] = active
	objective_progress += 1
	var branch_note := ""
	if can_detour and guarded:
		needed += 1
		objective["progress_needed"] = needed
		_move_objective_marker(objective["field_proxy_cell"], "Establish Field Proxy")
		branch_note = "Main access blocked. Reach the field proxy."
	elif objective_progress == 2 and label == "Establish Field Proxy":
		objective["label"] = "Complete Download"
		branch_note = "Field proxy established. Complete the download next squad turn."
	elif objective_progress == 1 and objective.get("type") in ["data_theft", "data_with_detour"]:
		objective["label"] = "Complete Download"
		branch_note = "Download started. Return to the terminal next squad turn."
	if objective.get("once_per_turn", false):
		objective["last_interaction_turn"] = turn_number
	CombatSignals.audio_event.emit("terminal" if action_key in ["HACK", "SABOTAGE", "RETRIEVE", "PLANT", "SEARCH", "REPAIR", "ACTIVATE"] else "door_open")

	if objective_progress >= needed:
		var hold_turns := int(objective.get("hold_turns_after_interaction", 0))
		if hold_turns > 0:
			objective["hold_until_turn"] = turn_number + hold_turns
			status_line = "Charge armed. Survive the counterpush."
			_log_event(status_line)
			_sync_display()
			return
		objective_completed = true
		var line := "%s: %s — OBJECTIVE COMPLETE!" % [
				str(active.get("name", "Agent")), label]
		status_line = line
		_log_event(line)
		_sync_display()
		_complete_mission()
	else:
		var exit_cell: Array = objective.get("extraction_cell", [])
		if exit_cell.size() == 2:
			_move_objective_marker(exit_cell, "Reach Extraction")
		var phase_cells: Array = objective.get("phase_cells", [])
		var phase_labels: Array = objective.get("phase_labels", [])
		if objective_progress <= phase_cells.size() and objective_progress < phase_labels.size():
			var next_label := str(phase_labels[objective_progress])
			_move_objective_marker(phase_cells[objective_progress - 1], next_label)
			branch_note = "Next marker: %s. Continue next squad turn." % next_label
		var line := "%s: %s (%d/%d)" % [
				str(active.get("name", "Agent")), label,
				objective_progress, int(objective.get("progress_needed", needed))]
		status_line = line
		if not branch_note.is_empty():
			status_line += " " + branch_note
		elif objective.get("once_per_turn", false):
			status_line += " Continue next squad turn."
		if exit_cell.size() == 2:
			status_line += " Move to the extraction marker."
		_log_event(line)
		if not branch_note.is_empty():
			_log_event(branch_note)
		_sync_display()

func _objective_can_detour() -> bool:
	return objective_progress == 0 and objective.has("field_proxy_cell")

func _objective_under_guard(actor: Dictionary) -> bool:
	var marker: Vector2i = objective["cell"]
	for enemy in enemy_units:
		var offset := _cell_position(enemy) - marker
		if absi(offset.x) + absi(offset.y) <= 1 and _unit_can_see(actor, enemy):
			return true
	return false

func _move_objective_marker(cell: Array, label: String) -> void:
	var destination := Vector2i(int(cell[0]), int(cell[1]))
	objective["cell"] = destination
	objective["label"] = label
	_battlefield.objective_cell = destination

func _cycle_active_unit() -> void:
	var count := player_units.size()
	if count == 0: return
	var start := active_player_index
	for offset in range(1, count + 1):
		var idx := (start + offset) % count
		if int(player_units[idx].get("hp", 0)) > 0:
			active_player_index = idx
			status_line = "Active: %s" % str(player_units[idx].get("name", "Agent"))
			_refresh_initiative()
			_sync_display()
			return

func _auto_advance_unit(action_feedback := "") -> void:
	# Find the next living unit that still has AP; called after AP-spending actions.
	var count := player_units.size()
	for offset in range(1, count + 1):
		var next := (active_player_index + offset) % count
		if int(player_units[next].get("hp", 0)) > 0 \
				and int(player_units[next].get("ap", 0)) > 0:
			active_player_index = next
			selected_action     = "MOVE"
			status_line = action_feedback if not action_feedback.is_empty() else (
				"%s — ready." % str(player_units[next].get("name", "Agent")).split(" ")[0])
			_refresh_initiative()
			_sync_display()
			return
	# All living units have spent their AP — end the player turn automatically.
	_end_player_turn(action_feedback)

# ─── Combat flow ──────────────────────────────────────────────────────────────

func _seed_combat_state() -> void:
	player_units        = _build_player_units()
	cover_nodes         = _build_cover_nodes()
	var enc             := _ENCScript.new()
	var enc_result      := enc.generate(handoff, GRID_COLS, GRID_ROWS)
	enemy_units         = enc_result["enemy_units"] as Array[Dictionary]
	initial_enemy_count=enemy_units.size()
	objective           = enc_result["objective"]   as Dictionary
	# Extract decorative vehicle tokens (giant vehicles are already in enemy_units).
	vehicle_units = _decorative_vehicles(enc_result.get("vehicles", {}) as Dictionary)
	objective_progress  = 0
	objective_completed = false
	combat_log          = []
	selected_action     = "MOVE"
	pending_end_turn_confirmation = false
	pending_retreat_confirmation = false
	show_combat_log     = false
	turn_side           = "player"
	turn_number         = 1
	active_player_index   = 0
	var upgrades: Array = handoff.get("combat_ui", {}).get("deployment_upgrades", [])
	if "vector_engines" in upgrades:
		for index in range(player_units.size()):
			var candidate := player_units[index]
			var current := player_units[active_player_index]
			if int(candidate.get("hp", 0)) > 0 and (int(current.get("hp", 0)) <= 0 or _compare_unit_initiative(candidate, current)):
				active_player_index = index
	selected_target_index = 0
	enemy_turn_timer    = 0.0
	_enemy_handoff_pending = false
	_enemy_feedback_until = 0.0
	elapsed_time        = 0.0
	battle_started      = false
	overwatch_indices   = []
	defend_indices      = []
	_player_visible_cells = {}
	_explored_cells = {}
	deploy_rect         = Rect2()
	_refresh_initiative()
	if enemy_units.size() > 0:
		combat_log.append("Hostile presence suspected. Advance to establish contact.")
	combat_log.append("Press Enter or click DEPLOY to begin.")

func _overview_zoom() -> float:
	if visual_mode and _battlefield.top_down:
		return clampf(minf(size.x*.94/_battlefield.source_rect.size.x,size.y*.72/_battlefield.source_rect.size.y),_ZOOM_MIN,_AUTO_FRAME_MAX)
	var tile_width := maxf(1.0,_battlefield.iso_tw*2.0) if _battlefield != null else 280.0
	var target := 200.0*clampf(size.y/941.0,.75,1.7) if visual_mode else _REFERENCE_TILE_WIDTH
	return clampf(target/tile_width,_ZOOM_MIN,_AUTO_FRAME_MAX)

func _native_zoom_for_tile_width(width: float) -> float:
	var corners := _battlefield._iso_corners(Vector2i.ZERO) as PackedVector2Array
	var bounds := Rect2(corners[0], Vector2.ZERO)
	for corner in corners:
		bounds = bounds.expand(corner)
	return clampf(width / maxf(1.0, bounds.size.x), _ZOOM_MIN, _AUTO_FRAME_MAX)


func _close_zoom() -> float:
	if visual_mode and _battlefield.has_environment_model():
		return _native_zoom_for_tile_width(_NATIVE_3D_CLOSE_TILE_WIDTH)
	return minf(_AUTO_FRAME_MAX,_overview_zoom()*(3.0 if _battlefield.top_down else 1.65)) if visual_mode else _overview_zoom()

func _clear_squad_cutaway() -> void:
	if is_instance_valid(_battlefield) and "show_squad_cutaway" in _battlefield:
		_battlefield.show_squad_cutaway = false

func _frame_squad(native_zoom_fraction := 0.0) -> void:
	if _camera==null or player_units.is_empty():return
	var bounds:=Rect2(_battlefield.cell_to_world(_cell_position(player_units[0])),Vector2.ZERO)
	for unit: Dictionary in player_units:
		if int(unit.get("hp",0))>0:bounds=bounds.expand(_battlefield.cell_to_world(_cell_position(unit)))
	if visual_mode and _battlefield.has_environment_model():
		_battlefield.show_squad_cutaway = true
		var zoom := _native_zoom_for_tile_width(_NATIVE_3D_START_TILE_WIDTH)
		if native_zoom_fraction > 0.0:
			zoom = maxf(native_zoom_fraction * _close_zoom(), _ZOOM_MIN)
		_camera.zoom = Vector2.ONE * zoom
		_camera.position = bounds.get_center() + Vector2(0, size.y * .07 / _camera.zoom.y)
		_refresh_native_camera_resolution()
		return
	var reading:=_overview_zoom()
	if visual_mode and _battlefield.top_down:
		var body: float=_battlefield.source_rect.size.x*_battlefield.human_height_ratio
		var cinematic: float=96.0*clampf(size.y/1080.0,.75,1.6)/maxf(1,body)
		var margin: float=body*2.0
		var fit: float=minf(size.x*.72/maxf(1,bounds.size.x+margin),size.y*.58/maxf(1,bounds.size.y+margin))
		_camera.zoom=Vector2.ONE*clampf(minf(maxf(reading,cinematic),fit),reading,_close_zoom())
		_camera.position=bounds.get_center()+Vector2(0,size.y*.09/_camera.zoom.y)
		return
	var available:=Vector2(size.x*.70,size.y*.55)
	var margin: float=_battlefield.iso_tw*3.0
	var fit:=minf(available.x/maxf(1,bounds.size.x+margin),available.y/maxf(1,bounds.size.y+margin))
	_camera.zoom=Vector2.ONE*clampf(minf(reading,fit),_ZOOM_MIN,_close_zoom())
	# Offset toward the usable viewport above the portrait/action HUD.
	_camera.position=bounds.get_center()+Vector2(0,size.y*.07/_camera.zoom.y)

func _start_combat(source: String) -> void:
	if battle_started or not _recovery_error.is_empty(): return
	var resume: Dictionary = {}
	if handoff.has("resume_snapshot"):
		if handoff.resume_snapshot is Dictionary:
			resume = handoff.resume_snapshot
			_recovery_error = preload("res://scripts/tactical_checkpoint.gd").validate(resume, self)
		else: _recovery_error = "Invalid tactical snapshot"
		if not _recovery_error.is_empty():
			status_line = _recovery_error
			preload("res://scripts/session_mailbox.gd").status(handoff.get("session", {}), "error", false, _recovery_error)
			queue_redraw()
			return
		preload("res://scripts/tactical_checkpoint.gd").restore(resume, self)
	battle_started = true

	# Configure child components
	_layout_combat_hud()
	# Pass 2× the viewport size so the battlefield grid is twice as large.
	# Camera2D starts at zoom=0.5 (fit-to-screen) and can zoom in/out.
	var obj_cell := objective.get("cell", Vector2i(GRID_COLS / 2, GRID_ROWS / 2)) as Vector2i
	_battlefield.configure(size * 4.0, map_texture, cover_nodes, obj_cell, objective)
	if resume.is_empty():
		var layout := preload("res://scripts/map_wall_layout.gd")
		layout.place_encounter(player_units, enemy_units, objective, _battlefield)
		layout.place_decorative_vehicles(vehicle_units, player_units, enemy_units, objective, _battlefield)
	else:
		preload("res://scripts/tactical_checkpoint.gd").restore_orientation(resume, self)

	_hud_layer.visible = true
	# Force HUD to fill the viewport — Controls inside a CanvasLayer don't
	# have their anchors resolved before _ready() returns, so size may be wrong.
	_fit_hud_viewport()
	_hud.update_state(player_units, _visible_enemy_units_for_hud(), initiative_entries,
					  active_player_index, selected_action,
					  turn_side, turn_number, combat_log,
					  portrait_textures, status_line)

	_add_recovery_wreck()
	_spawn_all_tokens()
	_build_visual_obstacles()
	_sync_display()

	_frame_squad()
	if not resume.is_empty():
		preload("res://scripts/tactical_checkpoint.gd").restore_camera(resume, self)
		status_line = "Combat resumed — turn %d" % turn_number
		if turn_side == "player" and pending_retreat_confirmation:
			status_line = RETREAT_PROMPT
		elif turn_side == "player" and pending_end_turn_confirmation:
			status_line = END_TURN_PROMPT
		_sync_display()
		_banner.show_banner(turn_side, turn_number)
		print("TACTICAL COMBAT UI RESUMED")
		return

	_banner.show_banner("player", turn_number)
	CombatSignals.turn_changed.emit("player", turn_number)
	CombatSignals.audio_event.emit("turn_player")

	status_line = "TACTICAL COMBAT UI READY"
	var solid_count := 0
	for node: Dictionary in cover_nodes:
		if bool(node.get("solid", false)):
			solid_count += 1
	if visual_mode: status_line = "Squad deployed — choose an action."
	_log_event("Tactical insertion live.")
	_sync_display()
	print("TACTICAL COMBAT UI READY")
	print("grid / timeline / action bar / unit panel / log")
	queue_redraw()
	var args := OS.get_cmdline_user_args()
	var review := "--review-arrival" in args
	var interactive := "--handoff" in args or handoff.has("session")
	if review or (interactive and DisplayServer.get_name() != "headless"):
		var arrival := preload("res://scripts/studio_arrival.gd").new()
		if not arrival.begin(self):
			arrival.free()

func _execute_action(action_name: String) -> void:
	if not battle_started or turn_side != "player": return
	_clear_squad_cutaway()
	if action_name == "RETREAT":
		if pending_retreat_confirmation:
			pending_retreat_confirmation = false
			_log_event("Command orders a tactical retreat.")
			_end_combat("retreat")
			return
		pending_retreat_confirmation = true
		pending_end_turn_confirmation = false
		status_line = RETREAT_PROMPT
		_log_event("Retreat: confirmation required.")
		_sync_display()
		return
	if action_name == "END TURN":
		if pending_end_turn_confirmation:
			_end_player_turn()
			return
		pending_end_turn_confirmation = true
		status_line = END_TURN_PROMPT
		_log_event("End turn: confirm required.")
		_sync_display()
		return
	if action_name == "NEXT":
		# Manual cycle — select the next alive unit regardless of remaining AP.
		_cycle_active_unit()
		return
	var atype := _action_type(action_name)
	if atype == "SYSTEM":
		return
	if atype == "OVERWATCH":
		if active_player_index in overwatch_indices:
			overwatch_indices.erase(active_player_index)
			_log_event("%s leaves overwatch." % _active_unit_name())
		else:
			var watcher := _current_active_player()
			var cost := _action_ap_cost("Overwatch")
			if int(watcher.get("hp", 0)) <= 0 or _overwatch_weapon(watcher).is_empty() \
					or int(watcher.get("ap", 0)) < cost:
				status_line = "Overwatch requires a ranged weapon and 1 AP."
				_sync_display()
				return
			_spend_player_ap(watcher, cost)
			overwatch_indices.append(active_player_index)
			_log_event("%s enters overwatch." % _active_unit_name())
		status_line = "Overwatch toggled."
		_sync_display()
		return
	if atype == "DEFEND":
		var unit := _current_active_player()
		if int(unit.get("hp", 0)) <= 0:
			return
		if active_player_index in defend_indices:
			defend_indices.erase(active_player_index)
			unit["defense"] = maxi(0, int(unit.get("defense", 4)) - GUARD_DEFENSE_BONUS)
			status_line = "%s drops guard." % _active_unit_name()
		else:
			var cost := _action_ap_cost("Defend")
			if int(unit.get("ap", 0)) < cost:
				status_line = "Defend requires %d AP." % cost
				_sync_display()
				return
			_spend_player_ap(unit, cost)
			defend_indices.append(active_player_index)
			unit["defense"] = int(unit.get("defense", 4)) + GUARD_DEFENSE_BONUS
			status_line = "%s braces: DEF +%d." % [_active_unit_name(), GUARD_DEFENSE_BONUS]
			CombatSignals.audio_event.emit("shield")
		_log_event(status_line)
		_sync_display()
		return
	if atype == "PSI_HEAL":
		_apply_psi_focus()
		return
	if atype == "HEAL":
		_apply_medical_utility(action_name)
		return
	selected_action = action_name
	pending_end_turn_confirmation = false
	pending_retreat_confirmation = false
	status_line = "%s: select a target in range." % action_name if atype in ["FIRE","MELEE","PSI","FIRE_AOE","ALLY_AID"] else "%s selected." % action_name
	if atype == "ALLY_AID":
		status_line = "First Aid: select an injured or bleeding ally within one tile."
	_sync_display()

func _apply_psi_pulse() -> void:
	for i in range(player_units.size()):
		var u := player_units[i] as Dictionary
		u["stress"] = maxi(0, int(u.get("stress", 0)) - 14)
		player_units[i] = u
	_log_event("Psi pulse: squad stress reduced.")
	status_line = "Psi pulse deployed."
	CombatSignals.audio_event.emit("psi")
	_sync_display()

func _apply_psi_focus() -> void:
	var active := _current_active_player()
	if int(active.get("hp", 0)) <= 0 or "Psi Focus" not in active.get("available_actions", []):
		return
	var cost := _action_ap_cost("Psi Focus")
	if int(active.get("ap", 0)) < cost:
		status_line = "No AP remaining."
		_sync_display()
		return
	var affected := _psi_focus_relief()
	if affected.is_empty():
		status_line = "No active allies need stress relief."
		_sync_display()
		return
	var relieved := 0
	var recovered_ap: int = _psi_focus_ap_recovery(affected).values().reduce(
		func(total: int, amount: int) -> int: return total + amount, 0)
	for index: int in affected:
		player_units[index]["stress"] -= affected[index]
		relieved += int(affected[index])
	_spend_player_ap(active, cost)
	player_units[active_player_index] = active
	_visual_psi_focus(affected)
	var recipients := "1 squad member" if affected.size() == 1 else "%d squad members" % affected.size()
	var line := "%s: Psi Focus relieved %d stress from %s." % [_active_unit_name(), relieved, recipients]
	if recovered_ap > 0:
		line += " Up to +%d AP next turn." % recovered_ap
	_log_event(line)
	status_line = line
	CombatSignals.audio_event.emit("psi")
	_sync_display()
	if int(active.get("ap", 0)) == 0:
		_auto_advance_unit(line)

func _psi_focus_relief() -> Dictionary:
	var limit := int(_ACTION_DEFS["Psi Focus"]["stress_relief"])
	var affected := {}
	for index in player_units.size():
		var unit := player_units[index]
		var reduction := mini(limit, int(unit.get("stress", 0)))
		if int(unit.get("hp", 0)) > 0 and reduction > 0:
			affected[index] = reduction
	return affected

func _psi_focus_ap_recovery(affected: Dictionary) -> Dictionary:
	var recovered := {}
	for index: int in affected:
		var ally := player_units[index]
		var current := _player_turn_ap(ally)
		var projected := _player_turn_ap(ally, int(ally.get("stress", 0)) - int(affected[index]))
		if projected > current:
			recovered[index] = projected - current
	return recovered

func _apply_first_aid(target_index: int) -> void:
	var actor := _current_active_player()
	if int(actor.get("hp", 0)) <= 0 or "First Aid" not in actor.get("available_actions", []):
		return
	if target_index < 0 or target_index >= player_units.size():
		return
	var patient := player_units[target_index]
	var cost := _action_ap_cost("First Aid")
	var statuses: Array = patient.get("status_effects", [])
	var before := int(patient.get("hp", 0))
	var restored := _first_aid_amount(patient)
	var bleeding := "bleeding" in statuses
	if not _first_aid_reachable(actor, patient):
		status_line = "First Aid needs a living ally within one tile."
	elif int(actor.get("ap", 0)) < cost:
		status_line = "First Aid requires %d AP." % cost
	elif restored == 0 and not bleeding:
		status_line = "This ally does not need First Aid."
	else:
		_spend_player_ap(actor, cost)
		patient["hp"] = before + restored
		if target_index != active_player_index and restored > 0:
			actor["ally_hp_restored"] = int(actor.get("ally_hp_restored", 0)) + restored
		if target_index != active_player_index and actor.has("campaign_name") and patient.has("campaign_name") \
				and (bleeding or (restored > 0 and before <= maxi(1, int(patient.max_hp) / 4))):
			var rescues: Dictionary = actor.get("rescued_allies", {})
			if not rescues.has(patient.campaign_name):
				rescues[patient.campaign_name] = bleeding
				actor["rescued_allies"] = rescues
		statuses.erase("bleeding")
		status_line = "%s restores %d HP to %s%s." % [
			_active_unit_name(), restored, str(patient.get("name", "Agent")),
			" and stops bleeding" if bleeding else ""]
		_log_event(status_line)
		_visual_player_effect("heal", target_index)
		var treatment_color := Color(0.25, 1.0, 0.72)
		if restored > 0:
			_show_support_feedback(target_index, "+%d HP" % restored, treatment_color)
		if bleeding:
			_show_support_feedback(target_index, "BLEEDING STOPPED", treatment_color)
		CombatSignals.audio_event.emit("heal")
		if int(actor.get("ap", 0)) == 0:
			_auto_advance_unit(status_line)
			return
	_sync_display()

func _first_aid_reachable(actor: Dictionary, patient: Dictionary) -> bool:
	var offset := _cell_position(actor) - _cell_position(patient)
	return int(patient.get("hp", 0)) > 0 and absi(offset.x) + absi(offset.y) <= _action_range("First Aid")

func _first_aid_amount(patient: Dictionary) -> int:
	var hp := int(patient.get("hp", 0))
	return mini(int(_ACTION_DEFS["First Aid"]["heal"]), maxi(0, int(patient.get("max_hp", hp)) - hp))

func _apply_medical_utility(action_name: String) -> void:
	var active := _current_active_player()
	if int(active.get("hp", 0)) <= 0 or action_name not in active.get("available_actions", []):
		return
	if int(active.get("medical_utility_turn", 0)) == turn_number:
		status_line = "Medical utility already used this turn."
		_sync_display()
		return
	var cost := _action_ap_cost(action_name)
	var ap := int(active.get("ap", 0))
	if ap < cost:
		status_line = "No AP remaining."
		_sync_display()
		return
	var heal_amt := int(_ACTION_DEFS[action_name]["heal"])
	var old_hp  := int(active.get("hp", 0))
	var max_hp  := maxi(1, int(active.get("max_hp", 1)))
	if old_hp >= max_hp:
		status_line = "%s is already at full HP." % _active_unit_name()
		_sync_display()
		return
	_spend_player_ap(active, cost)
	active["medical_utility_turn"] = turn_number
	active["hp"] = mini(max_hp, old_hp + heal_amt)
	player_units[active_player_index] = active
	_visual_self_effect("heal")
	CombatSignals.audio_event.emit("heal")
	var healed := int(active.get("hp", 0)) - old_hp
	_show_support_feedback(active_player_index, "+%d HP" % healed, Color(0.25, 1.0, 0.72))
	var line := "%s: %s +%d HP." % [_active_unit_name(), action_name, healed]
	_log_event(line)
	status_line = line
	var pkey := "p%d" % active_player_index
	if _unit_tokens.has(pkey) and is_instance_valid(_unit_tokens[pkey]):
		_unit_tokens[pkey].update_data(active)
	if int(active.get("ap", 0)) == 0:
		_auto_advance_unit(line)
	else:
		_sync_display()

func _blast_damage(base_damage: int, radius: int, center: Vector2i, target: Vector2i) -> int:
	var offset := target - center
	var distance := absi(offset.x) + absi(offset.y)
	return maxi(1, base_damage - distance) if distance <= radius else 0

func _blast_block_reason(active: Dictionary, action: String, center_cell: Vector2i, distance: int, compact := false) -> String:
	if not _player_visible_cells.has(center_cell):
		return "FOG OF WAR" if compact else "Target area is hidden by fog of war."
	if action == "Missile Salvo" and int(active.get("missiles_remaining", 1)) <= 0:
		return "NO MISSILES" if compact else "No missiles remaining."
	if action == "VTOL Heavy Strike" and (not heavy_strike_available or heavy_strike_used):
		return "STRIKE EXPENDED" if compact else "Nighthawk heavy strike already expended."
	var reach := _action_range(action)
	if distance > reach:
		return "OUT OF RANGE %d/%d" % [distance, reach] if compact else \
			"Target out of range (distance %d / range %d tiles)." % [distance, reach]
	var cost := _action_ap_cost(action)
	if int(active.get("ap", 0)) < cost:
		return "NEEDS %d AP" % cost if compact else "Not enough AP (%s costs %d AP)." % [action, cost]
	return ""

func _apply_missile_salvo(center_cell: Vector2i) -> void:
	var active := _current_active_player()
	if active.is_empty(): return
	var action := selected_action if _action_type(selected_action)=="FIRE_AOE" else "Missile Salvo"
	var origin := _cell_position(active)
	var distance := absi(origin.x-center_cell.x)+absi(origin.y-center_cell.y)
	var blocked := _blast_block_reason(active, action, center_cell, distance)
	if not blocked.is_empty():
		status_line = blocked
		_sync_display()
		return
	var limited_salvo := action == "Missile Salvo" and active.has("missiles_remaining")
	var ap_cost: int = _action_ap_cost(action)
	_spend_player_ap(active, ap_cost)
	if limited_salvo:
		active.missiles_remaining = int(active.missiles_remaining) - 1
		if active.missiles_remaining == 0:
			active.available_actions.erase("Missile Salvo")
			selected_action = "MOVE"
	player_units[active_player_index] = active
	if action == "VTOL Heavy Strike":
		heavy_strike_used = true
		selected_action = "MOVE"
		for unit: Dictionary in player_units:
			var actions: Array = unit.get("available_actions", [])
			actions.erase("VTOL Heavy Strike")
			unit["available_actions"] = actions
	var base_dmg   := _action_damage(action)
	var aoe_radius := int((_ACTION_DEFS.get(action, {}) as Dictionary).get("aoe_radius", 2))
	var confirmed_hits := 0
	var visible_hits: Dictionary = {}
	for j in range(enemy_units.size()):
		var eu := enemy_units[j] as Dictionary
		if int(eu.get("hp", 0)) <= 0: continue
		var dmg := _blast_damage(base_dmg, aoe_radius, center_cell, _cell_position(eu))
		if dmg == 0: continue
		var visible := _is_enemy_visible_to_player(j)
		var hp_before := int(eu.get("hp", 0))
		_apply_hp_damage(eu, dmg, active)
		enemy_units[j] = eu
		var ekey := "e%d" % j
		var lethal := int(eu.get("hp", 0)) <= 0
		if visible and _unit_tokens.has(ekey) and is_instance_valid(_unit_tokens[ekey]):
			visible_hits[ekey] = {"damage": dmg, "lethal_hp_before": hp_before if lethal else 0}
			if lethal:
				CombatSignals.unit_died.emit(j, true)
		if visible and int(eu.get("hp", 0)) <= 0:
			_log_last_stand(active)
		if visible:
			confirmed_hits += 1
	var line := "%s: %s — Confirmed hits: %d." % [_active_unit_name(), action, confirmed_hits]
	_log_event(line)
	status_line = line
	var impact_delay := 0.0
	if visual_mode:
		var target_position: Vector2 = _battlefield.cell_to_world(center_cell)
		if action == "Rocket Volley" and _battlefield.has_method("actor_animation_player"):
			var launcher_key := "p%d" % active_player_index
			var rocket_launcher = _unit_tokens.get(launcher_key)
			var player: AnimationPlayer = _battlefield.actor_animation_player(launcher_key)
			if is_instance_valid(rocket_launcher) and player != null and player.has_animation(&"MissileSalvo"):
				rocket_launcher.play_action("missile_salvo", target_position)
		if action in ["Missile Salvo", "Grenade"]:
			var launcher = _unit_tokens.get("p%d" % active_player_index)
			if is_instance_valid(launcher):
				var launch_action := "missile_salvo" if action == "Missile Salvo" and not launcher.model_body_visible else "fire"
				launcher.play_action(launch_action, target_position)
				if not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
					var launch_position: Vector2 = launcher.position - Vector2(0, launcher._sh * 0.55)
					var muzzle: Vector2 = _battlefield.weapon_muzzle_position("p%d" % active_player_index,
						_unit_tokens, 0.0, action == "Missile Salvo")
					if muzzle.is_finite():
						launch_position = muzzle
					if action == "Grenade":
						impact_delay = VisualFX.THROW_FLIGHT_TIME
						_visual_fx.burst("throw", launch_position, target_position)
					else:
						impact_delay = clampf(distance * 0.035, VisualFX.BALLISTIC_TRAVEL_TIME, 0.55)
						_visual_fx.burst("salvo_rocket", launch_position, target_position, 0.0, impact_delay)
		if action != "Grenade" or impact_delay == 0.0:
			_visual_fx.burst("explosion", Vector2.ZERO, target_position, impact_delay)
	for key: String in visible_hits:
		var presentation: Dictionary = visible_hits[key]
		_present_player_attack_result(key, presentation.damage, true,
			presentation.lethal_hp_before > 0, impact_delay, presentation.lethal_hp_before)
	if impact_delay > 0.0:
		_schedule_player_impact(impact_delay, CombatSignals.audio_event.emit.bind("explosion_small"))
	else:
		CombatSignals.audio_event.emit("explosion_small")
	_selected_target_validity()
	_refresh_initiative()
	if _elimination_objective_met():
		if impact_delay > 0.0:
			turn_side = "ended"
			_sync_display()
			create_tween().tween_callback(_complete_mission).set_delay(impact_delay + FINAL_IMPACT_BEAT)
		else:
			_complete_mission()
		return
	_sync_display()
	if int(active.get("ap", 0)) == 0:
		_auto_advance_unit()

func _resolve_selected_attack() -> void:
	var atype := _action_type(selected_action)
	if atype == "PSI_HEAL":
		_apply_psi_focus()
		return
	if atype == "HEAL":
		_apply_medical_utility(selected_action)
		return
	if _current_target().is_empty():
		status_line = "No live target."
		_sync_display()
		return
	if atype == "FIRE_AOE":
		_apply_missile_salvo(_cell_position(enemy_units[selected_target_index]))
	else:
		_attack_enemy(selected_target_index, selected_action)

func _move_active_unit_to(cell: Vector2i) -> void:
	_clear_squad_cutaway()
	var active := _current_active_player()
	if active.is_empty(): return
	var u      := player_units[active_player_index] as Dictionary
	var origin := _cell_position(u)
	var ap := _player_move_budget(u)
	var dist: int = absi(cell.x - origin.x) + absi(cell.y - origin.y)
	if dist == 0: return
	var route: Array[Vector2i] = _battlefield.find_path(origin, cell, _player_known_occupied_cells())
	if route.is_empty(): return
	dist = route.size() - 1
	if dist > ap:
		if "suppressed" in u.get("status_effects", []):
			status_line = "Suppressed: movement reduced by up to 2 tiles."
			_sync_display()
		return
	if cell not in _battlefield.move_range_cells:
		status_line = "Out of move range."
		_sync_display()
		return
	for step in route.slice(1):
		if _is_cell_occupied(step, active_player_index, -1):
			status_line = "Movement route obstructed."
			_sync_display()
			return

	overwatch_indices.erase(active_player_index)
	if active_player_index in defend_indices:
		defend_indices.erase(active_player_index)
		u["defense"] = maxi(0, int(u.get("defense", 4)) - GUARD_DEFENSE_BONUS)

	var traveled: Array[Vector2i] = [origin]
	_enemy_ranged_delay = 0.0
	for step in route.slice(1):
		u["position"] = step
		traveled.append(step)
		_trigger_raider_overwatch(active_player_index)
		if int(u.get("hp", 0)) <= 0:
			break
	cell = traveled[-1]
	_spend_player_ap(u, traveled.size() - 1)
	player_units[active_player_index] = u
	var pkey := "p%d" % active_player_index
	if _unit_tokens.has(pkey):
		if int(u.get("hp", 0)) > 0:
			_visual_move_token(pkey, traveled, u)
		else:
			var token = _unit_tokens[pkey]
			var stopped_at: Vector2 = _battlefield.cell_to_world(cell)
			if token.has_method("stop_at"):
				token.stop_at(stopped_at)
			else:
				token.position = stopped_at
	if _player_alive_count() == 0:
		var recipient = _unit_tokens.get(pkey)
		if visual_mode and is_instance_valid(recipient) and not recipient._death \
				and recipient.pending_impact_damage > 0:
			turn_side = "ended"
			_sync_display()
			return
		_end_combat("defeat")
		return

	status_line = "%s → %d,%d  (AP: %d)" % [
			str(u.get("name", "Agent")), cell.x, cell.y, int(u.get("ap", 0))]
	_log_event("%s moved to %d,%d" % [str(u.get("name", "Agent")), cell.x, cell.y])
	_sync_display()
	if int(u.get("ap", 0)) == 0 or int(u.get("hp", 0)) <= 0:
		_auto_advance_unit()

func _log_last_stand(attacker: Dictionary) -> void:
	var line := str(attacker.get("last_stand_dialogue", ""))
	var hp := int(attacker.get("hp", 0))
	if line.is_empty() or attacker.get("last_stand_spoken", false):
		return
	if hp <= 0 or hp > maxi(1, int(attacker.get("max_hp", 1)) / 4):
		return
	attacker["last_stand_spoken"] = true
	attacker["last_stand_hp"] = hp
	_log_event('%s: "%s"' % [str(attacker.get("name", "Agent")), line])

func _attack_audio_event(_attacker: Dictionary, action_name: String, attack_type: String) -> String:
	if attack_type == "PSI":
		return "psi"
	if attack_type == "MELEE":
		return "melee"
	if attack_type != "FIRE":
		return "hit"
	var normalized_action := action_name.to_lower()
	if "precision" in normalized_action or "sniper" in normalized_action:
		return "fire_sniper"
	if "pistol" in normalized_action:
		return "fire_pistol"
	if "laser" in normalized_action or "plasma" in normalized_action or normalized_action in ["rail shot", "shock burst"]:
		return "fire_laser"
	return "fire"

func _cover_hit_penalty(attacker: Dictionary, target: Dictionary, attack_type: String) -> float:
	if attack_type == "FIRE" and _battlefield.has_low_cover_toward(_cell_position(target), _cell_position(attacker)):
		return 15.0
	return 0.0


func _player_hit_chance(attacker: Dictionary, target: Dictionary, attack_type: String, action_name: String = "",
		ignore_low_cover := false) -> float:
	var aim := int(attacker.get("psi" if attack_type == "PSI" else "aim", 5))
	var defense := int(target.get("defense", 6))
	var bonus := int(_ACTION_DEFS.get(action_name, {}).get("hit_bonus", 0))
	var cover := 0.0 if ignore_low_cover else _cover_hit_penalty(attacker, target, attack_type)
	return clampf(50.0 + aim * 2.0 - defense * 2.0 + bonus - cover, 20.0, 95.0)


func _attack_enemy(target_index: int, action_name: String, watcher_index: int = -1) -> void:
	if target_index < 0 or target_index >= enemy_units.size(): return
	var reaction := watcher_index >= 0
	var attacker_index := watcher_index if reaction else active_player_index
	if not reaction and not _is_enemy_visible_to_player(target_index):
		status_line = "No visible hostile at that position."
		_sync_display()
		return
	var target := enemy_units[target_index] as Dictionary
	if int(target.get("hp", 0)) <= 0: return
	var attacker := player_units[attacker_index] as Dictionary
	var attacker_name := str(attacker.get("name", "Agent"))
	# Report range before line of sight, consistently with the target card.
	var rng := _action_range(action_name)
	if rng == 0:
		rng = _role_attack_range(str(attacker.get("role", "")), action_name)
	var apos := _cell_position(attacker)
	var tpos := _cell_position(target)
	var distance := absi(apos.x - tpos.x) + absi(apos.y - tpos.y)
	if distance > rng:
		status_line = "Target out of range (distance %d / range %d tiles)." % [distance, rng]
		_sync_display()
		return
	if not _battlefield.has_los(apos, tpos, []):
		status_line = "Shot blocked: line of sight obstructed."
		_sync_display()
		return
	var ap: int      = int(attacker.get("ap", 0))
	var ap_cost: int = 0 if reaction else _action_ap_cost(action_name)
	if ap < ap_cost:
		status_line = "Not enough AP (%s costs %d AP)." % [action_name, ap_cost]
		_sync_display()
		return
	_spend_player_ap(attacker, ap_cost)
	player_units[attacker_index] = attacker

	var atype := _action_type(action_name)
	var chance := _player_hit_chance(attacker, target, atype, action_name)
	var hit := randf() * 100.0 < chance

	var ekey := "e%d" % target_index
	var akey := "p%d" % attacker_index
	var feedback_delay := 0.0
	var travel := 0.0
	var contact_actor := akey if action_name == "Shield Bash" else ""
	if _unit_tokens.has(akey) and _unit_tokens.has(ekey):
		# Reaction fire resolves at the hostile's current tactical cell even
		# while its token is still animating the preceding movement.
		var aim_point: Vector2 = _battlefield.cell_to_world(tpos) if reaction else Vector2.INF
		travel = _visual_attack(akey, ekey, atype, action_name, aim_point, hit)
		if visual_mode and not reaction and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
			feedback_delay = travel
	# Fire and PSI casting sounds belong to the action, including misses.
	if atype in ["FIRE", "PSI"]:
		CombatSignals.audio_event.emit(_attack_audio_event(attacker, action_name, atype))

	if not hit:
		_log_event("%s misses %s. (%d%%)" % [
				attacker_name, str(target.get("name", "?")), int(chance)])
		status_line = "Miss!"
		_present_player_attack_result(ekey, 0, false, false, feedback_delay, 0, contact_actor)
		CombatSignals.unit_attacked.emit(
			attacker_index, false, target_index, true, 0, false)
		_sync_display()
		if not reaction and int(attacker.get("ap", 0)) == 0:
			_auto_advance_unit()
		return

	var damage := _player_damage_on_hit(attacker, action_name)
	var hp_before := int(target.get("hp", 0))
	_apply_hp_damage(target, damage, attacker)
	enemy_units[target_index] = target

	var lethal := int(target.get("hp", 0)) <= 0
	if lethal and reaction and visual_mode and _unit_tokens.has(ekey):
		var dying_token = _unit_tokens[ekey]
		if is_instance_valid(dying_token):
			dying_token.stop_at(_battlefield.cell_to_world(tpos))
			if not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
				feedback_delay = travel
	var victory := _elimination_objective_met()
	var lethal_hp_before := hp_before if lethal else 0
	var deferred := _present_player_attack_result(ekey, damage, true, lethal, feedback_delay, lethal_hp_before, contact_actor)

	if atype not in ["FIRE", "PSI"]:
		CombatSignals.audio_event.emit(_attack_audio_event(attacker, action_name, atype))
	CombatSignals.unit_attacked.emit(
		attacker_index, false, target_index, true, damage, true)
	if int(target.get("hp", 0)) <= 0:
		CombatSignals.unit_died.emit(target_index, true)
		_log_last_stand(attacker)

	var line := "%s: %s → %d dmg." % [attacker_name, action_name, hp_before - int(target.hp)]
	_log_event(line)
	status_line = line
	if int(target.get("hp", 0)) <= 0:
		_log_event("%s neutralized." % str(target.get("name", "?")))
	_selected_target_validity()
	_refresh_initiative()

	if victory:
		if deferred and lethal:
			turn_side = "ended"
			_sync_display()
			if contact_actor.is_empty():
				create_tween().tween_callback(_complete_mission).set_delay(feedback_delay + FINAL_IMPACT_BEAT)
			else:
				_complete_after_player_impacts()
		else:
			_complete_mission()
		return
	_sync_display()
	if not reaction and int(attacker.get("ap", 0)) == 0:
		_auto_advance_unit()

func _present_player_attack_result(key: String, damage: int, hit: bool, lethal: bool, delay: float,
		lethal_hp_before := 0, contact_actor := "") -> bool:
	var token = _unit_tokens.get(key)
	var impact_audio := _impact_audio_event(token.unit_data) if hit and is_instance_valid(token) else ""
	var deferred := delay > 0.0 and (not lethal or lethal_hp_before > 0) and is_inside_tree() and is_instance_valid(token)
	var hp_loss := lethal_hp_before if lethal and lethal_hp_before > 0 else damage
	var pending_damage := hp_loss if deferred and hit else 0
	if pending_damage > 0 and is_instance_valid(token):
		token.pending_impact_damage += pending_damage
	var present := func():
		if is_instance_valid(token):
			token.pending_impact_damage -= pending_damage
			if delay <= 0.0 or not token._death:
				_play_unit_hit(key, token, hp_loss, hit)
				if not impact_audio.is_empty():
					CombatSignals.audio_event.emit(impact_audio)
				if lethal:
					token.play_death()
			token.queue_redraw()
			if visual_mode and _hud.target_anchor_node == token:
				_hud.queue_redraw()
		if not hit:
			CombatSignals.audio_event.emit("miss")
	if deferred:
		if contact_actor.is_empty():
			_schedule_player_impact(delay, present)
		else:
			_pending_player_impacts += 1
			_present_at_melee_contact(contact_actor, delay, func():
				present.call()
				_pending_player_impacts -= 1)
	else:
		present.call()
	return deferred

func _complete_after_player_impacts() -> void:
	while _pending_player_impacts > 0:
		await get_tree().process_frame
	create_tween().tween_callback(_complete_mission).set_delay(FINAL_IMPACT_BEAT)

func _schedule_player_impact(delay: float, present: Callable) -> void:
	_pending_player_impacts += 1
	create_tween().tween_callback(func():
		present.call()
		_pending_player_impacts -= 1
	).set_delay(delay)

func _impact_audio_event(target: Dictionary) -> String:
	return "hit_metal" if preload("res://scripts/unit_presentation.gd").has_metal_impact(target) else "hit_organic"

func _play_unit_hit(key: String, token, damage: int, hit: bool) -> void:
	if hit and visual_mode and _battlefield.has_method("actor_body_center") and not token.model_body_visible:
		token.play_hit(damage, hit, _battlefield.actor_body_center(key))
	else:
		token.play_hit(damage, hit)

func _overwatch_weapon(unit: Dictionary) -> String:
	for action: String in unit.get("available_actions", []):
		if _action_type(action) == "FIRE":
			return action
	return ""

func _trigger_overwatch(enemy_index: int) -> void:
	var target := enemy_units[enemy_index]
	for index in overwatch_indices.duplicate():
		if int(target.get("hp", 0)) <= 0 or battle_ended:
			break
		var watcher := player_units[index]
		var weapon := _overwatch_weapon(watcher)
		if weapon.is_empty() or not _unit_can_see(watcher, target):
			continue
		var offset := _cell_position(target) - _cell_position(watcher)
		if absi(offset.x) + absi(offset.y) > _action_range(weapon):
			continue
		overwatch_indices.erase(index)
		_log_event("%s fires on overwatch." % str(watcher.get("name", "Agent")))
		_attack_enemy(enemy_index, weapon, index)

func _end_player_turn(action_feedback := "") -> void:
	for unit in player_units:
		var statuses: Array = unit.get("status_effects", [])
		statuses.erase("suppressed")
	pending_end_turn_confirmation = false
	selected_action = "MOVE"
	turn_side = "enemy"
	enemy_turn_timer = enemy_turn_duration
	_log_event("── Player ends turn %02d ──" % turn_number)
	status_line = action_feedback if not action_feedback.is_empty() else "Enemy turn..."
	_banner.show_banner("enemy", turn_number)
	CombatSignals.turn_changed.emit("enemy", turn_number)
	CombatSignals.audio_event.emit("turn_enemy")
	# Changing phase and clearing suppression do not move units or alter vision.
	_sync_display(false)

func _resolve_enemy_turn() -> void:
	if turn_side != "enemy" or _enemy_handoff_pending: return
	_enemy_ranged_delay = 0.0
	for i in range(enemy_units.size()):
		enemy_units[i].erase("raider_overwatch")
		enemy_units[i].erase("sludge_cell")
		if int(enemy_units[i].get("hp", 0)) > 0:
			enemy_units[i]["ap"] = 2
	var containment: bool = objective.get("type", "") == "containment"
	var defending: bool = objective.get("type", "") == "defend"
	if containment and _containment_breached():
		_end_combat("defeat", "containment_breach")
		return
	if defending and _defense_zone_breached():
		_end_combat("defeat", "defense_breach")
		return
	var breachers: Array[int] = []
	if containment or defending:
		breachers = _containment_breacher_indices()
	for i in range(enemy_units.size()):
		if int(enemy_units[i].get("hp", 0)) <= 0: continue
		if containment:
			if i in breachers:
				_enemy_containment_act(i)
			else:
				_enemy_containment_support(i)
		elif not (defending and i in breachers and _advance_defense_breacher(i)):
			_enemy_act(i)
		if battle_ended:
			return
		if containment and _containment_breached():
			_end_combat("defeat", "containment_breach")
			return
		if defending and _defense_zone_breached():
			_end_combat("defeat", "defense_breach")
			return
	_enemy_handoff_pending = true
	_try_finish_enemy_turn()


func _try_finish_enemy_turn() -> void:
	if elapsed_time < _enemy_feedback_until or not _enemy_impact_queues.is_empty():
		return
	for key in _unit_tokens:
		if not str(key).begins_with("e"):
			continue
		var token = _unit_tokens[key]
		if is_instance_valid(token) and token.has_method("is_moving") and token.is_moving():
			return
	_enemy_handoff_pending = false
	var defending: bool = objective.get("type", "") == "defend"
	for index in defend_indices:
		var defender := player_units[index]
		defender["defense"] = maxi(0, int(defender.get("defense", 4)) - GUARD_DEFENSE_BONUS)
	defend_indices.clear()
	for unit in player_units:
		unit["ap"] = _player_turn_ap(unit)
	_apply_player_sludge()
	turn_side    = "player"
	turn_number += 1
	overwatch_indices.clear()
	status_line = "Your turn — Turn %d" % turn_number
	_refresh_initiative()
	if _player_alive_count() == 0:
		_end_combat("defeat")
		return
	if defending:
		var hold_turns := int(objective.get("defend_turns_required", 4))
		objective_progress = mini(turn_number - 1, hold_turns)
		if turn_number > hold_turns:
			objective_completed = true
			_complete_mission()
			return
		status_line = "Hold position: turn %d/%d." % [turn_number, hold_turns]
	if objective.has("hold_until_turn"):
		if turn_number >= int(objective["hold_until_turn"]):
			objective_completed = true
			_complete_mission()
			return
		status_line = "Charge armed. Survive the counterpush."
	_banner.show_banner("player", turn_number)
	CombatSignals.turn_changed.emit("player", turn_number)
	CombatSignals.audio_event.emit("turn_player")
	if _queued_player_index >= 0:
		var chosen := _queued_player_index
		_queued_player_index = -1
		if chosen < player_units.size() and int(player_units[chosen].get("hp",0)) > 0:
			_activate_player_from_portrait(chosen)
			return
	if int(_current_active_player().get("hp", 0)) <= 0:
		_cycle_active_unit()
		return
	_sync_display()

func _player_move_budget(unit: Dictionary) -> int:
	var suppressed: bool = "suppressed" in unit.get("status_effects", [])
	return maxi(0, int(unit.get("ap", 0)) - (2 if suppressed else 0))


func _player_turn_ap(unit: Dictionary, stress_override: int = -1) -> int:
	if int(unit.get("hp", 0)) <= 0:
		return 0
	var budget := int(unit.get("base_ap", 4))
	var stress := int(unit.get("stress", 0)) if stress_override < 0 else stress_override
	return mini(2, budget) if stress >= 80 else budget

func _uses_enemy_melee(theme: String, visual_asset: String = "") -> bool:
	return theme.begins_with("starver") or theme == "mutant_animal" or visual_asset in [
		"enemy_giant_robot_08_claw_demolisher",
		"enemy_giant_robot_17_blade_hunter",
		"enemy_giant_robot_19_mining_combat",
	]

func _subtype_attack_range(subtype: String, theme: String = "", visual_asset: String = "") -> int:
	if _uses_enemy_melee(theme, visual_asset):
		return 1
	match subtype:
		"grunt":     return 10    # pistol — short
		"heavy":     return 8    # shotgun — very short
		"sniper":    return 36   # sniper rifle — long
		"elite":     return 24    # assault rifle — medium
		"commander": return 24    # rifle — medium
		"psi":       return 4    # psi range
		_:           return 3

func _role_attack_range(role: String, action: String) -> int:
	if action == "MELEE": return 1
	if action == "PSI":   return 5
	match role.to_lower():
		"sniper":  return 36
		"samurai": return 10
		_:         return 24

# ─── Named-action helpers ─────────────────────────────────────────────────────

func _action_type(action: String) -> String:
	# Handle legacy uppercase names used internally.
	match action:
		"MOVE":      return "MOVE"
		"FIRE":      return "FIRE"
		"MELEE":     return "MELEE"
		"PSI":       return "PSI"
		"DEFEND":    return "DEFEND"
		"OVERWATCH": return "OVERWATCH"
	var def := _ACTION_DEFS.get(action, {}) as Dictionary
	return str(def.get("type", "SYSTEM"))

func _action_range(action: String) -> int:
	var def := _ACTION_DEFS.get(action, {}) as Dictionary
	if def.is_empty(): return 0
	return int(def.get("range", 0))

func _action_damage(action: String) -> int:
	var def := _ACTION_DEFS.get(action, {}) as Dictionary
	if def.is_empty():
		match action:
			"FIRE":  return 7
			"MELEE": return 4
			"PSI":   return 3
		return 4
	return int(def.get("damage", 4))

func _action_ap_cost(action: String) -> int:
	var def := _ACTION_DEFS.get(action, {}) as Dictionary
	return int(def.get("ap", 1))

func _player_damage_on_hit(attacker: Dictionary, action: String) -> int:
	var damage := _action_damage(action)
	if _action_type(action) == "MELEE":
		damage += int(attacker.get("melee_power", 0)) / 3
	return damage

func _enemy_act(enemy_index: int) -> void:
	var enemy   := enemy_units[enemy_index] as Dictionary
	var initial_cell := _cell_position(enemy)
	var movement_route: Array[Vector2i] = [initial_cell]
	var token_key := "e%d" % enemy_index
	var subtype := str(enemy.get("enemy_subtype", "grunt")).to_lower()
	var ap: int = int(enemy.get("ap", 2))
	var theme := str(enemy.get("enemy_theme", ""))
	var free_stride := int(ap > 0 and theme.begins_with("starver"))
	var visual_asset := str(enemy.get("visual_asset", ""))
	var melee := _uses_enemy_melee(theme, visual_asset)
	var rng := _subtype_attack_range(subtype, theme, visual_asset)
	var precision_specialist := not melee and subtype in ["elite", "commander"] \
		and theme in ["corp_samurai_robot", "corp_37_robot", "novatek_hybrid"]
	var previous_lock: Array = enemy.get("precision_lock", [])
	enemy.erase("precision_lock")
	if precision_specialist and previous_lock.size() == 3:
		var marked_index := int(previous_lock[0])
		var marked_cell := Vector2i(int(previous_lock[1]), int(previous_lock[2]))
		if ap >= 2 and _precision_target_valid(enemy, marked_index, marked_cell, rng):
			_enemy_attack(enemy_index, marked_index, subtype, Vector2.INF, false, true)
			enemy["ap"] = ap - 2
			return
		ap = maxi(0, ap - 1)
		if _is_enemy_visible_to_player(enemy_index):
			_log_event("%s lost its precision lock." % str(enemy.get("name", "Hostile")))
	var ti: int = _enemy_engagement_target(enemy_index, subtype, rng)
	if theme == "mutant" and subtype in ["heavy", "elite", "commander"]:
		var aim: Array = enemy.get("sludge_aim", [])
		enemy.erase("sludge_aim")
		if aim.size() == 2:
			var cell := Vector2i(int(aim[0]), int(aim[1]))
			if ap >= 2 and _mutant_can_project(enemy, cell):
				enemy["sludge_cell"] = [cell.x, cell.y]
				enemy["ap"] = ap - 2
				_present_toxin_release(enemy_index, cell)
				_log_event("TOXIN RELEASE: sludge covers the marked tile.")
				return
		elif ap >= 2 and ti >= 0 and _is_enemy_visible_to_player(enemy_index):
			var cell := _cell_position(player_units[ti])
			if _mutant_can_project(enemy, cell):
				enemy["sludge_aim"] = [cell.x, cell.y]
				enemy["ap"] = 0
				_log_event("TOXIN AIM: tile %d,%d. Leave the marked tile." % [cell.x, cell.y])
				return
	if precision_specialist and previous_lock.is_empty() and ap >= 2 and ti >= 0 and _is_enemy_visible_to_player(enemy_index):
		var marked_cell := _cell_position(player_units[ti])
		if _precision_target_valid(enemy, ti, marked_cell, rng):
			enemy["precision_lock"] = [ti, marked_cell.x, marked_cell.y]
			enemy["ap"] = 0
			var spotter_key := "e%d" % enemy_index
			var spotter = _unit_tokens.get(spotter_key)
			if visual_mode and is_instance_valid(spotter) \
					and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
				_battlefield.sync_environment_actor(_unit_tokens, spotter_key)
				var emitter := _actor_effect_anchor(spotter_key, spotter.position - Vector2(0, spotter._sh * 0.62))
				_visual_fx.burst("precision_warning", emitter, _battlefield.cell_to_world(marked_cell))
				_enemy_feedback_until = maxf(_enemy_feedback_until, elapsed_time + ENEMY_FEEDBACK_BEAT)
			_log_event("PRECISION LOCK: %s on %s. Move or break sight." % [
				str(enemy.get("name", "Hostile")), str(player_units[ti].get("name", "Agent"))])
			return
	var occupied := _enemy_known_occupied_cells(enemy_index)
	# Keep an AP for newly discovered targets when the enemy can afford both actions.
	if ti < 0:
		var start := _cell_position(enemy)
		var search_goal := Vector2i(GRID_COLS / 2, GRID_ROWS / 2)
		var route: Array[Vector2i] = []
		# After the initial sweep to the center, keep searching fixed sectors.
		var patrol_phase := floori(float(maxi(1, turn_number) - 1) / 8.0)
		var previous_sector := int(enemy.get("patrol_sector", -1))
		var patrol_profile := _mission_data().get("tactical_profile", {}) as Dictionary
		if previous_sector < 0 and objective_progress == 0 and not objective_completed \
				and objective.get("type", "") in ["data_theft", "data_with_detour", "sabotage", "sabotage_window", "recon_scan"] \
				and float(patrol_profile.get("objective_bias", 0.0)) >= 1.1:
			var objective_cell: Vector2i = objective.get("cell", start)
			if start.distance_squared_to(objective_cell) > 2:
				route = _battlefield.find_path(start, objective_cell, occupied, true)
		if route.size() <= 1 and patrol_phase == 0 and previous_sector < 0:
			route = _battlefield.find_path(start, search_goal, occupied, true)
		if route.size() <= 1:
			var offsets := [Vector2i(0, -7), Vector2i(-10, 0), Vector2i(0, 7), Vector2i(10, 0)]
			var first_sector := previous_sector if previous_sector >= 0 else maxi(0, patrol_phase - 1) + enemy_index
			for alternate in offsets.size():
				var sector := posmod(first_sector + alternate, offsets.size())
				var waypoint: Vector2i = search_goal + offsets[sector]
				var candidate: Array[Vector2i] = _battlefield.find_path(start, waypoint, occupied)
				if candidate.size() > 1:
					route = candidate
					enemy["patrol_sector"] = sector
					break
		if route.size() <= 1 and patrol_phase > 0:
			route = _battlefield.find_path(start, search_goal, occupied, true)
		var search_steps := mini(ap - int(ap > 1) + free_stride, maxi(0, route.size() - 1))
		for step in range(1, search_steps + 1):
			if _is_cell_occupied(route[step], -1, enemy_index):
				search_steps = step - 1
				break
		if search_steps > 0:
			var destination := route[search_steps]
			enemy["position"] = destination
			ap -= maxi(0, search_steps - free_stride)
			free_stride = maxi(0, free_stride - search_steps)
			movement_route.append_array(route.slice(1, search_steps + 1))
		ti = _enemy_engagement_target(enemy_index, subtype, rng)
		if ti < 0:
			if _cell_position(enemy) != initial_cell:
				if _unit_tokens.has(token_key):
					_visual_move_token(token_key, movement_route, enemy)
				_trigger_overwatch(enemy_index)
			enemy["ap"] = 0
			enemy_units[enemy_index] = enemy
			return

	# ── Move phase — BFS to best reachable cell ───────────────────────────────
	var ep   := _cell_position(enemy)
	var tp   := _cell_position(player_units[ti] as Dictionary)
	var dist := absi(ep.x - tp.x) + absi(ep.y - tp.y)

	# Reserve one AP to shoot. Trained enemies may reposition to low cover.
	var profile := _mission_data().get("tactical_profile", {}) as Dictionary
	var raider := theme.begins_with("raider")
	var prefers_cover := not _uses_enemy_melee("", visual_asset) and not raider and subtype in ["elite", "commander"] and float(profile.get("cover_bias", 1.0)) >= 1.0
	var has_shot := dist <= rng
	var covered: bool = prefers_cover and _battlefield.has_low_cover_toward(ep, tp)
	var move_budget := ap - int(ap > 1) + free_stride if not has_shot else 0
	if has_shot and prefers_cover and not covered:
		move_budget = maxi(0, ap - 1)

	if move_budget > 0:
		occupied = _enemy_known_occupied_cells(enemy_index)
		var reachable: Array[Vector2i] = _battlefield.reachable_cells(ep, move_budget, occupied)
		var best_cell := ep
		var best_has_shot := has_shot
		var best_covered := covered
		var pursuit_occupied := occupied.duplicate()
		pursuit_occupied.erase(tp)
		var best_route_length: int = _battlefield.find_path(ep, tp, pursuit_occupied).size()
		for cell: Vector2i in reachable:
			var offset := tp - cell
			var can_shoot: bool = absi(offset.x) + absi(offset.y) <= mini(rng, _vision_range(enemy)) \
				and _battlefield.has_los(cell, tp, [])
			var has_cover: bool = can_shoot and prefers_cover and _battlefield.has_low_cover_toward(cell, tp)
			# Path length only breaks ties while no cell offers a shot.
			var route_length := 0
			if not best_has_shot and not can_shoot:
				route_length = _battlefield.find_path(cell, tp, pursuit_occupied).size()
			var advances := route_length > 0 \
				and (best_route_length == 0 or route_length < best_route_length)
			if (can_shoot and not best_has_shot) or (has_cover and not best_covered) \
					or (not best_has_shot and advances):
				best_has_shot = can_shoot
				best_covered = has_cover
				best_route_length = route_length
				best_cell = cell
		if best_cell != ep:
			var route: Array[Vector2i] = _battlefield.find_path(ep, best_cell, occupied)
			for step in range(1, route.size()):
				if _is_cell_occupied(route[step], -1, enemy_index):
					break
				enemy["position"] = route[step]
				movement_route.append(route[step])
				ap -= 1 - free_stride
				free_stride = 0
			var destination := _cell_position(enemy)
			dist = absi(destination.x - tp.x) + absi(destination.y - tp.y)

	# ── Attack phase ──────────────────────────────────────────────────────────
	if _cell_position(enemy) != initial_cell:
		if _unit_tokens.has(token_key):
			_visual_move_token(token_key, movement_route, enemy)
		_trigger_overwatch(enemy_index)
		if int(enemy.get("hp", 0)) <= 0 or battle_ended:
			return
	if dist <= rng and ap > 0 and _unit_can_see(enemy, player_units[ti] as Dictionary):
		var suppress := subtype == "heavy" and ap >= 2 and dist > 1 and _linked_enemy_commander(enemy_index) >= 0
		_enemy_attack(enemy_index, ti, subtype, Vector2.INF, suppress)
		ap -= 2 if suppress else 1
		if raider and ap > 0:
			ap -= _raider_withdraw(enemy_index, tp, ap)
			if ap > 0 and int(enemy.get("hp", 0)) > 0:
				enemy["raider_overwatch"] = true
				if _raider_can_react(enemy):
					ap -= 1
					if _is_enemy_visible_to_player(enemy_index):
						_log_event("%s is on overwatch." % str(enemy.get("name", "Raider")))
				else:
					enemy.erase("raider_overwatch")

	enemy["ap"] = ap
	enemy_units[enemy_index] = enemy

func _mutant_can_project(enemy: Dictionary, cell: Vector2i) -> bool:
	var origin := _cell_position(enemy)
	var distance := origin.distance_to(cell)
	return distance > 1.0 and distance <= 4.0 and _battlefield.has_los(origin, cell, [])


func _apply_player_sludge() -> void:
	var cells := {}
	for enemy in enemy_units:
		var sludge: Array = enemy.get("sludge_cell", [])
		if sludge.size() == 2:
			cells[Vector2i(int(sludge[0]), int(sludge[1]))] = true
	for index in range(player_units.size()):
		var unit := player_units[index]
		if int(unit.get("hp", 0)) > 0 and cells.has(_cell_position(unit)):
			_apply_hp_damage(unit, 1)
			unit["ap"] = maxi(0, int(unit.get("ap", 0)) - 1)
			_log_event("%s: SLUDGE -1 HP / up to -1 AP." % str(unit.get("name", "Agent")))
			if int(unit.hp) == 0:
				unit["ap"] = 0
				var token = _unit_tokens.get("p%d" % index)
				if is_instance_valid(token):
					token.play_death()
				CombatSignals.unit_died.emit(index, false)


func _precision_target_valid(enemy: Dictionary, index: int, cell: Vector2i, reach: int) -> bool:
	if index < 0 or index >= player_units.size():
		return false
	var target := player_units[index]
	var offset := cell - _cell_position(enemy)
	var distance := absi(offset.x) + absi(offset.y)
	return _cell_position(target) == cell and distance > 1 and distance <= reach and _unit_can_see(enemy, target)


func _raider_can_react(enemy: Dictionary) -> bool:
	if not enemy.get("raider_overwatch", false) or int(enemy.get("hp", 0)) <= 0:
		return false
	var statuses: Array = enemy.get("status_effects", [])
	return not ("suppressed" in statuses or "stunned" in statuses or "panicked" in statuses)

func _trigger_raider_overwatch(player_index: int) -> void:
	var target := player_units[player_index]
	for index in range(enemy_units.size()):
		var enemy := enemy_units[index]
		if not _raider_can_react(enemy):
			enemy.erase("raider_overwatch")
			continue
		var subtype := str(enemy.get("enemy_subtype", "grunt"))
		var gap := _cell_position(enemy) - _cell_position(target)
		if absi(gap.x) + absi(gap.y) > _subtype_attack_range(subtype) or not _unit_can_see(enemy, target):
			continue
		enemy.erase("raider_overwatch")
		_enemy_attack(index, player_index, subtype, _battlefield.cell_to_world(_cell_position(target)))
		if int(target.get("hp", 0)) <= 0:
			break


func _raider_withdraw(enemy_index: int, threat: Vector2i, budget: int) -> int:
	var enemy := enemy_units[enemy_index] as Dictionary
	var origin := _cell_position(enemy)
	var occupied := _enemy_known_occupied_cells(enemy_index)
	var best: Array[Vector2i] = []
	var best_safety := int(_battlefield.has_low_cover_toward(origin, threat))
	var allies: Array[Vector2i] = []
	for index in range(enemy_units.size()):
		var ally: Dictionary = enemy_units[index]
		if index != enemy_index and str(ally.get("enemy_theme", "")).begins_with("raider") \
				and int(ally.get("hp", 0)) > 0:
			allies.append(_cell_position(ally))
	var best_group_gap := _raider_group_gap(origin, allies)
	for cell: Vector2i in _battlefield.reachable_cells(origin, budget, occupied):
		var safety := 2 if not _battlefield.has_los(cell, threat, []) else int(_battlefield.has_low_cover_toward(cell, threat))
		var group_gap := _raider_group_gap(cell, allies)
		if safety < best_safety or (safety == best_safety and group_gap >= best_group_gap):
			continue
		var route: Array[Vector2i] = _battlefield.find_path(origin, cell, occupied)
		if route.size() > 1:
			best = route
			best_safety = safety
			best_group_gap = group_gap
	var traveled: Array[Vector2i] = [origin]
	for step in best.slice(1):
		if _is_cell_occupied(step, -1, enemy_index):
			break
		traveled.append(step)
	if traveled.size() == 1:
		return 0
	enemy["position"] = traveled[-1]
	var token_key := "e%d" % enemy_index
	if _unit_tokens.has(token_key):
		var token = _unit_tokens[token_key]
		if token.has_method("withdraw_route"):
			var points: Array[Vector2] = []
			for step in traveled.slice(1):
				points.append(_battlefield.cell_to_world(step))
			token.withdraw_route(points, enemy)
		else:
			_visual_move_token(token_key, traveled, enemy)
	_trigger_overwatch(enemy_index)
	return traveled.size() - 1

func _raider_group_gap(cell: Vector2i, allies: Array[Vector2i]) -> int:
	var nearest := GRID_ROWS + GRID_COLS
	for ally in allies:
		var delta := ally - cell
		nearest = mini(nearest, absi(delta.x) + absi(delta.y))
	return maxi(0, nearest - 3)

func _enemy_known_occupied_cells(enemy_index: int) -> Array[Vector2i]:
	var occupied: Array[Vector2i] = []
	for i in enemy_units.size():
		if i != enemy_index and int(enemy_units[i].get("hp", 0)) > 0:
			occupied.append(_cell_position(enemy_units[i]))
	for player in player_units:
		if _unit_can_see(enemy_units[enemy_index], player):
			occupied.append(_cell_position(player))
	return occupied

func _containment_breacher_indices() -> Array[int]:
	return preload("res://scripts/containment_objective.gd").breacher_indices(enemy_units, objective)

func _enemy_containment_act(enemy_index: int) -> void:
	var enemy := enemy_units[enemy_index] as Dictionary
	var start := _cell_position(enemy)
	var marker := objective.get("cell", Vector2i.ZERO) as Vector2i
	var half_width := int(objective.get("breach_half_width_cells", 3))
	var goal := preload("res://scripts/containment_objective.gd").target_cell(start, objective)
	var occupied := _enemy_known_occupied_cells(enemy_index)
	var route: Array[Vector2i] = _battlefield.find_path(start, goal, occupied)
	# Prefer the straight approach on ties, but take a shorter opening around obstacles.
	for row in range(maxi(0, marker.y - half_width), mini(GRID_ROWS, marker.y + half_width + 1)):
		if row == goal.y:
			continue
		var alternate: Array[Vector2i] = _battlefield.find_path(start, Vector2i(marker.x, row), occupied)
		if alternate.size() >= 2 and (route.size() < 2 or alternate.size() < route.size()):
			route = alternate
	var step_budget := mini(int(enemy.get("ap", 0)), int(objective.get("breach_steps_per_phase", 1)))
	var traveled: Array[Vector2i] = [start]
	for step in range(1, mini(route.size(), step_budget + 1)):
		if _is_cell_occupied(route[step], -1, enemy_index):
			break
		enemy["position"] = route[step]
		traveled.append(route[step])
		_trigger_overwatch(enemy_index)
		if battle_ended or int(enemy.get("hp", 0)) <= 0 or _containment_breached():
			break
	if traveled.size() > 1 and not battle_ended and int(enemy.get("hp", 0)) > 0:
		var ekey := "e%d" % enemy_index
		if _unit_tokens.has(ekey):
			_visual_move_token(ekey, traveled, enemy)
	enemy["ap"] = 0
	enemy_units[enemy_index] = enemy

func _enemy_containment_support(enemy_index: int) -> void:
	var enemy := enemy_units[enemy_index]
	var subtype := str(enemy.get("enemy_subtype", "grunt")).to_lower()
	var reach := _subtype_attack_range(subtype, str(enemy.get("enemy_theme", "")), str(enemy.get("visual_asset", "")))
	var target := _enemy_engagement_target(enemy_index, subtype, reach)
	if target >= 0 and int(enemy.get("ap", 0)) > 0:
		var offset := _cell_position(player_units[target]) - _cell_position(enemy)
		if absi(offset.x) + absi(offset.y) <= reach:
			_enemy_attack(enemy_index, target, subtype)
	enemy["ap"] = 0

func _containment_breached() -> bool:
	return preload("res://scripts/containment_objective.gd").breached(enemy_units, objective)

func _defense_zone_breached() -> bool:
	var zone := _BFScript.defense_zone_cells(objective["cell"])
	for enemy in enemy_units:
		if int(enemy.get("hp", 0)) > 0 and _cell_position(enemy) in zone:
			return true
	return false

func _advance_defense_breacher(enemy_index: int) -> bool:
	var enemy := enemy_units[enemy_index]
	var start := _cell_position(enemy)
	var occupied := _enemy_known_occupied_cells(enemy_index)
	var best_route: Array[Vector2i] = []
	for cell in _BFScript.defense_zone_cells(objective["cell"]):
		if _battlefield.is_wall(cell) or cell in occupied:
			continue
		var route: Array[Vector2i] = _battlefield.find_path(start, cell, occupied)
		if route.size() >= 2 and (best_route.is_empty() or route.size() < best_route.size()):
			best_route = route
	var steps := mini(int(enemy.get("ap", 0)), best_route.size() - 1)
	var traveled: Array[Vector2i] = [start]
	for index in range(1, steps + 1):
		var destination := best_route[index]
		if _is_cell_occupied(destination, -1, enemy_index):
			break
		enemy["position"] = destination
		traveled.append(destination)
		_trigger_overwatch(enemy_index)
		if battle_ended or int(enemy.get("hp", 0)) <= 0 or _defense_zone_breached():
			break
	if traveled.size() == 1:
		return false
	enemy["ap"] = 0
	var key := "e%d" % enemy_index
	if _unit_tokens.has(key) and not battle_ended and int(enemy.get("hp", 0)) > 0:
		_visual_move_token(key, traveled, enemy)
	return true

func _enemy_hit_chance(enemy_index: int, target_index: int, attack_type: String, base_hit: float) -> float:
	var enemy := enemy_units[enemy_index]
	var target := player_units[target_index]
	# One point of supported aim has the same two-point weight as player aim.
	var command_bonus := 2.0 if attack_type == "FIRE" and _linked_enemy_commander(enemy_index) >= 0 else 0.0
	var defense := int(target.get("defense", 4))
	var cover := _cover_hit_penalty(enemy, target, attack_type)
	var chance := clampf(base_hit + command_bonus - defense * 3.0 - cover, 10.0, 90.0)
	return chance - GUARD_HIT_PENALTY if target_index in defend_indices else chance


func _present_toxin_release(enemy_index: int, cell: Vector2i) -> void:
	if not visual_mode or not _is_enemy_visible_to_player(enemy_index) \
			or bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		return
	var key := "e%d" % enemy_index
	var token = _unit_tokens.get(key)
	if not is_instance_valid(token):
		return
	var destination: Vector2 = _battlefield.cell_to_world(cell)
	token.play_action("fire", destination)
	if _player_visible_cells.has(cell):
		_battlefield.sync_environment_actor(_unit_tokens, key)
		var origin := _actor_effect_anchor(key, token.position - Vector2(0, token._sh * 0.55))
		_visual_fx.burst("toxin", origin, destination)
		_enemy_feedback_until = maxf(_enemy_feedback_until, elapsed_time + VisualFX.BALLISTIC_TRAIL_TIME)


func _enemy_attack(enemy_index: int, target_index: int, subtype: String, aim_point: Vector2 = Vector2.INF, suppress: bool = false, precision: bool = false) -> void:
	var enemy  := enemy_units[enemy_index] as Dictionary
	var target := player_units[target_index] as Dictionary
	var melee := _uses_enemy_melee(str(enemy.get("enemy_theme", "")), str(enemy.get("visual_asset", "")))
	var is_psi := subtype == "psi" and not melee

	var damage: int
	var base_hit: float
	match subtype:
		"grunt":     damage = 4; base_hit = 60.0   # pistol
		"heavy":     damage = 9; base_hit = 70.0   # shotgun — reliable up close
		"sniper":    damage = 11; base_hit = 82.0   # sniper rifle — high damage, accurate
		"elite":     damage = 7; base_hit = 70.0   # assault rifle
		"commander": damage = 7; base_hit = 68.0   # rifle
		"psi":       damage = 2; base_hit = 65.0
		_:           damage = 2; base_hit = 60.0

	if melee:
		damage += maxi(2, ceili(float(damage) / 4.0))

	var attack_type := "MELEE" if melee else ("PSI" if is_psi else "FIRE")
	if precision:
		base_hit += 4.0
		damage += 2
	var chance := _enemy_hit_chance(enemy_index, target_index, attack_type, base_hit)
	if target_index in defend_indices:
		damage = maxi(0, damage - GUARD_DAMAGE_REDUCTION)

	# Lunge animation toward target
	var ekey := "e%d" % enemy_index
	var pkey := "p%d" % target_index
	var visual_asset := str(enemy.get("visual_asset", ""))
	var firing_token = _unit_tokens.get(ekey)
	if visual_asset.is_empty() and is_instance_valid(firing_token):
		visual_asset = firing_token.visual_key
	var fire_effect := str(VisualFX.ACTOR_FIRE_EFFECTS.get(visual_asset, "")) if attack_type == "FIRE" else ""
	var enemy_audio := "psi" if is_psi else ("fire_sniper" if subtype == "sniper" else ("fire_pistol" if subtype == "grunt" else "fire"))
	if melee:
		enemy_audio = "melee"
	elif fire_effect == "rail":
		enemy_audio = "fire_laser"
	var target_hp_before := int(target.get("hp", 0))
	var target_impact_audio := _impact_audio_event(target)
	# A lethal reaction can remove the last observer before presentation starts.
	var reaction_visible := aim_point != Vector2.INF and turn_side == "player" \
		and player_units.any(func(observer: Dictionary): return _unit_can_see(observer, enemy))
	var explosive_impact := attack_type == "FIRE" and (
		visual_asset == VisualFX.EXPLOSIVE_THROWER or fire_effect == "rocket")
	var present_attack := func(hit: bool, amount: int, lethal: bool, psi_stress := 0):
		var recipient = _unit_tokens.get(pkey)
		var token = _unit_tokens.get(ekey)
		var can_animate := visual_mode and is_instance_valid(token) and is_instance_valid(recipient) \
			and not bool(handoff.get("accessibility", {}).get("reduced_motion", false))
		var native_melee: bool = melee and can_animate and not token.model_body_visible \
			and VisualFX.ENEMY_MELEE_CONTACT_TIMES.has(visual_asset)
		var delayed_attack := attack_type == "FIRE" or is_psi or native_melee
		# Reserve the first impact too, even when it is a shot and the contact attack comes later.
		var ordered_impact := native_melee or (turn_side == "enemy" and can_animate and enemy_units.any(
			func(unit: Dictionary): return VisualFX.ENEMY_MELEE_CONTACT_TIMES.has(str(unit.get("visual_asset", "")))))
		var pending_damage := mini(amount, target_hp_before) if hit and (delayed_attack or ordered_impact) \
			and can_animate and is_inside_tree() else 0
		if hit and visual_mode and is_instance_valid(recipient) and recipient.has_method("displayed_hp"):
			# The phase can resolve several attacks before the next HUD sync.
			recipient.unit_data["hp"] = int(target.hp)
		if pending_damage > 0:
			recipient.pending_impact_damage += pending_damage
		var release_health := func():
			if pending_damage > 0 and is_instance_valid(recipient):
				recipient.pending_impact_damage -= pending_damage
				recipient.queue_redraw()
				if is_instance_valid(_hud):
					_hud.queue_redraw()
		var present := func(source_visible: bool, animate_feedback: bool):
			var impact_delay := 0.0
			if source_visible:
				impact_delay = _visual_attack(ekey, pkey, attack_type, "", aim_point, hit, ordered_impact)
			if turn_side == "enemy" and animate_feedback:
				var beat := impact_delay + (VisualFX.BALLISTIC_TRAIL_TIME - VisualFX.BALLISTIC_TRAVEL_TIME \
					if attack_type == "FIRE" else ENEMY_FEEDBACK_BEAT)
				if lethal and pending_damage > 0 and _player_alive_count() == 0:
					beat += FINAL_IMPACT_BEAT
				_enemy_feedback_until = maxf(_enemy_feedback_until, elapsed_time + beat)
			if not explosive_impact:
				CombatSignals.audio_event.emit(enemy_audio)
			var impact := func():
				release_health.call()
				if native_melee and impact_delay > 0.0 and is_instance_valid(token) and is_instance_valid(recipient):
					var contact := _actor_effect_anchor(pkey, recipient.position - Vector2(0, recipient._sh * 0.5))
					var strike := _actor_effect_anchor(ekey, token.position - Vector2(0, token._sh * 0.55))
					_visual_fx.burst("melee", strike, contact)
				if explosive_impact and source_visible:
					CombatSignals.audio_event.emit("explosion_small")
				if is_instance_valid(recipient):
					_play_unit_hit(pkey, recipient, mini(amount, target_hp_before), hit)
					if psi_stress > 0 and not lethal:
						_show_support_feedback(target_index, "+%d STRESS" % psi_stress, Color(0.85, 0.65, 1.0))
					if lethal:
						recipient.play_death()
						if visual_mode:
							recipient.show()
				CombatSignals.audio_event.emit(target_impact_audio if hit else "miss")
				if ordered_impact:
					_finish_enemy_impact(pkey)
				if aim_point != Vector2.INF and lethal and pending_damage > 0 \
						and turn_side == "ended" and _player_alive_count() == 0:
					create_tween().tween_callback(_end_combat.bind("defeat")).set_delay(FINAL_IMPACT_BEAT)
			if native_melee and impact_delay > 0.0 and animate_feedback and is_inside_tree():
				_present_at_melee_contact(ekey, impact_delay, impact)
			elif delayed_attack and impact_delay > 0.0 and animate_feedback and is_inside_tree():
				create_tween().tween_callback(impact).set_delay(impact_delay)
			else:
				impact.call()
		var after_move := func():
			var source_visible := _is_enemy_visible_to_player(enemy_index)
			if aim_point != Vector2.INF and turn_side == "player":
				# Reaction fire can occur before the movement's fog refresh.
				source_visible = reaction_visible
			var animate_feedback := can_animate and source_visible and is_instance_valid(recipient)
			if not ordered_impact and (turn_side == "enemy" or reaction_visible) and (attack_type == "FIRE" or is_psi) \
					and animate_feedback and is_inside_tree():
				# Share the queue with weapons, but group brief PSI pulses more tightly.
				var delay := _enemy_ranged_delay
				var spacing := ENEMY_SHOT_SPACING * (0.5 if is_psi else 1.0)
				_enemy_ranged_delay = minf(delay + spacing, ENEMY_MAX_SHOT_DELAY)
				if delay > 0.0:
					# Keep the phase open while the queued shot is waiting to start.
					if turn_side == "enemy":
						_enemy_feedback_until = maxf(_enemy_feedback_until, elapsed_time + delay + VisualFX.BALLISTIC_TRAIL_TIME)
					create_tween().tween_callback(present.bind(source_visible, animate_feedback)).set_delay(delay)
					return
			present.call(source_visible, animate_feedback)
		var start_presentation := func():
			var cancel := func():
				release_health.call()
				if ordered_impact:
					_finish_enemy_impact(pkey)
			if is_instance_valid(token) and token.has_method("after_move"):
				if ordered_impact or pending_damage > 0:
					token.after_move(after_move, cancel)
				else:
					token.after_move(after_move)
			else:
				after_move.call()
		if ordered_impact:
			_queue_enemy_impact(pkey, start_presentation)
		else:
			start_presentation.call()

	if randf() * 100.0 >= chance:
		_log_event("%s misses %s." % [str(enemy.get("name","?")), str(target.get("name","?"))])
		present_attack.call(false, 0, false)
		return

	if precision and randf() < 0.30:
		damage *= 2
		_log_event("Precision critical hit.")
	_apply_hp_damage(target, damage)
	var hp_loss := target_hp_before - int(target.hp)
	if suppress and int(target.hp) > 0:
		var statuses: Array = target.get("status_effects", [])
		if "suppressed" not in statuses:
			statuses.append("suppressed")
		target["status_effects"] = statuses
		_log_event("%s suppressed: movement reduced for the next turn." % str(target.get("name", "Agent")))
	if _uses_enemy_melee(str(enemy.get("enemy_theme", ""))) and damage > 0 and int(target.hp) > 0 and str(target.get("asset_id", "")).is_empty() \
			and not target.get("starver_infected", false) \
			and randf() < float(_mission_data().get("starver_bite_chance", 0.0)):
		target["starver_infected"] = true
		_log_event("%s contracted Starving infection." % str(target.name))
	var psi_stress := 0
	if is_psi:
		var before := int(target.get("stress", 0))
		target["stress"] = mini(100, before + 22)
		psi_stress = int(target.stress) - before
		_log_event("%s PSI-blasts %s: -%d HP +%d stress." % [
				str(enemy.get("name","?")), str(target.get("name","?")), hp_loss, psi_stress])
	else:
		target["stress"] = mini(100, int(target.get("stress", 0)) + 5)
		var attack_message := "%s bites %s for %d." if melee else "%s hits %s for %d."
		_log_event(attack_message % [
				str(enemy.get("name","?")), str(target.get("name","?")), hp_loss])
	player_units[target_index] = target

	var lethal := int(target.get("hp", 0)) <= 0
	present_attack.call(true, damage, lethal, psi_stress)
	CombatSignals.unit_attacked.emit(enemy_index, true, target_index, false, damage, true)
	if lethal:
		CombatSignals.unit_died.emit(target_index, false)

func _queue_enemy_impact(target_key: String, start: Callable) -> void:
	if _enemy_impact_queues.has(target_key):
		_enemy_impact_queues[target_key].append(start)
		return
	_enemy_impact_queues[target_key] = []
	start.call()

func _finish_enemy_impact(target_key: String) -> void:
	var queued: Array = _enemy_impact_queues[target_key]
	if queued.is_empty():
		_enemy_impact_queues.erase(target_key)
		return
	var next: Callable = queued.pop_front()
	next.call_deferred()

func _present_at_melee_contact(key: String, contact: float, impact: Callable) -> void:
	var player: AnimationPlayer = _battlefield.actor_animation_player(key)
	while is_instance_valid(player) and player.is_playing() and player.current_animation == "Melee" \
			and player.current_animation_position < contact:
		await get_tree().process_frame
	impact.call()

func _nearest_player_to(enemy: Dictionary) -> int:
	var ep := _cell_position(enemy)
	var best: int = -1
	var best_d: int = 99999
	for i in range(player_units.size()):
		if int(player_units[i].get("hp", 0)) <= 0: continue
		var tp := _cell_position(player_units[i])
		var d: int = absi(ep.x - tp.x) + absi(ep.y - tp.y)
		if d < best_d:
			best_d = d
			best   = i
	return best

func _player_known_occupied_cells() -> Array[Vector2i]:
	var occupied: Array[Vector2i] = []
	for i in range(player_units.size()):
		if i != active_player_index and int(player_units[i].get("hp", 0)) > 0:
			occupied.append(_cell_position(player_units[i]))
	for i in range(enemy_units.size()):
		if int(enemy_units[i].get("hp", 0)) > 0 and _is_enemy_visible_to_player(i):
			occupied.append(_cell_position(enemy_units[i]))
	return occupied


func _is_cell_occupied(cell: Vector2i, exclude_player: int, exclude_enemy: int) -> bool:
	for i in range(player_units.size()):
		if i == exclude_player: continue
		if int(player_units[i].get("hp", 0)) > 0 \
				and _cell_position(player_units[i]) == cell:
			return true
	for i in range(enemy_units.size()):
		if i == exclude_enemy: continue
		if int(enemy_units[i].get("hp", 0)) > 0 \
				and _cell_position(enemy_units[i]) == cell:
			return true
	return false

func _objective_total() -> int:
	if objective.get("type") == "defend":
		return int(objective.get("defend_turns_required", 4))
	var interactions := int(objective.get("progress_needed", 1))
	return interactions + int(objective.get("hold_turns_after_interaction", 0) > 0)


func _complete_mission() -> void:
	objective_completed = true
	objective_progress = _objective_total()
	turn_side   = "ended"
	status_line = "Relay destroyed. Mission complete." if objective.has("hold_until_turn") else "Mission complete."
	_log_event("── MISSION COMPLETE ──")
	_refresh_initiative()
	_sync_display()
	_end_combat("victory")

func _end_combat(outcome: String, failure_reason: String = "squad_eliminated") -> void:
	if outcome == "defeat":
		turn_side   = "ended"
		status_line = {
			"containment_breach": "Containment failed: a hostile crossed the marked breach zone.",
			"defense_breach": "Defense failed: a hostile entered the marked zone.",
		}.get(failure_reason, "Squad eliminated. Mission failed.")
		_log_event("── MISSION FAILED ──")
		_refresh_initiative()
		_sync_display()

	var casualties: Array = []
	for u: Dictionary in player_units:
		if int(u.get("hp", 0)) <= 0:
			casualties.append(str(u.get("name", "Agent")))
	var enemies_killed := enemy_units.size() - _enemy_alive_count()
	var agents: Array=[]
	var support: Array=[]
	for unit: Dictionary in player_units:
		var snapshot: Dictionary={"name":unit.name,"hp":int(unit.hp),"max_hp":int(unit.max_hp),"stress":int(unit.get("stress",0))}
		for metric in ["damage_dealt", "damage_taken", "kills", "actions_used", "objective_contribution", "ally_hp_restored"]:
			if unit.has(metric):
				snapshot[metric] = int(unit[metric])
		if not str(unit.get("asset_id","")).is_empty():
			snapshot["id"]=unit.asset_id
			if unit.has("missiles_remaining"):
				snapshot["missiles_remaining"] = int(unit.missiles_remaining)
			support.append(snapshot)
		else:
			snapshot["name"] = unit.get("campaign_name", unit.name)
			if unit.has("last_stand_hp"):
				snapshot["last_stand_hp"] = int(unit.last_stand_hp)
			if unit.get("starver_infected", false):
				snapshot["starver_infected"] = true
			if unit.has("rescued_allies"):
				snapshot["rescued_allies"] = unit.rescued_allies
			agents.append(snapshot)
	var result := {
		"session":handoff.get("session",{}),
		"agents":agents,"support":support,
		"initial_enemy_count":initial_enemy_count,
		"enemies_spawned_total":enemy_units.size(),
		"objective_completed":objective_completed,
		"objective_progress":objective_progress,
		"objective_total": _objective_total(),
		"turn_number":    turn_number,
		"casualties":     casualties,
		"enemies_killed": enemies_killed,
		"heavy_strike_used": heavy_strike_used,
		"fund_reward":    enemies_killed * 150 + (500 if outcome == "victory" else 0),
	}
	if outcome == "defeat":
		result["failure_reason"] = failure_reason
	_banner.show_banner(outcome, turn_number)
	CombatSignals.combat_ended.emit(outcome, result)
	_results.show_results(outcome, result, project_root, ipc_pipe_path, _audio)
	_results.visible = true
	battle_ended = true   # block all further sync / input processing

# ─── Data builders ────────────────────────────────────────────────────────────

func _spend_player_ap(unit: Dictionary, cost: int) -> void:
	var before := int(unit.get("ap", 0))
	unit["ap"] = maxi(0, before - cost)
	if unit.has("actions_used"):
		unit["actions_used"] += before - int(unit.ap)

func _apply_hp_damage(target: Dictionary, damage: int, attacker: Dictionary = {}) -> void:
	var before := int(target.get("hp", 0))
	target["hp"] = maxi(0, before - damage)
	if int(target.hp) == 0:
		target.erase("raider_overwatch")
	var lost := before - int(target.hp)
	if target.has("damage_taken"):
		target["damage_taken"] += lost
	if attacker.has("damage_dealt"):
		attacker["damage_dealt"] += lost
	if attacker.has("kills") and lost > 0 and int(target.hp) == 0:
		attacker["kills"] += 1

func _build_player_units() -> Array[Dictionary]:
	var squad_raw: Variant = handoff.get("squad", [])
	var squad: Array = squad_raw as Array if typeof(squad_raw) == TYPE_ARRAY else []
	var assets_raw: Variant = handoff.get("support_assets", [])
	var support_assets: Array = assets_raw as Array if typeof(assets_raw) == TYPE_ARRAY else []
	var units: Array[Dictionary] = []
	var deployment_upgrades: Array = handoff.get("combat_ui", {}).get("deployment_upgrades", [])
	heavy_strike_available = "heavy_strike" in deployment_upgrades
	if squad.is_empty() and support_assets.is_empty():
		units.append({"name": "ECHO",   "role": "samurai", "hp": 30, "max_hp": 30,
					  "stress": 20, "ap": 4, "defense": 5, "initiative": 18,
					  "position": Vector2i(2, 6), "kind": "player", "status_effects": []})
		units.append({"name": "VESPER", "role": "sniper",  "hp": 24, "max_hp": 24,
					  "stress": 10, "ap": 4, "defense": 3, "initiative": 20,
					  "position": Vector2i(2, 14), "kind": "player", "status_effects": []})
		return units
	for i in range(squad.size()):
		var raw: Variant = squad[i]
		if typeof(raw) != TYPE_DICTIONARY: continue
		var agent: Dictionary = raw as Dictionary
		var role   := str(agent.get("role", "agent")).to_lower()
		var row: int = mini(GRID_ROWS - 1, 1 + (i % maxi(1, GRID_ROWS / 2)) * 2)
		# Fallback defense/initiative by role when not supplied by handoff.
		var role_def_base: int = 4 + (2 if role == "samurai" else (-1 if role == "psi" else 0))
		var raw_n  : Variant = agent.get("name", null)
		var clean  : String  = str(raw_n).strip_edges() if raw_n != null else ""
		if clean == "":
			clean = role.to_upper().substr(0, 6) + "-%d" % (i + 1)
		# Carry the handoff action list so the HUD can show agent-specific buttons.
		var raw_actions: Variant = agent.get("available_actions", null)
		var agent_actions: Array[String] = []
		if typeof(raw_actions) == TYPE_ARRAY:
			for a: Variant in raw_actions as Array:
				agent_actions.append(str(a))
		if agent_actions.is_empty():
			# Sensible fallback by role if handoff omits the list.
			match role:
				"sniper": agent_actions = ["Move", "Defend", "Rifle Burst", "Pistol Shot", "Overwatch"]
				"psi":    agent_actions = ["Move", "Defend", "Mind Spike", "Psi Focus", "Pistol Shot"]
				_:        agent_actions = ["Move", "Defend", "Rifle Burst", "Pistol Shot", "Overwatch"]
		if heavy_strike_available and not heavy_strike_used:
			agent_actions.append("VTOL Heavy Strike")
		var legacy: Dictionary = handoff.get("resume_snapshot", {}).get("deployed_visuals", {}).get(clean, {})
		units.append({
			"name":              clean,
			"campaign_name":     str(raw_n) if raw_n != null else clean,
			"role":              role,
			"visual_asset":      str(agent.get("visual_asset", "")),
			"primary_visual":    str(agent.get("primary_visual", legacy.get("primary_weapon", ""))),
			"sidearm_visual":    str(agent.get("sidearm_visual", legacy.get("sidearm", ""))),
			"sidearm_action":    str(agent.get("sidearm_action", legacy.get("sidearm_action", ""))),
			"hp":                int(agent.get("hp", 30)),
			"max_hp":            maxi(1, int(agent.get("max_hp", agent.get("hp", 30)))),
			"stress":            int(agent.get("stress", 0)),
			"base_ap":           maxi(4, int(agent.get("action_points", 4))),
			"defense":           int(agent.get("defense", role_def_base)),
			"initiative":        int(agent.get("initiative", 20 + int(agent.get("level", 1)) * 2 - i)),
			"aim":               int(agent.get("aim", 5)),
			"psi":               int(agent.get("psi", 5)),
			"melee_power":       int(agent.get("melee_power", 0)),
			"vision_range":      maxi(BASE_VISION_RANGE, int(agent.get("vision_range", BASE_VISION_RANGE))),
			"position":          Vector2i(1, row),
			"kind":              "player",
			"status_effects":    [],
			"available_actions": agent_actions,
			"last_stand_dialogue": str(agent.get("last_stand_dialogue", "")),
			"size_scale":        clampf(float(agent.get("size_scale", 1.0)), 0.5, 5.0),
		})
		if agent.has("studio_profile"):
			units.back()["studio_profile"] = str(agent["studio_profile"])
	for j in range(support_assets.size()):
		var raw_asset: Variant = support_assets[j]
		if typeof(raw_asset) != TYPE_DICTIONARY: continue
		var asset: Dictionary = raw_asset as Dictionary
		var asset_type := str(asset.get("asset_type", "")).to_lower()
		var role := "robot" if asset_type in ["combat_robot", "support_robot"] or asset_type.ends_with("_robot") else "power_armor"
		var row_index := units.size()
		var row: int = mini(GRID_ROWS - 1, 1 + (row_index % maxi(1, GRID_ROWS / 2)) * 2)
		var raw_name: Variant = asset.get("name", null)
		var clean_name: String = str(raw_name).strip_edges() if raw_name != null else ""
		if clean_name == "" or clean_name.to_lower() == "null":
			clean_name = "SUPPORT-%d" % (j + 1)
		var raw_asset_actions: Variant = asset.get("actions", [])
		var asset_actions: Array[String] = []
		if typeof(raw_asset_actions) == TYPE_ARRAY:
			for action: Variant in raw_asset_actions as Array:
				asset_actions.append(str(action))
		if asset_actions.is_empty():
			if asset_type == "support_robot":
				asset_actions.assign(["Move", "Defend", "EMP Pulse", "Sensor Lock"])
			elif role == "robot":
				asset_actions.assign(["Move", "Defend", "Missile Salvo"])
			else:
				asset_actions.assign(["Move", "Defend", "Rifle Burst", "Servo Punch"])
		var hp := maxi(1, int(asset.get("hp", 24)))
		units.append({
			"name":              clean_name,
			"role":              role,
			"asset_type":        asset_type,
			"visual_asset":      str(asset.get("visual_asset", "")),
			"asset_id":          str(asset.get("id", "")),
			"hp":                hp,
			"max_hp":            maxi(hp, int(asset.get("max_hp", hp))),
			"stress":            0,
			"base_ap":           maxi(1, int(asset.get("action_points", 2))),
			"defense":           int(asset.get("defense", 6 if role == "robot" else 8)),
			"initiative":        int(asset.get("initiative", 16 - row_index)),
			"aim":               int(asset.get("aim", 5)),
			"melee_power":       int(asset.get("melee_power", 0)),
			"vision_range":      BASE_VISION_RANGE,
			"position":          Vector2i(1, row),
			"kind":              "player",
			"status_effects":    [],
			"available_actions": asset_actions,
			"size_scale":        (clampf(float(asset.get("size_scale",3.5)),0.5,5.0) if role == "robot" else 1.15),
		})
		if asset.has("missile_capacity"):
			var capacity := maxi(0, int(asset.missile_capacity))
			units[-1]["missiles_remaining"] = capacity
			if capacity == 0:
				asset_actions.erase("Missile Salvo")
	for unit: Dictionary in units:
		unit["ap"] = _player_turn_ap(unit)
		var actions: Array = unit.get("available_actions", [])
		actions.erase("Overwatch")
		if not _overwatch_weapon(unit).is_empty():
			actions.append("Overwatch")
		unit["damage_dealt"] = 0
		unit["damage_taken"] = 0
		unit["kills"] = 0
		unit["actions_used"] = 0
	return units

func _build_cover_nodes() -> Array[Dictionary]:
	var layout = preload("res://scripts/map_wall_layout.gd")
	var map_data := handoff.get("map", {}) as Dictionary
	return layout.cover_nodes(layout.geometry_for_map(map_data, project_root))

# Updated to match HudController's expected fields: name, is_enemy, active, hp, max_hp
func _refresh_initiative() -> void:
	initiative_entries = []
	var all_units: Array[Dictionary] = []
	for u: Dictionary in player_units:
		if int(u.get("hp", 0)) > 0: all_units.append(u)
	for enemy_index in range(enemy_units.size()):
		var e := enemy_units[enemy_index] as Dictionary
		if int(e.get("hp", 0)) > 0 and _is_enemy_visible_to_player(enemy_index): all_units.append(e)
	all_units.sort_custom(Callable(self, "_compare_unit_initiative"))
	for i in range(mini(8, all_units.size())):
		var unit: Dictionary = all_units[i]
		var is_enemy := str(unit.get("kind", "player")) == "enemy"
		var pidx := player_units.find(unit)
		var is_act := (not is_enemy and pidx == active_player_index and turn_side == "player") \
					or (is_enemy and i == 0 and turn_side == "enemy")
		initiative_entries.append({
			"name":     _unit_short_label(unit),
			"is_enemy": is_enemy,
			"active":   is_act,
			"hp":       int(unit.get("hp", 0)),
			"max_hp":   maxi(1, int(unit.get("max_hp", 1))),
		})

func _compare_unit_initiative(a: Dictionary, b: Dictionary) -> bool:
	return int(a.get("initiative", 0)) > int(b.get("initiative", 0))

func _unit_short_label(unit: Dictionary) -> String:
	if str(unit.get("kind", "player")) == "enemy":
		return str(unit.get("enemy_subtype", "grunt")).to_upper().substr(0, 8)
	return str(unit.get("name", "AGENT")).to_upper().split(" ")[0].substr(0, 8)

# ─── Query helpers ────────────────────────────────────────────────────────────

func _vision_range(unit: Dictionary) -> int:
	return _FOGScript.vision_range(unit)

func _unit_can_see(observer: Dictionary, target: Dictionary) -> bool:
	return _FOGScript.can_see(observer, target, func(origin: Vector2i, destination: Vector2i):
		return _battlefield.has_los(origin, destination, []))

func _update_player_visibility() -> void:
	_player_visible_cells = _FOGScript.visible_cells(player_units, GRID_COLS, GRID_ROWS,
		func(origin: Vector2i, destination: Vector2i):
			return _battlefield.has_los(origin, destination, []))
	for cell: Vector2i in _player_visible_cells:
		_explored_cells[cell] = true
	_battlefield.set_fog(_player_visible_cells, _explored_cells)
	for index in vehicle_units.size():
		var vehicle := vehicle_units[index]
		if vehicle.get("recovery_wreck", false):
			var token = _unit_tokens.get("v%d" % index)
			if is_instance_valid(token):
				token.visible = _explored_cells.has(_cell_position(vehicle))
	for prop: Node2D in _visual_obstacles:
		var prop_cell: Vector2i = prop.tactical_cell
		prop.visible = visual_quality > 0 and _explored_cells.has(prop_cell)
		prop.modulate = Color(1, 1, 1, 1.0 if _player_visible_cells.has(prop_cell) else 0.42)

func _is_enemy_visible_to_player(enemy_index: int) -> bool:
	if enemy_index < 0 or enemy_index >= enemy_units.size():
		return false
	var enemy := enemy_units[enemy_index] as Dictionary
	return _player_visible_cells.has(_cell_position(enemy))

func _visible_enemy_units_for_hud() -> Array[Dictionary]:
	var visible: Array[Dictionary] = []
	for index in range(enemy_units.size()):
		if _is_enemy_visible_to_player(index):
			visible.append(enemy_units[index])
	return visible

func _enemy_engagement_target(enemy_index: int, subtype: String, attack_range: int) -> int:
	var enemy := enemy_units[enemy_index]
	var commander_index := _linked_enemy_commander(enemy_index)
	if commander_index >= 0:
		var commander := enemy_units[commander_index]
		var focus := _select_visible_player_target(commander, "commander", _subtype_attack_range("commander"))
		if focus >= 0 and _unit_can_see(enemy, player_units[focus]):
			var offset := _cell_position(player_units[focus]) - _cell_position(enemy)
			if absi(offset.x) + absi(offset.y) <= attack_range:
				return focus
	return _select_visible_player_target(enemy, subtype, attack_range)

func _corporate_doctrine(theme: String) -> String:
	match theme:
		"corp_37", "corp_37_robot", "corp_37_power_armor":
			return "corp_37"
		"corp_samurai", "corp_samurai_robot", "corp_samurai_power_armor":
			return "corp_samurai"
	return ""

func _linked_enemy_commander(enemy_index: int) -> int:
	var enemy := enemy_units[enemy_index]
	var profile := _mission_data().get("tactical_profile", {}) as Dictionary
	var radius := float(profile.get("command_radius_cells", 0))
	var doctrine := _corporate_doctrine(str(enemy.get("enemy_theme", "")))
	if radius <= 0.0 or doctrine.is_empty() or enemy.get("enemy_subtype", "") == "commander":
		return -1
	var origin := _cell_position(enemy)
	var best := -1
	var best_distance := INF
	for index in range(enemy_units.size()):
		var candidate := enemy_units[index]
		if index == enemy_index or candidate.get("enemy_subtype", "") != "commander" \
				or int(candidate.get("hp", 0)) <= 0 or _corporate_doctrine(str(candidate.get("enemy_theme", ""))) != doctrine:
			continue
		var statuses: Array = candidate.get("status_effects", [])
		if "suppressed" in statuses or "stunned" in statuses or "panicked" in statuses:
			continue
		var position := _cell_position(candidate)
		var distance := origin.distance_to(position)
		if distance <= radius and distance < best_distance and _battlefield.has_los(origin, position, []):
			best = index
			best_distance = distance
	return best

func _select_visible_player_target(enemy: Dictionary, subtype: String, attack_range: int) -> int:
	var ep := _cell_position(enemy)
	var profile := _mission_data().get("tactical_profile", {}) as Dictionary
	var hunts_isolated := str(enemy.get("enemy_theme", "")).begins_with("raider")
	var best := -1
	var best_score := -INF
	var best_in_range := false
	for index in range(player_units.size()):
		var player := player_units[index] as Dictionary
		if not _unit_can_see(enemy, player):
			continue
		var position := _cell_position(player)
		var distance := absi(ep.x - position.x) + absi(ep.y - position.y)
		var in_range := distance <= attack_range
		var score := -float(distance) * float(profile.get("distance_weight", 1.0))
		if in_range and not profile.is_empty():
			var max_hp := int(player.get("max_hp", player.get("hp", 1)))
			if int(player.get("hp", 0)) < max_hp * 0.4:
				score += int(profile.get("wounded_weight", 0))
			var role := str(player.get("role", "")).to_lower()
			if role in ["psi", "sniper", "commander"]:
				score += int(profile.get("specialist_weight", 0))
			elif role in ["samurai", "assault", "heavy"]:
				score += int(profile.get("specialist_weight", 0)) * 0.5
		if hunts_isolated and in_range:
			var supported := false
			for ally_index in range(player_units.size()):
				if ally_index == index:
					continue
				var ally := player_units[ally_index] as Dictionary
				var gap := _cell_position(ally) - position
				if absi(gap.x) + absi(gap.y) <= 3 and _unit_can_see(enemy, ally):
					supported = true
					break
			if not supported:
				score += 10.0
		if in_range and subtype in ["sniper", "elite", "commander"]:
			# Prefer an available shot at an exposed target over a slightly closer guard.
			score -= 1.5 * int(player.get("defense", 4))
			if index in defend_indices:
				score -= 6.0
		if (in_range and not best_in_range) or (in_range == best_in_range and score > best_score):
			best_score = score
			best = index
			best_in_range = in_range
	return best

func _current_active_player() -> Dictionary:
	if active_player_index < 0 or active_player_index >= player_units.size():
		return {}
	return player_units[active_player_index] as Dictionary

func _current_target() -> Dictionary:
	if enemy_units.is_empty(): return {}
	if selected_target_index < 0 or selected_target_index >= enemy_units.size():
		selected_target_index = 0
	if int(enemy_units[selected_target_index].get("hp", 0)) <= 0 or not _is_enemy_visible_to_player(selected_target_index):
		for i in range(enemy_units.size()):
			if int(enemy_units[i].get("hp", 0)) > 0 and _is_enemy_visible_to_player(i):
				selected_target_index = i
				break
	if int(enemy_units[selected_target_index].get("hp", 0)) <= 0 or not _is_enemy_visible_to_player(selected_target_index):
		return {}
	return enemy_units[selected_target_index] as Dictionary

func _selected_target_validity() -> void:
	if enemy_units.is_empty(): selected_target_index = 0; return
	if selected_target_index < 0 or selected_target_index >= enemy_units.size() \
			or int(enemy_units[selected_target_index].get("hp", 0)) <= 0 \
			or not _is_enemy_visible_to_player(selected_target_index):
		for i in range(enemy_units.size()):
			if int(enemy_units[i].get("hp", 0)) > 0 and _is_enemy_visible_to_player(i):
				selected_target_index = i
				return

func _enemy_at_cell(cell: Vector2i) -> int:
	for i in range(enemy_units.size()):
		if int(enemy_units[i].get("hp", 0)) > 0 \
				and _is_enemy_visible_to_player(i) \
				and _cell_position(enemy_units[i]) == cell:
			return i
	return -1

func _assassination_target_index() -> int:
	if objective.get("type") != "assassination":
		return -1
	var priority := {"commander": 4, "elite": 3, "heavy": 2, "grunt": 1}
	var target := -1
	var best_priority := -1
	for index in range(mini(initial_enemy_count, enemy_units.size())):
		var rank := int(priority.get(enemy_units[index].get("enemy_subtype", ""), 0))
		if rank > best_priority:
			target = index
			best_priority = rank
	return target

func _assassination_objective_text() -> String:
	if objective_completed:
		return "PRIORITY TARGET NEUTRALIZED"
	var target := _assassination_target_index()
	if _is_enemy_visible_to_player(target):
		return "PRIORITY TARGET // %s" % str(enemy_units[target].get("name", "Identified hostile"))
	return "PRIORITY TARGET // Locate the target"

func _objective_interaction_available() -> bool:
	return not objective.has("hold_until_turn") and (not objective.get("once_per_turn", false) \
		or int(objective.get("last_interaction_turn", -1)) != turn_number)

func _elimination_objective_met() -> bool:
	var target := _assassination_target_index()
	if target >= 0 and int(enemy_units[target].get("hp", 0)) <= 0:
		objective_completed = true
		objective_progress = int(objective.get("progress_needed", 1))
		return true
	if objective.get("type", "") == "defend" or (objective.get("needs_marker", false) \
			and not str(objective.get("action_key", "")).is_empty()):
		return false
	var eliminated := _enemy_alive_count() == 0
	if eliminated and objective.get("type", "") == "containment":
		objective_completed = true
		objective_progress = int(objective.get("progress_needed", 1))
	return eliminated

func _enemy_alive_count() -> int:
	var c: int = 0
	for e: Dictionary in enemy_units:
		if int(e.get("hp", 0)) > 0: c += 1
	return c

func _player_alive_count() -> int:
	var c: int = 0
	for u: Dictionary in player_units:
		if int(u.get("hp", 0)) > 0: c += 1
	return c

func _active_unit_name() -> String:
	return str(_current_active_player().get("name", "Agent"))

func _cell_position(unit: Dictionary) -> Vector2i:
	var raw: Variant = unit.get("position", Vector2i.ZERO)
	if typeof(raw) == TYPE_VECTOR2I: return raw as Vector2i
	if typeof(raw) == TYPE_ARRAY:
		var arr := raw as Array
		if arr.size() >= 2: return Vector2i(int(arr[0]), int(arr[1]))
	return Vector2i.ZERO

func _log_event(line: String) -> void:
	combat_log.append(line)
	if combat_log.size() > 24:
		combat_log.remove_at(0)

# ─── Handoff accessors ────────────────────────────────────────────────────────

func _mission_data() -> Dictionary:
	var raw: Variant = handoff.get("mission", {})
	return raw as Dictionary if typeof(raw) == TYPE_DICTIONARY else {}

func _campaign_data() -> Dictionary:
	var raw: Variant = handoff.get("campaign", {})
	return raw as Dictionary if typeof(raw) == TYPE_DICTIONARY else {}

func _is_interior_map() -> bool:
	return _ENCScript.is_interior_map(_map_data())

func _decorative_vehicles(vehicles: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _is_interior_map(): return result
	for key: String in ["agent_vehicle", "enemy_vehicle"]:
		var vehicle := vehicles.get(key, {}) as Dictionary
		if not vehicle.is_empty(): result.append(vehicle)
	return result

func _add_recovery_wreck() -> void:
	if not visual_mode or not _battlefield.has_environment_model() or _is_interior_map():
		return
	if vehicle_units.any(func(vehicle: Dictionary): return vehicle.get("recovery_wreck", false)):
		return
	var art: String = {
		"sm_act1_recon": "vehicle_aerial_military_05_attack_hover_drone_crashed",
		"sm_act2_drone": "vehicle_aerial_military_09_electronic_warfare_drone_crashed",
	}.get(_mission_data().get("id", ""), "")
	if art.is_empty() or _battlefield._load_actor_scene("individual/" + art) == null:
		return
	var marker: Vector2i = objective.get("cell", Vector2i(-1, -1))
	if marker.x < 0:
		return
	var reserved: Array[Vector2i] = [marker]
	var cell: Vector2i = _battlefield.nearest_open_cell(marker, reserved)
	if cell.x < 0:
		return
	vehicle_units.append({
		"name": "Drone wreck", "role": "vehicle", "vehicle_key": art, "visual_asset": art,
		"position": cell, "recovery_wreck": true, "hp": 1, "max_hp": 1, "ap": 0,
	})

func _map_data() -> Dictionary:
	var raw: Variant = handoff.get("map", {})
	return raw as Dictionary if typeof(raw) == TYPE_DICTIONARY else {}

# ─── Text helpers ─────────────────────────────────────────────────────────────

func _draw_text(text: String, pos: Vector2, font_size: int, color: Color) -> void:
	draw_string(ThemeDB.fallback_font, pos, text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, color)

# Presentation adapters: no damage, AP, AI or mission result mutations here.
func _configure_visual_hud() -> void:
	if visual_mode and _hud.has_signal("quality_changed"):
		_hud.native_battlefield = _battlefield
	_hud.supported_actions = _ACTION_DEFS.keys()
	_hud.action_costs.clear()
	_hud.action_tooltips = {
		"First Aid": "1 AP. Restore up to 2 HP and stop bleeding on yourself or an adjacent ally.",
		"Psi Focus": "%d AP · Relieve up to %d stress per living squad member." % [
			_action_ap_cost("Psi Focus"), _ACTION_DEFS["Psi Focus"]["stress_relief"]],
	}
	for action: String in _ACTION_DEFS:
		var definition: Dictionary = _ACTION_DEFS[action]
		if definition["type"] not in ["MOVE", "SYSTEM"]:
			_hud.action_costs[action] = _action_ap_cost(action)
		if definition["type"] == "HEAL":
			_hud.action_tooltips[action] = "%d AP · Restore up to %d HP to this agent. Once per turn." % [
				_action_ap_cost(action), definition["heal"]]
		elif definition["type"] in ["FIRE", "FIRE_AOE", "MELEE", "PSI"]:
			var range_text := "%d tiles" % _action_range(action)
			if action == "VTOL Heavy Strike":
				range_text = "battlefield-wide"
			var tooltip := "%d AP · Range: %s · Base damage: %d" % [
				_action_ap_cost(action), range_text, _action_damage(action)]
			if definition["type"] == "MELEE":
				tooltip += " · Adds melee power / 3"
			if definition.has("aoe_radius"):
				tooltip += "\nBlast radius: %d tiles. Enemies take 1 less damage per tile from center (min. 1)." % definition["aoe_radius"]
			if definition.has("hit_bonus"):
				tooltip += " · +%d percentage points to hit" % definition["hit_bonus"]
			_hud.action_tooltips[action] = tooltip
	if not _hud.has_signal("quality_changed"): return
	_hud.unit_visuals = _unit_tokens
	_hud.mission_title = str(_mission_data().get("title", "TACTICAL INSERTION"))
	_hud.map_fallback_active = visual_mode and not _battlefield.has_environment_model()
	_hud.objective_text = str(_mission_data().get("objective_text", "Complete the objective"))
	_hud.quality = visual_quality
	_hud._quality_button.text = "QUALITY: " + ["LOW", "MEDIUM", "HIGH"][visual_quality]
	_hud.quality_changed.connect(_set_visual_quality)

func _set_visual_quality(level: int) -> void:
	var rebuild_depth := (visual_quality==0)!=(clampi(level,0,2)==0)
	visual_quality = clampi(level, 0, 2)
	if rebuild_depth and visual_mode and battle_started and not _battlefield.has_environment_model():
		_build_visual_obstacles()
		_update_visual_context()
		return
	if "quality" in _battlefield: _battlefield.quality = visual_quality
	_visual_fx.quality = visual_quality
	if is_instance_valid(_visual_lighting):
		_visual_lighting.quality = visual_quality
		_visual_lighting.visible = visual_quality>0
	for token: Node in _unit_tokens.values():
		if "visual_quality" in token: token.visual_quality = visual_quality
	for prop: Node2D in _visual_obstacles: prop.visible = visual_quality > 0
	if is_instance_valid(_hud) and "environment_depth_enabled" in _hud:
		_hud.environment_depth_enabled=environment_depth_enabled
		_hud.queue_redraw()
	var config := ConfigFile.new()
	config.load("user://combat_visual.cfg")
	config.set_value("graphics", "environment_depth",environment_depth_enabled)
	config.set_value("graphics", "quality", visual_quality)
	config.save("user://combat_visual.cfg")

func _build_visual_obstacles() -> void:
	for prop: Node2D in _visual_obstacles: prop.queue_free()
	_visual_obstacles.clear()
	if not visual_mode: return
	if _battlefield.has_environment_model(): return
	var path := str(_map_data().get("path", "")).to_lower()
	var depth = preload("res://scripts/environment_depth.gd").new() if environment_depth_enabled and visual_quality>0 else null
	if "--legacy-environment" in OS.get_cmdline_user_args() and environment_depth_enabled and visual_quality>0:
		depth=preload("res://scripts/environment_depth_legacy.gd").new()
		depth.prepare(map_texture,_battlefield,path)
	elif depth!=null: depth.prepare(map_texture,_battlefield,path,_asset_path(path))
	var seen: Dictionary = {}
	var render_walls: Array[Dictionary]=[]
	if _battlefield.top_down and depth!=null:
		var replacements: Array[Dictionary]=preload("res://scripts/environment_catalog.gd").art_walls(path)
		var replaced: Dictionary={}
		for entry: Dictionary in replacements:replaced[entry.source_object_id]=true
		for wall: Dictionary in cover_nodes:
			if not replaced.has(str(wall.get("wall_id",""))):render_walls.append(wall)
		render_walls.append_array(replacements)
	elif not _battlefield.top_down:render_walls.assign(cover_nodes)
	for wall: Dictionary in render_walls:
		var id := str(wall.get("wall_id", ""))
		if id.is_empty() or seen.has(id): continue
		seen[id] = true
		var prop := preload("res://scripts/visual_obstacle.gd").new()
		_units_layer.add_child(prop)
		prop.configure(wall, _battlefield, map_texture,depth)
		_visual_obstacles.append(prop)
	_battlefield.set_depth_props(_visual_obstacles)
	_battlefield.weather = "interior" if _is_interior_map() else ("dust" if "wasteland" in path else "rain")
	if is_instance_valid(_visual_lighting):_visual_lighting.free()
	_visual_lighting=preload("res://scripts/visual_lighting.gd").new()
	_map_root.add_child(_visual_lighting)
	_map_root.move_child(_visual_lighting,_units_layer.get_index())
	_visual_lighting.configure(map_texture,_battlefield,_battlefield.weather,path)
	_set_visual_quality(visual_quality)

func _update_prop_occlusion() -> void:
	if _visual_obstacles.is_empty(): return
	var bodies: Array[Rect2]=[]
	for key: String in _unit_tokens:
		var token: Node2D=_unit_tokens[key]
		if not token.has_method("_visible_body_rect") or int(token.unit_data.get("hp",0))<=0:continue
		var body: Rect2=token._visible_body_rect()
		bodies.append(Rect2(token.position+body.position,body.size))
	# Route ribbons remain visible through foreground props while previewing.
	for cell: Vector2i in _battlefield.path_cells:
		var point: Vector2=_battlefield.cell_to_world(cell)
		bodies.append(Rect2(point-Vector2(8,5),Vector2(16,10)))
	for prop: Node2D in _visual_obstacles: prop.update_occlusion_for_units(bodies)

func _update_visual_context() -> void:
	var active := _current_active_player()
	_update_prop_occlusion()
	_battlefield.precision_lock_cells.clear()
	if not _hud.has_signal("quality_changed"): return
	_hud.action_tooltips["Move"] = "Move up to %d tiles. Each tile costs 1 AP." % _player_move_budget(active)
	_hud.action_costs["Defend"] = 0 if active_player_index in defend_indices else _action_ap_cost("Defend")
	_hud.action_costs["Overwatch"] = 0 if active_player_index in overwatch_indices else _action_ap_cost("Overwatch")
	_hud.action_tooltips["Defend"] = "Drop guard without spending AP." if active_player_index in defend_indices else \
		"%d AP · +%d defense, −%d extra points to enemy hit chance, −%d base damage per hit. Ends when you move or at your next turn." % [
			_action_ap_cost("Defend"), GUARD_DEFENSE_BONUS, GUARD_HIT_PENALTY, GUARD_DAMAGE_REDUCTION,
		]
	if "First Aid" in active.get("available_actions", []):
		var patients := PackedStringArray()
		for ally: Dictionary in player_units:
			if not _first_aid_reachable(active, ally):
				continue
			var restored := _first_aid_amount(ally)
			var bleeding: bool = "bleeding" in ally.get("status_effects", [])
			if restored == 0 and not bleeding:
				continue
			var effect := PackedStringArray()
			if restored > 0:
				effect.append("+%d HP" % restored)
			if bleeding:
				effect.append("stop bleeding")
			patients.append("%s: %s" % [ally.get("name", "Agent"), ", ".join(effect)])
		_hud.action_tooltips["First Aid"] = ("%d AP · %s" % [_action_ap_cost("First Aid"), "\n".join(patients)]
			if not patients.is_empty() else "No injured or bleeding ally within one tile. No AP spent.")
	for action: String in active.get("available_actions", []):
		if _action_type(action) != "HEAL":
			continue
		var missing_hp := maxi(0, int(active.get("max_hp", 0)) - int(active.get("hp", 0)))
		if int(active.get("medical_utility_turn", 0)) == turn_number:
			_hud.action_tooltips[action] = "Medical utility already used this turn."
		elif missing_hp == 0:
			_hud.action_tooltips[action] = "Already at full HP. No AP spent."
		else:
			var heal_amount := mini(missing_hp, int(_ACTION_DEFS[action]["heal"]))
			_hud.action_tooltips[action] = "%d AP. Restore %d HP to this agent. Once per turn." % [
				_action_ap_cost(action), heal_amount]
	if "Psi Focus" in active.get("available_actions", []):
		var affected := _psi_focus_relief()
		var stress := 0
		for index: int in affected:
			stress += int(affected[index])
		var ap_recovery := _psi_focus_ap_recovery(affected)
		_hud.action_tooltips["Psi Focus"] = "%d AP · Relieve %d total stress · Recipients anywhere on the map: %d." % [
			_action_ap_cost("Psi Focus"), stress, affected.size()
		] if not affected.is_empty() else "No active allies need stress relief. No AP spent."
		if not ap_recovery.is_empty():
			var recovered_ap := 0
			var recipients := PackedStringArray()
			for index: int in ap_recovery:
				var amount := int(ap_recovery[index])
				recovered_ap += amount
				recipients.append("%s +%d" % [player_units[index].get("name", "Agent"), amount])
			_hud.action_tooltips["Psi Focus"] += "\nSquad AP next turn: +%d if stress stays at this level.\n%s" % [
				recovered_ap, ", ".join(recipients)]
	if "suppressed" in active.get("status_effects", []):
		_hud.action_tooltips["Move"] += " Suppressed: movement range reduced by up to 2 tiles until this turn ends."
	_hud.precision_targets.clear()
	for index in range(enemy_units.size()):
		var enemy := enemy_units[index]
		var lock: Array = enemy.get("precision_lock", [])
		if lock.size() != 3 or not _is_enemy_visible_to_player(index):
			continue
		var target_index := int(lock[0])
		var marked_cell := Vector2i(int(lock[1]), int(lock[2]))
		var reach := _subtype_attack_range(str(enemy.get("enemy_subtype", "")), str(enemy.get("enemy_theme", "")), str(enemy.get("visual_asset", "")))
		if _precision_target_valid(enemy, target_index, marked_cell, reach):
			_hud.precision_targets[target_index] = true
			_battlefield.precision_lock_cells[marked_cell] = true
	if _hud.precision_targets.has(active_player_index):
		_hud.action_tooltips["Move"] += " Precision lock: move off this tile or break line of sight."
	if objective.get("type", "") == "containment":
		_hud.objective_text = "HOLD // %s" % str(_mission_data().get("objective_text","Hold the breach zone"))
	elif objective.get("type", "") == "defend":
		_hud.objective_text = "HOLD %d/%d // Keep hostiles outside the marked zone." % [
			objective_progress, int(objective.get("defend_turns_required", 4))]
	elif objective.get("type", "") == "assassination":
		_hud.objective_text = _assassination_objective_text()
	elif objective.has("hold_until_turn") and not objective_completed:
		_hud.objective_text = "CHARGE ARMED // Enemy phases left: %d" % [
			maxi(0, int(objective["hold_until_turn"]) - turn_number)]
	elif not objective.get("phase_labels", []).is_empty() or (
			objective_progress > 0 and not objective_completed and objective.get("needs_marker", false)):
		_hud.objective_text = "%d/%d // %s" % [
			objective_progress, int(objective.get("progress_needed", 1)), str(objective.get("label", ""))]
		if turn_side == "player" and not objective_completed and not _objective_interaction_available():
			_hud.objective_text += " // NEXT TURN"
	else:
		_hud.objective_text = "%d/%d // %s" % [objective_progress, int(objective.get("progress_needed",1)), str(_mission_data().get("objective_text","Complete the objective"))]
	_hud.target_info = {}
	_hud.target_anchor_node = null
	if _gamepad_cell.x >= 0 and _enemy_at_cell(_gamepad_cell) < 0:
		return
	var target := _current_target()
	var atype := _action_type(selected_action)
	if turn_side != "player" or target.is_empty() or active.is_empty() or atype not in ["FIRE", "MELEE", "PSI", "FIRE_AOE"]: return
	var from := _cell_position(active)
	var to := _cell_position(target)
	var distance := absi(from.x-to.x)+absi(from.y-to.y)
	var rng := _action_range(selected_action)
	if rng == 0: rng = _role_attack_range(str(active.get("role", "")), selected_action)
	var los: bool = _battlefield.has_los(from,to,[])
	var chance := _player_hit_chance(active, target, atype, selected_action)
	_hud.target_info = target.duplicate()
	_hud.target_anchor_node = _unit_tokens.get("e%d" % selected_target_index,null)
	var portrait_key := str(target.get("name", "enemy"))
	var theme := str(target.get("enemy_theme", "generic"))
	var subtype := str(target.get("enemy_subtype", "grunt"))
	var visual_key := str(target.get("visual_asset", ""))
	var cache_key := "%s/%s/%s/%s" % [visual_key, theme, subtype, portrait_key]
	if not _visual_enemy_portraits.has(cache_key):
		var portrait: Texture2D
		if visual_key.is_valid_identifier():
			portrait = _load_tex("assets/ui/portraits/%s_portrait.png" % visual_key)
			if portrait == null:
				portrait = _load_tex("assets/units/%s_512.png" % visual_key)
			if portrait == null:
				portrait = _load_tex("assets/units/%s.png" % visual_key)
		var portrait_path := "assets/ui/portraits/enemy_%s_%02d.png" % [theme,(portrait_key.hash() & 0x7fffffff)%20+1]
		if portrait == null: portrait = _load_tex(portrait_path)
		if portrait == null: portrait = _load_tex("assets/ui/portraits/enemy_%s.png" % subtype)
		_visual_enemy_portraits[cache_key] = portrait
	_hud.target_info["portrait"] = _visual_enemy_portraits[cache_key]
	var cost := _action_ap_cost(selected_action)
	_hud.target_info["detail"] = "DISTANCE %d  //  RANGE %d  //  %d AP" % [distance, rng, cost]
	if not _unit_can_see(active, target):
		_hud.target_info["detail"] = "ALLY SPOTTED  //  %d/%d TILES  //  %d AP" % [distance, rng, cost]
	if distance > rng:
		_hud.target_info["chance_label"] = "OUT OF RANGE"
	elif not los and atype != "FIRE_AOE":
		_hud.target_info["chance_label"] = "LINE OF FIRE BLOCKED"
	elif int(active.get("ap", 0)) < cost:
		_hud.target_info["chance_label"] = "INSUFFICIENT AP"
	elif atype == "FIRE_AOE":
		var radius := int(_ACTION_DEFS[selected_action].get("aoe_radius", 2))
		_hud.target_info["chance_label"] = "AREA IMPACT // RADIUS %d" % radius
	else:
		var attack_label := "SHOT"
		match atype:
			"MELEE": attack_label = "MELEE"
			"PSI": attack_label = "PSI"
		var shot_label := "%s: %d %%" % [attack_label, int(chance)]
		if _cover_hit_penalty(active, target, atype) > 0:
			var open_chance := _player_hit_chance(active, target, atype, selected_action, true)
			var lost_points := int(open_chance - chance)
			if lost_points > 0:
				shot_label += " · COVER −%d" % lost_points
		_hud.target_info["chance_label"] = shot_label
		_hud.target_info["hp_loss_on_hit"] = mini(int(target.get("hp", 0)),
			_player_damage_on_hit(active, selected_action))

func _on_pointer_cell_hovered(cell: Vector2i) -> void:
	if _action_type(selected_action) != "FIRE_AOE":
		_visual_cell_hovered(cell)

func _preview_area_at_pointer(screen_point: Vector2) -> void:
	var no_cell := Vector2i(-1, -1)
	if _hud.blocks_map_input(screen_point):
		_visual_cell_hovered(no_cell)
		return
	var picked := _pick_map_unit(screen_point)
	if picked != null:
		var id := int(picked.get("unit_id"))
		_visual_cell_hovered(_cell_position(enemy_units[id]) if bool(picked.get("is_enemy")) and id >= 0 and id < enemy_units.size() else no_cell)
		return
	var world_point := get_viewport().get_canvas_transform().affine_inverse() * screen_point
	_visual_cell_hovered(_battlefield.world_to_cell(world_point) if _battlefield.battlefield_rect.has_point(world_point) else no_cell)

func _visual_cell_hovered(cell: Vector2i) -> void:
	if cell.x < 0 or cell.y < 0 or cell.x >= GRID_COLS or cell.y >= GRID_ROWS:
		var no_path: Array[Vector2i] = []
		_battlefield.show_path(no_path)
		_battlefield.show_blast_preview(Vector2i(-1, -1), 0)
		return
	if not battle_started or battle_ended or turn_side != "player": return
	var active := _current_active_player()
	if active.is_empty(): return
	var action_type := _action_type(selected_action)
	if action_type == "FIRE_AOE":
		var offset := cell - _cell_position(active)
		var visible_targets: Array[Vector2i] = []
		var blocked := _blast_block_reason(active, selected_action, cell, absi(offset.x) + absi(offset.y), true)
		if not blocked.is_empty():
			_battlefield.show_blast_preview(cell, -1, visible_targets, blocked)
			return
		var cost := _action_ap_cost(selected_action)
		var radius := int(_ACTION_DEFS[selected_action].get("aoe_radius", 2))
		var base_damage := _action_damage(selected_action)
		var visible_hp_loss := 0
		var visible_lethal_hits := 0
		for enemy in _visible_enemy_units_for_hud():
			if int(enemy.hp) <= 0:
				continue
			var target := _cell_position(enemy)
			var damage := _blast_damage(base_damage, radius, cell, target)
			if damage > 0:
				visible_targets.append(target)
				var hp := int(enemy.hp)
				visible_hp_loss += mini(damage, hp)
				visible_lethal_hits += int(damage >= hp)
		var label := "%d AP  /  %d VISIBLE  /  −%d HP" % [cost, visible_targets.size(), visible_hp_loss]
		if visible_lethal_hits > 0:
			label += "  /  KOs: %d" % visible_lethal_hits
		_battlefield.show_blast_preview(cell, radius, visible_targets, label)
		return
	if action_type != "MOVE": return
	var route: Array[Vector2i] = _battlefield.find_path(_cell_position(active), cell, _player_known_occupied_cells())
	if route.size() - 1 > _player_move_budget(active): route.clear()
	_battlefield.show_path(route, _move_cover_label(route[0], cell) if route.size() > 1 else "")
	_update_prop_occlusion()

func _move_cover_label(origin: Vector2i, destination: Vector2i) -> String:
	if not _player_visible_cells.has(destination):
		return ""
	var threats_with_los := 0
	var covered_threats := 0
	var leaves_cover := false
	for enemy in _visible_enemy_units_for_hud():
		var threat := _cell_position(enemy)
		if int(enemy.get("hp", 0)) <= 0 or not _battlefield.has_los(destination, threat, []):
			continue
		threats_with_los += 1
		if _battlefield.has_low_cover_toward(destination, threat):
			covered_threats += 1
		elif (not leaves_cover and _battlefield.has_los(origin, threat, [])
				and _battlefield.has_low_cover_toward(origin, threat)):
			leaves_cover = true
	if covered_threats > 0:
		return "LOW COVER %d/%d" % [covered_threats, threats_with_los]
	return "LEAVES COVER" if leaves_cover else ""

func _visual_unit_hovered(id: int, enemy: bool) -> void:
	if enemy and id >= 0 and id < enemy_units.size() and int(enemy_units[id].get("hp",0)) > 0:
		selected_target_index = id
		for key: String in _unit_tokens:
			if key.begins_with("e") and is_instance_valid(_unit_tokens[key]):
				_unit_tokens[key].set_targeted(key == "e%d" % id and _action_type(selected_action) in ["FIRE","MELEE","PSI","FIRE_AOE"])
		_update_visual_context()
		_hud.queue_redraw()

func _visual_move_token(key: String, route: Array[Vector2i], data: Dictionary) -> void:
	var tok = _unit_tokens[key]
	if not tok.has_method("move_route"):
		tok.move_to(_battlefield.cell_to_world(route[-1]), data)
		return
	var points: Array[Vector2] = []
	for cell in route.slice(1):
		points.append(_battlefield.cell_to_world(cell))
	tok.move_route(points,data)

func _visual_attack(attacker_key: String, target_key: String, action_type: String, action_name: String = "", aim_point: Vector2 = Vector2.INF, hit: bool = true, ordered_impact: bool = false) -> float:
	var impact_delay := VisualFX.BALLISTIC_TRAVEL_TIME if action_type == "FIRE" else 0.0
	if not _unit_tokens.has(attacker_key) or not _unit_tokens.has(target_key):
		return impact_delay
	var attacker = _unit_tokens[attacker_key]
	var target = _unit_tokens[target_key]
	var toward: Vector2 = target.position if aim_point == Vector2.INF else aim_point
	if not attacker.has_method("play_action"):
		attacker.attack_lunge(toward)
		return impact_delay
	var kind := "melee" if action_type == "MELEE" else ("psi" if action_type.begins_with("PSI") else "fire")
	if "Plasma" in action_name: kind = "plasma"
	elif action_name == "EMP Pulse": kind = "emp"
	elif action_name == "Sensor Lock": kind = "sensor_lock"
	elif action_name == "Rail Shot": kind = "rail"
	elif action_name == "Fire Spray": kind = "flame"
	elif action_name == "Precision Shot": kind = "precision"
	elif action_type == "FIRE" and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		var visual_asset := str(attacker.unit_data.get("visual_asset", ""))
		if visual_asset.is_empty():
			visual_asset = attacker.visual_key
		kind = VisualFX.ACTOR_FIRE_EFFECTS.get(visual_asset, kind)
	var a: Vector2 = attacker.position-Vector2(0,attacker._sh*0.55)
	var b: Vector2 = toward-Vector2(0,target._sh*0.5)
	if visual_mode and aim_point == Vector2.INF and action_type in ["FIRE", "PSI", "MELEE"] \
			and _battlefield.has_method("actor_body_center") and not target.model_body_visible:
		var native_center: Vector2 = _battlefield.actor_body_center(target_key)
		if native_center.is_finite():
			b = native_center
	var throwing := kind == "fire" and str(attacker.unit_data.get("visual_asset", "")) == VisualFX.EXPLOSIVE_THROWER
	if action_type == "FIRE" and bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		if throwing:
			_visual_fx.burst("explosion", b, b)
		return 0.0
	if action_name == "Servo Punch":
		if bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
			return 0.0
		if visual_mode and not attacker.model_body_visible:
			attacker.play_action("servo_punch", toward)
			return VisualFX.SERVO_PUNCH_CONTACT_TIME
		attacker.play_action("melee", toward)
		return 0.0
	var animation_action := "fire" if kind in VisualFX.BALLISTIC_KINDS else kind
	if action_name == "Shield Bash" and bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		return 0.0
	if visual_mode and not attacker.model_body_visible:
		var from_cell: Vector2i = _battlefield.world_to_cell(attacker.position)
		var aim_cell: Vector2i = _battlefield.world_to_cell(toward)
		var adjacent := animation_action == "fire" and from_cell.distance_squared_to(aim_cell) <= 1
		animation_action = _battlefield.weapon_animation_action(attacker_key, action_name, animation_action, adjacent)
	attacker.play_action(animation_action, toward)
	if action_name == "Shield Bash":
		# The target's regular hit response supplies the contact spark.
		if not attacker.model_body_visible:
			_battlefield.sync_environment_actor(_unit_tokens, attacker_key)
			return VisualFX.SHIELD_BASH_CONTACT_TIME
		return 0.0
	if kind in ["psi", "melee"] and _battlefield.has_method("actor_body_center") and not attacker.model_body_visible:
		_battlefield.sync_environment_actor(_unit_tokens, attacker_key)
		var native_origin: Vector2 = _battlefield.psi_origin_position(attacker_key) if kind == "psi" else Vector2.INF
		if not native_origin.is_finite():
			native_origin = _battlefield.actor_body_center(attacker_key)
		if native_origin.is_finite():
			a = native_origin
	if kind == "melee" and visual_mode and not attacker.model_body_visible \
			and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		var asset := str(attacker.unit_data.get("visual_asset", ""))
		impact_delay = VisualFX.ROBOT_RECRUIT_MELEE_CONTACT if asset.begins_with("robot_recruit_") \
			else float(VisualFX.ENEMY_MELEE_CONTACT_TIMES.get(asset, 0.0))
		if impact_delay > 0.0:
			_battlefield.sync_environment_actor(_unit_tokens, attacker_key)
			return impact_delay
	if kind in VisualFX.BALLISTIC_KINDS and visual_mode and _battlefield.has_environment_model():
		var sample_time := VisualFX.THROW_RELEASE_TIME if throwing else 0.22
		var muzzle: Vector2 = _battlefield.weapon_muzzle_position(attacker_key, _unit_tokens, sample_time)
		if muzzle.is_finite():
			a = muzzle
	if throwing:
		_visual_fx.burst("throw", a, b, VisualFX.THROW_RELEASE_TIME)
		return VisualFX.THROW_RELEASE_TIME + VisualFX.THROW_FLIGHT_TIME
	if kind == "psi" \
			and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
		var hive: bool = attacker.unit_data.get("visual_asset", "") == "enemy_mutant_19_hive_scarred"
		if hit:
			_visual_fx.burst("hive_strike" if hive else "psi_strike", a, b)
		else:
			_visual_fx.burst("hive_fizzle" if hive else "psi_fizzle", a, a.lerp(b, 0.72))
		return VisualFX.PSI_STRIKE_TRAVEL_TIME
	var shots := 3 if "Burst" in action_name else 1
	var shot_interval := 0.12
	var effect_kind := "knife" if animation_action == "knife_melee" else kind
	if ordered_impact and action_type == "FIRE" and effect_kind in ["fire", "precision"]:
		impact_delay = ORDERED_BULLET_TRAVEL
	var flight_time := impact_delay if action_type == "FIRE" else VisualFX.BALLISTIC_TRAVEL_TIME
	if kind == "rocket" and not hit:
		b = toward
	for shot in range(shots):
		_visual_fx.burst(effect_kind, a, b, float(shot) * shot_interval, flight_time, hit)
	return impact_delay + (shots - 1) * shot_interval

func _visual_self_effect(kind: String) -> void:
	_visual_player_effect(kind, active_player_index)

func _show_support_feedback(index: int, message: String, color: Color) -> void:
	var token = _unit_tokens.get("p%d" % index)
	if visual_mode and is_instance_valid(token):
		token._spawn_float_text(message, color)

func _visual_psi_focus(affected: Dictionary) -> void:
	if not visual_mode:
		return
	_visual_self_effect("psi")
	for index in affected:
		_show_support_feedback(index, "-%d STRESS" % affected[index], Color(0.85, 0.65, 1.0))
		if index == active_player_index:
			continue
		var ally = _unit_tokens.get("p%d" % index)
		if ally != null:
			var center := _actor_effect_anchor("p%d" % index, ally.position)
			_visual_fx.burst("psi", center, center)

func _visual_player_effect(kind: String, target_index: int) -> void:
	if not visual_mode: return
	var actor = _unit_tokens.get("p%d" % active_player_index)
	if actor == null:
		return
	var target = _unit_tokens.get("p%d" % target_index)
	var toward: Vector2 = target.position if target != null and target != actor else Vector2.ZERO
	actor.play_action(kind, toward)
	if kind != "cover" and target != null:
		var destination: Vector2 = target.position
		if kind in ["heal", "psi"]:
			destination = _actor_effect_anchor("p%d" % target_index, destination)
		var origin := destination
		if kind == "heal" and target != actor and not bool(handoff.get("accessibility", {}).get("reduced_motion", false)):
			origin = _actor_effect_anchor("p%d" % active_player_index, actor.position)
		_visual_fx.burst(kind, origin, destination)

func _actor_effect_anchor(key: String, fallback: Vector2) -> Vector2:
	if _battlefield != null and _battlefield.has_method("actor_body_center"):
		var center: Vector2 = _battlefield.actor_body_center(key)
		if center.is_finite():
			return center
	return fallback

func _toggle_visual_interface() -> void:
	if not battle_started or battle_ended: return
	var premium: bool = not _hud.has_signal("quality_changed")
	_hud_layer.remove_child(_hud)
	_hud.queue_free()
	_hud = preload("res://scripts/visual_hud.gd").new() if premium else _HUDScript.new()
	_hud_layer.add_child(_hud)
	_hud.set_anchors_preset(Control.PRESET_TOP_LEFT)
	_fit_hud_viewport()
	_configure_visual_hud()
	_sync_display()

func _unhandled_key_input(event: InputEvent) -> void:
	# The map root does not take GUI focus; route global tactical shortcuts here.
	_gui_input(event)

func _unhandled_input(event: InputEvent) -> void:
	if battle_ended or not event is InputEventJoypadButton or not event.pressed:
		return
	if event.button_index == JOY_BUTTON_A and not battle_started:
		_confirm_tactical_action("GAMEPAD")
		get_viewport().set_input_as_handled()
		return
	if not battle_started or turn_side != "player":
		return
	match event.button_index:
		JOY_BUTTON_A:
			if not _hud.gamepad_action.is_empty():
				_hud.close_gamepad_actions(true)
			elif pending_retreat_confirmation or pending_end_turn_confirmation:
				_confirm_tactical_action("GAMEPAD")
			elif _gamepad_cell.x >= 0:
				_on_cell_clicked(_gamepad_cell, true)
		JOY_BUTTON_X:
			if _hud.gamepad_action.is_empty() and not pending_end_turn_confirmation and not pending_retreat_confirmation:
				_clear_gamepad_cursor()
				_hud.step_gamepad_action(0)
			else:
				_hud.close_gamepad_actions()
		JOY_BUTTON_DPAD_UP:
			if _hud.gamepad_action.is_empty():
				_move_gamepad_cursor(Vector2i.UP)
			else:
				_hud.step_gamepad_action(-1)
		JOY_BUTTON_DPAD_DOWN:
			if _hud.gamepad_action.is_empty():
				_move_gamepad_cursor(Vector2i.DOWN)
			else:
				_hud.step_gamepad_action(1)
		JOY_BUTTON_DPAD_LEFT:
			_move_gamepad_cursor(Vector2i.LEFT)
		JOY_BUTTON_DPAD_RIGHT:
			_move_gamepad_cursor(Vector2i.RIGHT)
		JOY_BUTTON_RIGHT_SHOULDER:
			_hud.close_gamepad_actions()
			_clear_gamepad_cursor()
			_cycle_active_unit()
		JOY_BUTTON_LEFT_STICK:
			_frame_squad()
		JOY_BUTTON_Y:
			_hud.close_gamepad_actions()
			_execute_action("END TURN")
		JOY_BUTTON_B:
			if not _hud.gamepad_action.is_empty():
				_hud.close_gamepad_actions()
				get_viewport().set_input_as_handled()
				return
			if not pending_end_turn_confirmation and not pending_retreat_confirmation:
				if _gamepad_cell.x < 0:
					return
				_clear_gamepad_cursor()
				get_viewport().set_input_as_handled()
				return
			_cancel_tactical_confirmation()
		_:
			return
	_hud.gamepad_hints = true
	_hud.queue_redraw()
	get_viewport().set_input_as_handled()

func _move_gamepad_cursor(step: Vector2i) -> void:
	if not _hud.gamepad_action.is_empty():
		return
	var active := _current_active_player()
	if active.is_empty() or _battlefield == null:
		return
	var origin := _cell_position(active) if _gamepad_cell.x < 0 else _gamepad_cell
	_gamepad_cell = (origin + step).clamp(Vector2i.ZERO, Vector2i(GRID_COLS - 1, GRID_ROWS - 1))
	_camera.force_update_scroll()
	var point: Vector2 = _battlefield.get_global_transform_with_canvas() * _battlefield.cell_to_world(_gamepad_cell)
	var bounds: Rect2 = _hud.board_cursor_bounds()
	var visible_point := point.clamp(bounds.position, bounds.end)
	if visible_point != point:
		_camera.position += (point - visible_point) / _camera.zoom
		_camera.force_update_scroll()
	_battlefield.hovered_cell = _gamepad_cell
	_visual_cell_hovered(_gamepad_cell)
	if _action_type(selected_action) in ["FIRE", "MELEE", "PSI", "FIRE_AOE"]:
		_preview_gamepad_target()
	_battlefield.queue_redraw()

func _preview_gamepad_target() -> void:
	var target := _enemy_at_cell(_gamepad_cell)
	if target >= 0:
		_visual_unit_hovered(target, true)
		return
	selected_target_index = -1
	for key: String in _unit_tokens:
		if key.begins_with("e") and is_instance_valid(_unit_tokens[key]):
			_unit_tokens[key].set_targeted(false)
	_update_visual_context()
	_hud.queue_redraw()

func _clear_gamepad_cursor() -> void:
	if _gamepad_cell.x < 0:
		return
	_gamepad_cell = Vector2i(-1, -1)
	if _battlefield != null:
		_battlefield.hovered_cell = _gamepad_cell
		_visual_cell_hovered(_gamepad_cell)
		_battlefield.queue_redraw()

func _cancel_tactical_confirmation() -> bool:
	if not pending_end_turn_confirmation and not pending_retreat_confirmation:
		return false
	pending_end_turn_confirmation = false
	pending_retreat_confirmation = false
	status_line = "Confirmation cancelled."
	_sync_display()
	return true

func _confirm_tactical_action(source: String) -> void:
	if battle_ended:
		return
	if not battle_started:
		_start_combat(source)
	elif turn_side != "player":
		return
	elif pending_retreat_confirmation:
		_clear_gamepad_cursor()
		_execute_action("RETREAT")
	elif pending_end_turn_confirmation:
		_clear_gamepad_cursor()
		_end_player_turn()
	elif _action_type(selected_action) in ["FIRE", "MELEE", "PSI", "FIRE_AOE", "PSI_HEAL", "HEAL"]:
		_resolve_selected_attack()

func _fit_hud_viewport() -> void:
	if is_instance_valid(_banner):_banner.size=size
	if _hud.has_method("fit_viewport"):
		_hud.fit_viewport(size)
	else:
		_hud.scale = Vector2.ONE
		_hud.size = size
		_hud.position = Vector2.ZERO
		_hud._reposition_buttons()

func _activate_player_from_portrait(index: int) -> void:
	_clear_squad_cutaway()
	active_player_index = index
	pending_end_turn_confirmation = false
	var unit := player_units[index] as Dictionary
	selected_action = "Move" if "Move" in unit.get("available_actions",[]) else "MOVE"
	var ap := int(unit.get("ap",0))
	status_line = "%s — your move (%d AP)." % [unit.get("name","Agent"),ap] if ap > 0 else "%s: no AP remaining this turn." % unit.get("name","Agent")
	if _camera != null: _camera.position = _battlefield.cell_to_world(_cell_position(unit))
	_refresh_initiative()
	_sync_display()

func _pick_map_unit(screen_point: Vector2) -> Node2D:
	# In Move, a highlighted destination takes priority over a silhouette
	# extending from another cell. The battlefield handles the ground click.
	if turn_side == "player" and _action_type(selected_action) == "MOVE":
		var world_point := get_viewport().get_canvas_transform().affine_inverse() * screen_point
		var cell: Vector2i = _battlefield.world_to_cell(world_point)
		if _battlefield.battlefield_rect.has_point(world_point) and cell in _battlefield.move_range_cells:
			return null
	if visual_mode:
		var native_pick: Node2D = _battlefield.pick_native_combatant(screen_point)
		if native_pick != null:
			return native_pick
	var nearest: Node2D = null
	var nearest_distance := INF
	for key: String in _unit_tokens:
		var token = _unit_tokens[key]
		if not is_instance_valid(token) or not token.has_method("hit_test_screen"): continue
		if not token.is_visible_in_tree() or not token.model_body_visible: continue
		if not token.hit_test_screen(screen_point): continue
		var center: Vector2 = token.get_global_transform_with_canvas()*Vector2(0,-token._sh*0.5)
		var distance := center.distance_squared_to(screen_point)
		if distance < nearest_distance:
			nearest_distance = distance
			nearest = token
	return nearest
