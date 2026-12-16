extends "res://scripts/unit_token.gd"
## Grounded art; genuine atlas frames only. Missing clips keep static source art.
const ANIMATION_CONTRACT = preload("res://scripts/unit_animation_contract.gd")
const HUMAN_HEIGHT_PER_TILE := 0.70
const PRESENTATION = preload("res://scripts/unit_presentation.gd")
const READABILITY_SHADER = preload("res://shaders/unit_readability.gdshader")
const GROUND_SHADOW_SHADER = preload("res://shaders/unit_ground_shadow.gdshader")
var _art_sprite: Sprite2D
var _art_material: ShaderMaterial
var _cast_shadow: Sprite2D
var _shadow_material: ShaderMaterial

var terrain_scale := 1.0
var reduced_motion := false
var visual_quality := 2
var model_body_visible := true
var native_health_top := 0.0
var native_health_lift := 0.0
var native_vehicle_health_world_y := INF
var native_target_local := Vector2.INF
var pending_impact_damage := 0
var model_action := "idle"
var model_action_direction := Vector2.ZERO
var model_action_sequence := 0
var visual_key := ""
var animation_root := ""
var atlas: Texture2D
var manifest: Dictionary = {}
var facing := 0
var facing_y_scale := 2.0
var clip := "idle"
var frame_time := 0.0
var frame_index := 0
var _moving: Tween
var _move_followups: Array[Dictionary] = []
var _death := false
var _art_rect := Rect2()
var _hit_image: Image
var _portrait_bounds_uv := Rect2(0,0,1,1)
var _active_bounds_uv := Rect2(0,0,1,1)
var _frame_bounds: Dictionary = {}
static var _atlas_cache: Dictionary = {}

func _ready() -> void:
	super._ready()
	add_to_group("combat_health_tokens")
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_art_material = ShaderMaterial.new()
	_art_material.shader = READABILITY_SHADER
	_shadow_material=ShaderMaterial.new()
	_shadow_material.shader=GROUND_SHADOW_SHADER
	_cast_shadow=Sprite2D.new()
	_cast_shadow.name="SilhouetteGroundShadow"
	_cast_shadow.centered=false
	_cast_shadow.region_enabled=true
	_cast_shadow.texture_filter=CanvasItem.TEXTURE_FILTER_LINEAR
	_cast_shadow.material=_shadow_material
	_cast_shadow.show_behind_parent=true
	add_child(_cast_shadow)
	_art_sprite = Sprite2D.new()
	_art_sprite.name = "ReadableArt"
	_art_sprite.centered = false
	_art_sprite.region_enabled = true
	_art_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_art_sprite.material = _art_material
	add_child(_art_sprite)

func configure_animation(key: String, root: String) -> void:
	root=root.simplify_path().trim_suffix("/")
	visual_key = key
	animation_root = root
	facing = 4 if is_enemy else 0
	manifest={};atlas=null;_frame_bounds={}
	var path := root.path_join("assets/combat_visual/animations/%s.json" % key)
	if _atlas_cache.has(path):
		var cached: Dictionary = _atlas_cache[path]
		manifest = cached.get("manifest", {})
		atlas = cached.get("atlas", null)
		_frame_bounds = cached.get("frame_bounds", {})
		return
	if FileAccess.file_exists(path):
		var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if raw is Dictionary:
			var texture_path:=root.path_join(str(raw.get("texture", ""))).simplify_path()
			var image: Image=null
			if texture_path.begins_with(root.simplify_path()+"/assets/combat_visual/animations/") and FileAccess.file_exists(texture_path):image=Image.load_from_file(texture_path)
			if ANIMATION_CONTRACT.valid(raw,image,root):
				manifest=raw
				atlas = ImageTexture.create_from_image(image)
				var frame_size: Array = manifest.get("frame_size",[256,256])
				_frame_bounds = _measure_atlas_bounds(image,Vector2i(int(frame_size[0]),int(frame_size[1])))
	_atlas_cache[path] = {"manifest": manifest, "atlas": atlas, "frame_bounds": _frame_bounds}

