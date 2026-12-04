extends Control
class_name PhaseBanner
## Animated turn-change announcement that slides in from the top, holds, then
## slides out.  CombatRoot calls show_banner(side, turn_number).

const NEON       := Color(0.10, 0.95, 0.72, 1.0)
const ENEMY_COL  := Color(1.00, 0.34, 0.30, 1.0)
const TEXT       := Color(0.84, 0.95, 0.92, 1.0)
const WARN       := Color(1.00, 0.72, 0.22, 1.0)

const HOLD_DURATION  := 1.3
const SLIDE_DURATION := 0.28
const PANEL_HEIGHT := 38.0
const PANEL_TOP := 74.0

var _label_text : String = ""
var _label_col  : Color  = NEON
var _bar_col    : Color  = NEON
var _slide_progress := 0.0:
	set(value):
		_slide_progress = value
		queue_redraw()
var _active     : bool   = false
var reduced_motion := false
var _transition: Tween

func _ready() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	get_viewport().size_changed.connect(queue_redraw)

func show_banner(side: String, turn_num: int) -> void:
	_active = true
	if side == "player":
		_label_text = "PLAYER TURN — %02d" % turn_num
		_label_col  = NEON
		_bar_col    = NEON
	elif side == "enemy":
		_label_text = "ENEMY TURN — %02d" % turn_num
		_label_col  = ENEMY_COL
		_bar_col    = ENEMY_COL
	else:
		match side:
			"victory": _label_text = "MISSION COMPLETE"
			"defeat": _label_text = "MISSION FAILED"
			_: _label_text = "COMBAT ENDED"
		_label_col = ENEMY_COL if side == "defeat" else WARN
		_bar_col = _label_col

	visible   = true
	if _transition:
		_transition.kill()
	_transition = create_tween()
	_slide_progress = 1.0 if reduced_motion else 0.0
	if not reduced_motion:
		_transition.tween_property(self, "_slide_progress", 1.0, SLIDE_DURATION) \
			.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_BACK)
	_transition.tween_interval(HOLD_DURATION)
	if not reduced_motion:
		_transition.tween_property(self, "_slide_progress", 0.0, SLIDE_DURATION) \
			.set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
	_transition.tween_callback(_on_slide_done)
	queue_redraw()

func _on_slide_done() -> void:
	visible = false
	_active = false

func dismiss() -> void:
	if _transition:
		_transition.kill()
	_on_slide_done()

func _draw() -> void:
	if not _active:
		return
	var viewport_size := get_viewport_rect().size
	var bw := minf(420.0, viewport_size.x * 0.30)
	var bh := PANEL_HEIGHT
	var bx := (viewport_size.x - bw) * 0.5
	var slide_y := lerpf(-bh - 8.0, PANEL_TOP, minf(_slide_progress, 1.0))
	# Shadow
	draw_rect(Rect2(bx + 4, slide_y + 4, bw, bh), Color(0, 0, 0, 0.55), true)
	# Panel
	draw_rect(Rect2(bx, slide_y, bw, bh), Color(0.02, 0.05, 0.08, 0.96), true)
	draw_rect(Rect2(bx, slide_y, bw, bh), _bar_col, false, 2.5)
	# Side accent lines
	draw_line(Vector2(bx - 24, slide_y + bh * 0.5),
			  Vector2(bx - 4,  slide_y + bh * 0.5), _bar_col, 2.0)
	draw_line(Vector2(bx + bw + 4,  slide_y + bh * 0.5),
			  Vector2(bx + bw + 24, slide_y + bh * 0.5), _bar_col, 2.0)
	# Text
	draw_string(ThemeDB.fallback_font,
			Vector2(bx, slide_y + bh * 0.5 + 6.0),
			_label_text, HORIZONTAL_ALIGNMENT_CENTER, bw, 18, _label_col)