func play_action(action: String, toward: Vector2 = Vector2.ZERO) -> bool:
	if action != "move" and has_meta("route_segment"):
		remove_meta("route_segment")
	if not model_body_visible and (action != model_action or action not in ["idle", "move"]):
		model_action = action
		model_action_direction = toward - position if toward != Vector2.ZERO else Vector2.ZERO
		model_action_sequence += 1
	if toward != Vector2.ZERO:
		var delta := toward - position
		facing = posmod(int(round(atan2(delta.y * facing_y_scale, delta.x) / (TAU / 8.0))), 8)
	if not (manifest.get("animations", {}) as Dictionary).has(action): return false
	# Consecutive route cells keep the gait phase; only a new clip restarts it.
	if action==clip and bool(manifest.animations[action].get("loop",false)):return true
	clip = action
	frame_time = 0
	frame_index = 0
	return true

func sync_defend_pose(defending: bool) -> void:
	if has_defend == defending:
		return
	has_defend = defending
	if int(unit_data.get("hp", 0)) <= 0:
		return
	if defending:
		play_action("cover")
	elif (model_body_visible and clip == "cover") or (not model_body_visible and model_action == "cover"):
		play_action("idle")

var _impact_leaders: Array[Line2D] = []

func _process(delta: float) -> void:
	for leader in _impact_leaders:
		_sync_impact_leader(leader)
	var previous_time := _elapsed
	_elapsed += delta
	_pulse = sin(_elapsed * 3.0) * 0.5 + 0.5
	if model_body_visible and not manifest.is_empty() and atlas != null:
		var anim: Dictionary = (manifest.get("animations", {}) as Dictionary).get(clip, {})
		if not anim.is_empty():
			var rows: Array = anim.get("rows", [])
			if rows.size() == 8:
				var frames: Array = rows[facing]
				frame_time += delta
				var tick := int(frame_time * float(anim.get("fps", 8)))
				frame_index = tick % maxi(1, frames.size()) if bool(anim.get("loop", false)) else mini(tick, frames.size()-1)
				if tick >= frames.size() and not bool(anim.get("loop", false)) and not _death: play_action("idle")
	# Native meshes animate independently of their 2D tactical indicators.
	if model_body_visible or is_active or is_targeted or int(previous_time * 30.0) != int(_elapsed * 30.0):
		queue_redraw()

func set_active(active: bool) -> void:
	is_active = active
	queue_redraw()

func move_to(target_pos: Vector2, updated_data: Dictionary) -> void:
	move_route([target_pos], updated_data)

func move_route(points: Array[Vector2], updated_data: Dictionary) -> void:
	unit_data = updated_data.duplicate()
	_cancel_move()
	_moving = create_tween()
	_append_route(points)


func after_move(action: Callable, cancelled := Callable()) -> void:
	if is_moving():
		_move_followups.append({"action": action, "cancelled": cancelled})
	else:
		action.call()


func _flush_move_followups(stage: String) -> void:
	var followups := _move_followups.duplicate()
	_move_followups.clear()
	for followup: Dictionary in followups:
		var callback: Callable = followup[stage]
		if callback.is_valid():
			callback.call()


func _cancel_move() -> void:
	if _moving:
		_moving.kill()
	_flush_move_followups("cancelled")


func _exit_tree() -> void:
	_cancel_move()


func is_moving() -> bool:
	return _moving != null and _moving.is_running()


func withdraw_route(points: Array[Vector2], updated_data: Dictionary) -> void:
	unit_data = updated_data.duplicate()
	if not _moving or not _moving.is_running():
		_moving = create_tween()
	_moving.tween_interval(0.25)
	_append_route(points)


func _append_route(points: Array[Vector2]) -> void:
	for i in points.size():
		_moving.tween_callback(_play_route_step.bind(points,i))
		_moving.tween_property(self, "position", points[i], 0.13)
	_moving.tween_callback(play_action.bind("idle"))
	_moving.tween_callback(_flush_move_followups.bind("action"))
	var moving_role := str(unit_data.get("role", "")).to_lower()
	var moving_asset_type := str(unit_data.get("asset_type", "")).to_lower()
	if moving_role == "robot" or moving_asset_type.ends_with("_robot"):
		CombatSignals.audio_event.emit("move_robot")
	else:
		CombatSignals.audio_event.emit("move")

func _play_route_step(points: Array[Vector2], i: int) -> void:
	var target := points[i]
	if not model_body_visible:
		var before: Vector2 = position-get_meta("route_segment").start if i>0 and has_meta("route_segment") else Vector2.ZERO
		var after := points[i+1]-target if i+1<points.size() else Vector2.ZERO
		set_meta("route_segment",{"start":position,"end":target,"before":before,"after":after})
	if not play_action("move", target):
		# An incomplete atlas uses the static portrait between cells.
		clip = "move"

func attack_lunge(target_pos: Vector2) -> void:
	# Legacy API: no displacement masquerading as a character animation.
	play_action("fire", target_pos)

var _pending_hits := 0
var _pending_damage := 0
var _pending_misses := 0
const FEEDBACK_GROUP_WINDOW := 0.32
var _feedback_started := -INF
var _feedback_damage := 0
var _feedback_has_hit := false
var _feedback_misses := 0
var _feedback_label: Label

func play_hit(damage: int, hit: bool, impact_point := Vector2.INF) -> void:
	if _pending_hits + _pending_misses == 0:
		_flush_hit_feedback.call_deferred()
	if hit:
		_pending_hits += 1
		_pending_damage += damage
		play_action("hit")
		var kind := "impact_metal" if PRESENTATION.has_metal_impact(unit_data) else "impact_organic"
		var center := Vector2(0, -_sh * 0.5)
		if not model_body_visible:
			if native_target_local.is_finite():
				center = native_target_local
			elif native_health_top < 0.0:
				center.y = native_health_top * 0.5
		CombatSignals.fx_at.emit(kind, impact_point if impact_point.is_finite() else position + center)
	else:
		_pending_misses += 1

func _flush_hit_feedback() -> void:
	if _elapsed - _feedback_started > FEEDBACK_GROUP_WINDOW:
		_feedback_started = _elapsed
		_feedback_damage = 0
		_feedback_has_hit = false
		_feedback_misses = 0
	_feedback_damage += _pending_damage
	_feedback_has_hit = _feedback_has_hit or _pending_hits > 0
	_feedback_misses += _pending_misses
	var parts := PackedStringArray()
	var color := ENEMY_COL if _feedback_has_hit else TEXT
	if _feedback_has_hit:
		parts.append("-%d" % _feedback_damage)
	if _feedback_misses > 0:
		parts.append("MISS" if _feedback_misses == 1 else "MISS ×%d" % _feedback_misses)
	_pending_hits = 0
	_pending_damage = 0
	_pending_misses = 0
	if is_instance_valid(_feedback_label):
		_feedback_label.hide()
		_feedback_label.queue_free()
	_feedback_label = _create_float_text(" / ".join(parts), color)

func stop_at(cell_position: Vector2) -> void:
	_cancel_move()
	position = cell_position


func play_death() -> void:
	_death = true
	play_action("death")
	CombatSignals.audio_event.emit("death")

func _draw() -> void:
	var dead := displayed_hp() <= 0
	if dead and (not _death or clip != "death"):
		_art_sprite.hide()
		_cast_shadow.hide()
		return
	var rc := ENEMY_COL if is_enemy else Color(0.10,0.95,1.0)
	var footprint := cell_size.x * terrain_scale * 0.10 * minf(_visual_size_scale(),3.0) * TOKEN_PRESENTATION_SCALE
	_draw_grounding(footprint,rc)
	if is_active or is_targeted or has_defend or has_overwatch:
		var ring_color := Color(0.25, 1.0, 0.72) if is_targeted and not is_enemy else rc
		var radius := maxf(footprint,cell_size.x*0.21) if is_active or is_targeted else footprint
		var ring := PackedVector2Array([Vector2(0,-radius*0.5),Vector2(radius,0),Vector2(0,radius*0.5),Vector2(-radius,0),Vector2(0,-radius*0.5)])
		draw_colored_polygon(ring, Color(ring_color, 0.08))
		if is_active or is_targeted:
			draw_polyline(ring,Color(ring_color,0.12),10*_screen_pixel().x,true)
		draw_polyline(ring,Color(ring_color,0.9),2*_screen_pixel().x,true)
	var tex := sprite.texture if sprite != null else null
	if tex == null:
		_art_sprite.hide()
		_cast_shadow.hide()
		return
	var visible_height := _body_height()
	var source := Rect2(Vector2.ZERO, tex.get_size())
	var using_atlas := false
	_active_bounds_uv = _portrait_bounds_uv
	if atlas != null and not manifest.is_empty():
		var anim: Dictionary = (manifest.get("animations", {}) as Dictionary).get(clip, {})
		var rows: Array = anim.get("rows", [])
		if rows.size() == 8 and not (rows[facing] as Array).is_empty():
			var fs: Array = manifest.get("frame_size", [256,256])
			var fsize := Vector2(float(fs[0]), float(fs[1]))
			var idx := int(rows[facing][clampi(frame_index, 0, rows[facing].size()-1)])
			var columns := maxi(1, int(atlas.get_width() / fsize.x))
			source = Rect2(Vector2(idx % columns, idx / columns) * fsize, fsize)
			tex = atlas
			using_atlas = true
			if not _frame_bounds.has(idx):
				var image := tex.get_image().get_region(Rect2i(source))
				var used := image.get_used_rect()
				_frame_bounds[idx]=Rect2(Vector2(used.position)/source.size,Vector2(used.size)/source.size)
			_active_bounds_uv = _frame_bounds.get(idx,Rect2(0,0,1,1))
	var reference_height := _portrait_bounds_uv.size.y
	if using_atlas:
		reference_height = float(manifest.get("reference_height_uv",_atlas_idle_height()))
	var height := visible_height/maxf(.05,reference_height)
	var width := height * source.size.x / maxf(1, source.size.y)
	var anchor:=Vector2(_active_bounds_uv.get_center().x,_active_bounds_uv.end.y)
	if using_atlas and manifest.has("anchor_uv"):
		var authored: Array=manifest.anchor_uv
		anchor=Vector2(float(authored[0]),float(authored[1]))
	_art_rect = Rect2(-anchor.x*width,-anchor.y*height,width,height)
	var pixel := _screen_pixel()
	if model_body_visible:
		# Keep the source texture data-only; a separate sprite isolates the material
		# from HP bars, selection diamonds and floating combat text.
		_art_sprite.texture = tex
		_art_sprite.region_rect = source
		_art_sprite.position = _art_rect.position
		_art_sprite.scale = _art_rect.size / source.size
		_art_sprite.modulate = Color(0.36,0.4,0.44) if dead else Color.WHITE
		_art_sprite.show()
		# The same source/frame casts a flattened silhouette for every entity family.
		# A foot at (0,0) stays fixed; tall art projects to the lower right on the floor.
		_cast_shadow.texture=tex
		_cast_shadow.region_rect=source
		var art_scale:=_art_rect.size/source.size
		var projection: Vector2=PRESENTATION.shadow_projection(unit_data,visual_key)
		_cast_shadow.transform=Transform2D(Vector2(art_scale.x,0),projection*art_scale.y,Vector2(_art_rect.position.x+projection.x*_art_rect.position.y,projection.y*_art_rect.position.y))
		_shadow_material.set_shader_parameter("shadow_opacity",PRESENTATION.shadow_opacity(unit_data,visual_key))
		_cast_shadow.visible=visual_quality>0 and not dead
		_shadow_material.set_shader_parameter("frame_uv",Vector4(source.position.x/tex.get_width(),source.position.y/tex.get_height(),source.end.x/tex.get_width(),source.end.y/tex.get_height()))
		var texture_size := tex.get_size()
		var sample_step := source.size / _art_rect.size * pixel / texture_size
		_art_material.set_shader_parameter("outline_step",sample_step*(1.8 if is_active or is_targeted else 1.35))
		_art_material.set_shader_parameter("frame_uv",Vector4(source.position.x/texture_size.x,source.position.y/texture_size.y,source.end.x/texture_size.x,source.end.y/texture_size.y))
		_art_material.set_shader_parameter("rim_color",Color(1.0,0.45,0.38) if is_enemy else Color(0.40,0.88,0.94))
		_art_material.set_shader_parameter("fallen",dead)
		_art_material.set_shader_parameter("focus_strength",1.0 if is_active or is_targeted else 0.0)
	else:
		_art_sprite.hide()
		_cast_shadow.hide()
	_card_w = width
	_card_h = height
	_sh = visible_height
	if dead or unit_id >= 1000: return
	_draw_segmented_health(rc)
	if is_targeted:
		var r := _target_frame_rect().grow((1.0+_pulse)*pixel.x)
		for p: Vector2 in [r.position, Vector2(r.end.x,r.position.y), r.end, Vector2(r.position.x,r.end.y)]:
			var dx := 1.0 if p.x < r.get_center().x else -1.0
			var dy := 1.0 if p.y < r.get_center().y else -1.0
			for stroke in [7.0,2.0]:
				var color := Color(ENEMY_COL,0.12 if stroke>2 else 1.0)
				draw_line(p,p+Vector2(dx*12*pixel.x,0),color,stroke*pixel.x,true)
				draw_line(p,p+Vector2(0,dy*12*pixel.y),color,stroke*pixel.x,true)
	if has_defend or has_overwatch:
		_ds("DEF" if has_defend else "OW", Vector2(width*0.5,-height*0.5), 9, rc)

func setup(data: Dictionary, id: int, enemy: bool, tex: Texture2D, c_size: Vector2) -> void:
	super.setup(data,id,enemy,tex,c_size)
	if tex != null:
		_hit_image = tex.get_image()
		if _hit_image != null:
			var used := _hit_image.get_used_rect()
			var dimensions := Vector2(_hit_image.get_size())
			_portrait_bounds_uv = Rect2(Vector2(used.position)/dimensions,Vector2(used.size)/dimensions)
			_active_bounds_uv = _portrait_bounds_uv
	_recalc_dims()

func _recalc_dims() -> void:
	super._recalc_dims()
	var tex: Texture2D = sprite.texture if sprite != null else null
	var height := _body_height()/maxf(.05,_portrait_bounds_uv.size.y)
	var aspect := float(tex.get_width()) / maxf(1,float(tex.get_height())) if tex != null else 0.7
	_card_w = height*aspect
	_card_h = height
	_sh = height
	_art_rect = Rect2(-_portrait_bounds_uv.get_center().x*_card_w,-_portrait_bounds_uv.end.y*height,_card_w,height)

func _unhandled_input(event: InputEvent) -> void:
	if unit_id >= 1000 or int(unit_data.get("hp",0)) <= 0: return
	if event is not InputEventMouseButton and event is not InputEventMouseMotion: return
	var local := to_local(get_viewport().get_canvas_transform().affine_inverse()*event.position)
	if not _art_rect.has_point(local): return
	if _hit_image != null and atlas == null:
		var uv := (local-_art_rect.position)/_art_rect.size
		var pixel := Vector2i(int(uv.x*_hit_image.get_width()),int(uv.y*_hit_image.get_height()))
		if _hit_image.get_pixelv(pixel).a < 0.15: return
	if event is InputEventMouseButton:
		if not event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
			CombatSignals.unit_clicked.emit(unit_id,is_enemy)
			get_viewport().set_input_as_handled()
	else:
		CombatSignals.unit_hovered.emit(unit_id,is_enemy)

func _visual_size_scale() -> float:
	return PRESENTATION.body_scale(unit_data,visual_key)

func _spawn_float_text(text: String, color: Color) -> void:
	_create_float_text(text, color)

func _create_float_text(text: String, color: Color) -> Label:
	var zoom := maxf(0.05,get_global_transform_with_canvas().get_scale().x)
	var factor := clampf(get_viewport_rect().size.y/1080.0,0.85,2.5)/zoom
	var label := Label.new()
	label.text = text
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_size_override("font_size",21)
	label.add_theme_color_override("font_color",color)
	label.add_theme_color_override("font_outline_color",Color(0.01,0.02,0.03))
	label.add_theme_constant_override("outline_size",5)
	label.scale = Vector2.ONE*factor
	label.z_index = 60
	add_child(label)
	var extent := label.get_combined_minimum_size() * factor
	var bar := _health_bar_rect()
	var canvas := get_global_transform_with_canvas()
	var viewport_bounds := get_viewport_rect()
	var view := viewport_bounds.grow(-6.0 * factor * zoom)
	var start := Vector2(bar.get_center().x - extent.x * 0.5, bar.position.y - extent.y - 5.0 * factor)
	var rise := 0.0 if reduced_motion else 18.0 * factor
	var tether := false
	if viewport_bounds.intersects(canvas * bar):
		var screen_label := canvas * Rect2(start, extent)
		var adjusted_x := clampf(screen_label.position.x, view.position.x, maxf(view.position.x, view.end.x - screen_label.size.x))
		start.x = (canvas.affine_inverse() * Vector2(adjusted_x, screen_label.position.y)).x
		if screen_label.position.y < view.position.y:
			start.y = bar.end.y + 5.0 * factor
			rise = -rise
		var placement := _space_feedback(start, extent, canvas, view, rise)
		start = Vector2(placement.x, placement.y)
		rise = placement.z
		tether = _impact_needs_leader(start, extent, bar, factor)
	label.position = start
	if tether:
		# Keep the marker fixed to the health bar while the label fades.
		rise = 0.0
		_add_impact_leader(label)
	label.set_meta("feedback_end_y", start.y - rise)
	label.add_to_group("combat_impact_labels")
	var tween := label.create_tween()
	tween.tween_property(label,"modulate:a",0.0,0.65).set_delay(0.45)
	if not is_zero_approx(rise):
		var motion := label.create_tween()
		motion.tween_property(label,"position:y",start.y-rise,1.1)
		label.set_meta("feedback_motion", motion)
	tween.tween_callback(label.queue_free)
	return label

func _impact_needs_leader(start: Vector2, extent: Vector2, bar: Rect2, factor: float) -> bool:
	var horizontal_gap := absf(start.x + extent.x * 0.5 - bar.get_center().x)
	var vertical_gap := minf(absf(start.y + extent.y - bar.position.y), absf(start.y - bar.end.y))
	return horizontal_gap > 14.0 * factor or vertical_gap > 16.0 * factor

func _add_impact_leader(label: Label) -> void:
	var leader := Line2D.new()
	leader.name = "TargetLeader"
	leader.width = 1.5
	leader.default_color = Color(label.get_theme_color("font_color"), 0.6)
	leader.antialiased = true
	leader.show_behind_parent = true
	label.add_child(leader)
	_impact_leaders.append(leader)
	leader.tree_exiting.connect(func(): _impact_leaders.erase(leader))
	_sync_impact_leader(leader)

func _sync_impact_leader(leader: Line2D) -> void:
	var label := leader.get_parent() as Label
	var bar := _health_bar_rect()
	var anchor := bar.get_center()
	anchor.y = bar.position.y if label.position.y < bar.position.y else bar.end.y
	var tip := (anchor - label.position) / label.scale
	var size := label.get_combined_minimum_size()
	var edge := Vector2(clampf(tip.x, 0.0, size.x), size.y if tip.y > 0 else 0.0)
	if leader.get_point_count() != 2 or leader.get_point_position(0) != edge or leader.get_point_position(1) != tip:
		leader.points = PackedVector2Array([edge, tip])

func reflow_impact(label: Label) -> void:
	var canvas := get_global_transform_with_canvas()
	var bar := _health_bar_rect()
	var view := get_viewport_rect().grow(-6.0)
	if not view.intersects(canvas * bar):
		return
	var motion := label.get_meta("feedback_motion", null) as Tween if label.has_meta("feedback_motion") else null
	if motion != null:
		motion.kill()
	var extent := label.get_combined_minimum_size() * label.scale
	var gap := 5.0 * label.scale.y
	var start := Vector2(bar.get_center().x - extent.x * 0.5, bar.position.y - extent.y - gap)
	var placement := _space_feedback(start, extent, canvas, view, 0.0, label)
	label.position = Vector2(placement.x, placement.y)
	label.set_meta("feedback_end_y", label.position.y)
	var leader := label.get_node_or_null("TargetLeader") as Line2D
	if leader != null:
		_sync_impact_leader(leader)
	elif _impact_needs_leader(label.position, extent, bar, label.scale.y):
		_add_impact_leader(label)

func _space_feedback(start: Vector2, extent: Vector2, canvas: Transform2D, view: Rect2,
		rise: float, ignored_label: Label = null) -> Vector3:
	var bounds := canvas * Rect2(start, extent)
	var neighbors: Array[Rect2] = []
	for other: Label in get_tree().get_nodes_in_group("combat_impact_labels"):
		if other == ignored_label or other.get_viewport() != get_viewport():
			continue
		if not other.is_visible_in_tree() or other.modulate.a < 0.1:
			continue
		var rect := other.get_global_transform_with_canvas() * Rect2(Vector2.ZERO, other.get_combined_minimum_size())
		var end_y := float(other.get_meta("feedback_end_y", other.position.y))
		var remaining := (other.get_parent() as Node2D).get_global_transform_with_canvas().basis_xform(
			Vector2(0, end_y - other.position.y))
		neighbors.append(rect.merge(Rect2(rect.position + remaining, rect.size)).grow(4.0))
	for token in get_tree().get_nodes_in_group("combat_health_tokens"):
		if token.get_viewport() == get_viewport() and token.is_visible_in_tree() \
				and token.unit_id < 1000 and token.displayed_hp() > 0:
			var bar: Rect2 = token.get_global_transform_with_canvas() * token._health_bar_rect()
			if view.intersects(bar):
				neighbors.append(bar.grow(4.0))
	# Reserve the path until the text fades. A stationary label still reads in a tight cluster.
	var stride := maxf(bounds.size.x, 40.0)
	var inverse := canvas.affine_inverse()
	const OFFSETS := [0, -1, 1, -2, 2, -3, 3, -4, 4]
	for radius in range(5):
		var offsets := OFFSETS.slice(0, radius * 2 + 1)
		for travel: float in ([0.0] if is_zero_approx(rise) else [rise, 0.0]):
			var drift := canvas.basis_xform(Vector2(0, -travel))
			for row: int in offsets:
				for lane: int in offsets:
					if maxi(absi(row), absi(lane)) != radius:
						continue
					var offset := Vector2(lane * stride, row * (bounds.size.y + 8.0))
					var candidate := Rect2(bounds.position + offset, bounds.size)
					var path := candidate.merge(Rect2(candidate.position + drift, candidate.size))
					if view.encloses(path) and not neighbors.any(func(rect: Rect2): return rect.intersects(path)):
						var local := inverse * candidate.position
						return Vector3(local.x, local.y, travel)
	return Vector3(start.x, start.y, 0.0)

func _body_height() -> float:
	# Terrain scale, independent of HUD size, window resolution and camera zoom.
	return cell_size.x * HUMAN_HEIGHT_PER_TILE * _visual_size_scale() * TOKEN_PRESENTATION_SCALE * terrain_scale

func hit_test_screen(screen_point: Vector2) -> bool:
	if unit_id >= 1000 or int(unit_data.get("hp",0)) <= 0: return false
	var local := get_global_transform_with_canvas().affine_inverse()*screen_point
	var bounds := _visible_body_rect()
	if _hit_image != null and atlas == null:
		var used := _hit_image.get_used_rect()
		var image_size := Vector2(_hit_image.get_width(),_hit_image.get_height())
		bounds = Rect2(_art_rect.position+Vector2(used.position)/image_size*_art_rect.size,Vector2(used.size)/image_size*_art_rect.size)
	var zoom := maxf(0.05,get_global_transform_with_canvas().get_scale().x)
	var padding := 5.0*clampf(get_viewport_rect().size.y/1080.0,0.85,2.5)/zoom
	return bounds.grow(padding).has_point(local)

func _screen_pixel() -> Vector2:
	var zoom := get_global_transform_with_canvas().get_scale().abs()
	return Vector2(1.0/maxf(0.01,zoom.x),1.0/maxf(0.01,zoom.y))

func _visible_body_rect() -> Rect2:
	return Rect2(_art_rect.position+_active_bounds_uv.position*_art_rect.size,_active_bounds_uv.size*_art_rect.size)

func _health_bar_rect(include_lift := true) -> Rect2:
	var pixel := _screen_pixel()
	var body := _visible_body_rect()
	var width := clampf(body.size.y/pixel.y*1.05,48,108)*pixel.x
	var top := body.position.y if model_body_visible else minf(body.position.y, native_health_top)
	if not model_body_visible and is_finite(native_vehicle_health_world_y):
		top = minf(top, native_vehicle_health_world_y - position.y)
	var gap := 14.0
	if not model_body_visible and visual_key == "robot_support" and native_health_top < 0.0:
		# The wide rotor span projects above the hull at the tactical camera angle.
		top = native_health_top
		gap = 40.0
	if include_lift and not model_body_visible:
		top -= native_health_lift * pixel.y
	return Rect2(Vector2(body.get_center().x-width*0.5,top-gap*pixel.y),Vector2(width,6*pixel.y))

func displayed_hp() -> int:
	var hp := int(unit_data.get("hp", 0))
	if _death or pending_impact_damage == 0:
		return hp
	return mini(hp + pending_impact_damage, maxi(hp, int(unit_data.get("max_hp", hp))))


func _health_segment_fills() -> Array[float]:
	var maximum := maxf(1,float(unit_data.get("max_hp",1)))
	var count := clampi(ceili(maximum/6.0),3,10)
	var fraction := clampf(float(displayed_hp())/maximum,0,1)
	var result: Array[float] = []
	for i in range(count): result.append(clampf(fraction*count-i,0,1))
	return result

func _health_bevel(rect: Rect2,slant: float) -> PackedVector2Array:
	slant = minf(slant,rect.size.x*0.35)
	return PackedVector2Array([rect.position+Vector2(slant,0),Vector2(rect.end.x,rect.position.y),rect.end-Vector2(slant,0),Vector2(rect.position.x,rect.end.y)])

func _draw_segmented_health(color: Color) -> void:
	var pixel := _screen_pixel()
	var bar := _health_bar_rect()
	if not model_body_visible and not is_zero_approx(native_health_lift):
		var left := Vector2(bar.position.x - 3.0 * pixel.x, bar.get_center().y)
		var anchor := left + Vector2(0, native_health_lift * pixel.y)
		draw_line(left, anchor, Color(0.005, 0.015, 0.02, 0.95), 3.0 * pixel.x, true)
		draw_line(left, anchor, Color(color, 0.8), pixel.x, true)
	var fills := _health_segment_fills()
	var gap := 1.5*pixel.x
	var width := (bar.size.x-gap*(fills.size()-1))/fills.size()
	for i in range(fills.size()):
		var segment := Rect2(bar.position+Vector2(i*(width+gap),0),Vector2(width,bar.size.y))
		var shape := _health_bevel(segment,2*pixel.x)
		draw_colored_polygon(shape,Color(0.005,0.015,0.02,0.95))
		if fills[i] > 0:
			var fill := segment
			fill.size.x *= fills[i]
			draw_colored_polygon(_health_bevel(fill,2*pixel.x),color)
		shape.append(shape[0])
		draw_polyline(shape,Color(0.005,0.015,0.02,1),pixel.x,true)

func _measure_atlas_bounds(image: Image, frame_size: Vector2i) -> Dictionary:
	# Cache tiny normalized rectangles, not another copy of the full atlas.
	var result: Dictionary = {}
	if frame_size.x <= 0 or frame_size.y <= 0: return result
	var columns := image.get_width()/frame_size.x
	var rows := image.get_height()/frame_size.y
	for y in range(rows):
		for x in range(columns):
			var used := image.get_region(Rect2i(Vector2i(x,y)*frame_size,frame_size)).get_used_rect()
			result[y*columns+x] = Rect2(Vector2(used.position)/Vector2(frame_size),Vector2(used.size)/Vector2(frame_size))
	return result

func _target_frame_rect() -> Rect2:
	# Follow actual opaque art, not padded portrait/atlas cell dimensions.
	return _visible_body_rect().grow_individual(8*_screen_pixel().x,5*_screen_pixel().y,8*_screen_pixel().x,5*_screen_pixel().y)

func _atlas_idle_height() -> float:
	var rows: Array=manifest.get("animations",{}).get("idle",{}).get("rows",[])
	if rows.is_empty() or rows[0].is_empty():return maxf(.05,_active_bounds_uv.size.y)
	var index:=int(rows[0][0])
	var bounds: Rect2=_frame_bounds.get(index,_active_bounds_uv)
	return maxf(.05,bounds.size.y)

func _uses_grounding_shadow() -> bool:
	# Native vehicles already cast a shadow in the 3D viewport.
	return model_body_visible or not PRESENTATION.is_vehicle(unit_data, visual_key)


func _draw_grounding(footprint: float, color: Color) -> void:
	if PRESENTATION.is_aircraft(unit_data,visual_key):return
	var pixel := _screen_pixel().x
	if _uses_grounding_shadow():
		# Broad penumbra follows a chassis; humanoids keep their small foot contact.
		var contact: float=PRESENTATION.contact_half_width(unit_data,visual_key,_visible_body_rect().size.x,footprint)
		var chassis: bool=PRESENTATION.is_vehicle(unit_data,visual_key)
		var contact_origin:=Vector2(0,-_body_height()*.035) if chassis else Vector2(footprint*.13,footprint*.10)
		draw_set_transform(contact_origin,0,Vector2(1,.22 if chassis else .34))
		if visual_quality > 0:
			for layer in range(2,0,-1):
				draw_circle(Vector2.ZERO,contact*(.62+layer*.18),Color(0,.005,.012,.055))
		draw_circle(Vector2.ZERO,contact*.68,Color(0,0,0,.38))
		draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
	if not is_enemy or unit_id >= 1000 or int(unit_data.get("hp",0))<=0: return
	draw_set_transform(Vector2.ZERO,0,Vector2(1,.48))
	draw_circle(Vector2.ZERO,footprint*1.18,Color(color,.075))
	draw_arc(Vector2.ZERO,footprint*1.18,0,TAU,36,Color(color,.54),1.5*pixel,true)
	if is_targeted:
		var angle := _elapsed*1.6
		for offset in [0.0,PI]:
			draw_arc(Vector2.ZERO,footprint*1.38,angle+offset,angle+offset+1.1,16,Color(color,.65+_pulse*.25),2*pixel,true)
	draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
