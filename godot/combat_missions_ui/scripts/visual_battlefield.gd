extends "res://scripts/battlefield.gd"
## Original tactical board and geometry APIs; presentation overrides only.
const ACTOR_LIGHT_LAYER := 1 << 1
const BIPED_WALK_CYCLE_TILES := 1.0
const CALIBRATED_ARCADE_WALK_MODELS := {
	"arcade_tripo_agent_diverse_01_neon_blade": 2.76,
	"arcade_tripo_agent_diverse_02_longcoat_gunner": 2.37,
	"arcade_tripo_agent_diverse_03_magenta_pistol": 2.37,
	"arcade_tripo_agent_diverse_04_trench_sniper": 2.29,
	"arcade_tripo_agent_diverse_05_psi_doctor": 2.30,
	"arcade_tripo_agent_diverse_06_street_medic": 2.38,
	"arcade_tripo_agent_diverse_07_hooded_infiltrator": 2.69,
	"arcade_tripo_agent_diverse_08_holo_hacker": 2.64,
	"arcade_tripo_agent_diverse_09_blue_mohawk_scout": 2.41,
	"arcade_tripo_agent_diverse_10_ronin_duelist": 2.32,
	"arcade_tripo_agent_diverse_11_rail_sniper": 2.32,
	"arcade_tripo_agent_diverse_12_violet_fixer": 2.32,
	"arcade_tripo_agent_diverse_13_silver_pistol": 2.39,
	"arcade_tripo_agent_diverse_14_armored_vanguard": 2.02,
	"arcade_tripo_agent_diverse_15_chrome_medic": 2.25,
	"arcade_tripo_agent_diverse_16_heavy_breacher": 1.99,
	"arcade_tripo_agent_diverse_17_yellow_strike": 1.95,
	"arcade_tripo_agent_diverse_18_red_enforcer": 1.95,
	"arcade_tripo_agent_diverse_19_drone_handler": 1.95,
	"arcade_tripo_agent_diverse_20_cyber_doc": 1.96,
	"arcade_tripo_agent_diverse_21_twin_blade_adept": 1.96,
	"arcade_tripo_agent_diverse_22_veteran_inquisitor": 1.97,
	"arcade_tripo_agent_diverse_23_dreadlock_rifle": 1.96,
	"arcade_tripo_agent_diverse_24_hooded_psion": 1.97,
	"arcade_tripo_agent_diverse_25_redline_runner": 1.96,
	"arcade_tripo_agent_female_01": 2.13,
	"arcade_tripo_agent_female_02": 2.13,
	"arcade_tripo_agent_female_03": 2.13,
	"arcade_tripo_agent_female_04": 2.13,
	"arcade_tripo_agent_female_06": 2.13,
	"arcade_tripo_agent_female_07": 2.13,
	"arcade_tripo_agent_female_08": 2.13,
	"arcade_tripo_agent_female_09": 2.13,
	"arcade_tripo_agent_female_10": 2.13,
	"arcade_tripo_agent_female_11": 2.13,
	"arcade_tripo_agent_female_13": 2.13,
	"arcade_tripo_agent_female_14": 2.13,
	"arcade_tripo_agent_female_15": 2.13,
	"arcade_tripo_agent_female_16": 2.13,
	"arcade_tripo_agent_female_17": 2.13,
	"arcade_tripo_agent_female_18": 2.13,
	"arcade_tripo_agent_female_19": 2.13,
	"arcade_tripo_agent_female_22": 2.13,
	"arcade_tripo_agent_female_23": 2.13,
	"arcade_tripo_agent_female_26": 2.13,
	"arcade_tripo_agent_female_27": 2.13,
	"arcade_tripo_agent_female_29": 2.13,
	"arcade_tripo_agent_female_31": 2.13,
	"arcade_tripo_agent_female_34": 2.13,
	"arcade_tripo_agent_female_35": 2.13,
	"arcade_tripo_agent_female_37": 2.13,
	"arcade_tripo_agent_female_38": 2.13,
	"arcade_tripo_agent_female_39": 2.13,
	"arcade_tripo_agent_female_40": 2.13,
	"arcade_tripo_agent_female_41": 2.13,
	"arcade_tripo_agent_female_42": 2.13,
	"arcade_tripo_agent_female_44": 2.13,
	"arcade_tripo_agent_female_45": 2.13,
	"arcade_tripo_agent_female_46": 2.13,
	"arcade_tripo_agent_female_47": 2.13,
	"arcade_tripo_agent_female_49": 2.13,
	"arcade_tripo_agent_female_50": 2.13,
	"arcade_tripo_agent_male_02": 2.12,
	"arcade_tripo_agent_male_04": 2.09,
	"arcade_tripo_agent_male_05": 2.10,
	"arcade_tripo_agent_male_07": 2.10,
	"arcade_tripo_agent_male_08": 2.10,
	"arcade_tripo_agent_male_09": 2.10,
	"arcade_tripo_agent_male_10": 2.13,
	"arcade_tripo_agent_male_11": 2.13,
	"arcade_tripo_agent_male_12": 2.13,
	"arcade_tripo_agent_male_14": 1.98,
	"arcade_tripo_agent_male_15": 2.13,
	"arcade_tripo_agent_male_16": 2.10,
	"arcade_tripo_agent_male_19": 2.13,
	"arcade_tripo_agent_male_20": 2.13,
	"arcade_tripo_agent_male_22": 2.13,
	"arcade_tripo_agent_male_23": 2.13,
	"arcade_tripo_agent_male_24": 2.13,
	"arcade_tripo_agent_male_25": 2.13,
	"arcade_tripo_agent_male_26": 2.13,
	"arcade_tripo_agent_male_27": 2.13,
	"arcade_tripo_agent_male_28": 2.13,
	"arcade_tripo_agent_male_29": 2.13,
	"arcade_tripo_agent_male_31": 2.13,
	"arcade_tripo_agent_male_34": 2.13,
	"arcade_tripo_agent_male_35": 2.13,
	"arcade_tripo_agent_male_37": 2.13,
	"arcade_tripo_agent_male_38": 2.13,
	"arcade_tripo_agent_male_39": 2.13,
	"arcade_tripo_agent_male_41": 2.13,
	"arcade_tripo_agent_male_43": 2.13,
	"arcade_tripo_agent_male_44": 2.13,
	"arcade_tripo_agent_male_46": 2.13,
	"arcade_tripo_agent_male_47": 2.13,
	"arcade_tripo_agent_male_48": 2.13,
	"arcade_tripo_agent_male_49": 2.13,
	"arcade_tripo_agent_male_50": 2.13,
	"arcade_tripo_agent_psi": 1.93,
	"arcade_tripo_agent_samurai": 1.91,
}
const ARCADE_ARMOR_WALK_TUNING := {
	"arcade_tripo_power_armor": [1.05, true],
	"arcade_tripo_power_armor_05": [1.35, true],
	"arcade_tripo_power_armor_06": [1.31, true],
	"arcade_tripo_power_armor_15": [1.18, false],
	"arcade_tripo_power_armor_18": [1.31, true],
	"arcade_tripo_power_armor_22": [1.37, true],
}
const RETIRED_ACTOR_MODELS = preload("res://scripts/retired_actor_models.json").data
const TRIPO_STORY_MODELS := {
	"rook": ["agent_samurai", "arcade_tripo_agent_male_14"],
	"oracle": ["agent_psi", "arcade_tripo_agent_male_16"],
	"longshot": ["agent_diverse_04_trench_sniper", "arcade_tripo_agent_male_49"],
	"null": ["agent_diverse_24_hooded_psion", "arcade_tripo_agent_female_06"],
}
const NATIVE_FOG_PRIORITY := 100
const LEGACY_SPECIALIST_MODELS := {
	"enemy_corp_37_psi": "enemy_psi",
	"enemy_corp_samurai_psi": "enemy_psi",
	"enemy_raider_sniper": "enemy_raider_04_scrap_sniper",
	"enemy_raider_psi": "enemy_raider_10_dust_preacher",
	"enemy_mutant_sniper": "enemy_mutant_16_gasmask_scavenger",
	"enemy_mutant_psi": "enemy_mutant_03_acid_psychic",
}

var top_down := true
var human_height_ratio := .035
var quality := 2
var weather := "rain"
var surface_texture: Texture2D
var surface_uv := Rect2()
var surface_sample_uv := Rect2(0, 0, 1, 1)
var surface_vertical := false
var surface_feather := 0.0
var _depth_props: Array[Node2D] = []
var _redraw_clock := 0.0

func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	debug_walls_visible = false

func _process(delta: float) -> void:
	_elapsed += delta
	_redraw_clock += delta
	if _redraw_clock >= 1.0 / (30.0 if quality > 0 else 15.0):
		_redraw_clock = 0
		_update_environment_resolution()
		_sync_native_move_markers()
		queue_redraw()

func _draw_vignette() -> void:
	pass

func _draw_grid_overlay() -> void:
	# No giant lattice over the scenery. Compact markers below retain real cell centers.
	pass

const MOVE_MARKER_SCALE := 0.42
const DESTINATION_SCALE := 0.46
const ROUTE_COLOR := Color(0.10, 0.95, 1.0)

func _screen_unit() -> float:
	return 1.0 / maxf(0.01, absf(get_global_transform_with_canvas().get_scale().x))

func _draw_range_highlights() -> void:
	var pixel := _screen_unit()
	for cell: Vector2i in toxin_markers:
		var active: bool = toxin_markers[cell]
		var polygon := _iso_corners_inner(cell, 0.68 if precision_lock_cells.has(cell) else 0.84)
		draw_colored_polygon(polygon, Color(0.67, 0.38, 1.0, 0.42 if active else 0.16))
		polygon.append(polygon[0])
		draw_polyline(polygon, Color(0.04, 0.015, 0.07, 0.9), 5.0 * pixel, true)
		if active:
			draw_polyline(polygon, Color(0.88, 0.66, 1.0), 2.0 * pixel, true)
		else:
			for index in range(polygon.size() - 1):
				draw_dashed_line(polygon[index], polygon[index + 1], Color(1.0, 0.76, 0.36),
					2.0 * pixel, 6.0 * pixel, true, true)
	if not has_environment_model():
		for cell: Vector2i in move_range_cells:
			var corners := _iso_corners_inner(cell,MOVE_MARKER_SCALE)
			draw_colored_polygon(corners,Color(ROUTE_COLOR, .16))
			corners.append(corners[0])
			draw_polyline(corners,Color(.005,.02,.025,.70),4.0*pixel,true)
			draw_polyline(corners,Color(ROUTE_COLOR,.85),2.0*pixel,true)
	for cell: Vector2i in attack_range_cells:
		draw_colored_polygon(_iso_corners_inner(cell,MOVE_MARKER_SCALE),Color(1,0.2,0.18,0.075))
	for cell: Vector2i in precision_lock_cells:
		var corners := _iso_corners_inner(cell, 0.96)
		for index in corners.size():
			var corner := corners[index]
			var left := corner.lerp(corners[posmod(index - 1, corners.size())], 0.26)
			var right := corner.lerp(corners[(index + 1) % corners.size()], 0.26)
			var bracket := PackedVector2Array([left, corner, right])
			draw_polyline(bracket, Color(0.10, 0.025, 0.03), 5.0 * pixel, true)
			draw_polyline(bracket, Color(1.0, 0.36, 0.29), 2.0 * pixel, true)

func _route_preview_geometry() -> Dictionary:
	if path_cells.size() < 2: return {}
	var points := PackedVector2Array()
	for cell: Vector2i in path_cells: points.append(cell_to_world(cell))
	var center := points[-1]
	var direction := (center-points[-2]).normalized()
	var radius := 1.0 / (absf(direction.x)/(iso_tw*DESTINATION_SCALE)+absf(direction.y)/(iso_th*DESTINATION_SCALE))
	if top_down:radius=minf(iso_tw*DESTINATION_SCALE/maxf(.0001,absf(direction.x)),iso_th*DESTINATION_SCALE/maxf(.0001,absf(direction.y)))
	var tip := center-direction*radius
	points[-1] = tip
	var pixel := _screen_unit()
	var base := tip-direction*12.0*pixel
	var wing := direction.orthogonal()*5.5*pixel
	return {"points":points,"arrow":PackedVector2Array([tip,base+wing,base-wing]),"cost":path_cells.size()-1}

func _draw_path_preview() -> void:
	var preview := _route_preview_geometry()
	if preview.is_empty(): return
	var pixel := _screen_unit()
	var points: PackedVector2Array = preview["points"]
	draw_polyline(points,Color(ROUTE_COLOR,0.07),14*pixel,true)
	draw_polyline(points,Color(ROUTE_COLOR,0.16),8*pixel,true)
	draw_polyline(points,ROUTE_COLOR,3*pixel,true)
	if quality > 0:
		# Moving light beads follow the actual route, without inventing waypoints.
		for segment in range(points.size()-1):
			var travel := fmod(_elapsed*1.15-float(segment)*.12+10.0,1.0)
			var bead := points[segment].lerp(points[segment+1],travel)
			draw_circle(bead,4.5*pixel,Color(ROUTE_COLOR,.13))
			draw_circle(bead,1.8*pixel,Color(.78,1,1,.85))
	for i in range(1,points.size()-1):
		draw_set_transform(points[i],0,Vector2(1,0.55))
		draw_circle(Vector2.ZERO,6.5*pixel,ROUTE_COLOR)
	draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
	draw_colored_polygon(preview["arrow"],ROUTE_COLOR)
	var dest := _iso_corners_inner(path_cells[-1],DESTINATION_SCALE)
	draw_colored_polygon(dest,Color(ROUTE_COLOR,0.10+sin(_elapsed*3.5)*.025))
	dest.append(dest[0])
	draw_polyline(dest,Color(ROUTE_COLOR,0.10),10*pixel,true)
	draw_polyline(dest,Color(0.5,1,1),2*pixel,true)
	var text := "%d AP" % int(preview["cost"])
	if not path_cover_label.is_empty():
		text += "  /  " + path_cover_label
	var font_size := maxi(1,roundi(18*pixel))
	var width := maxf(62*pixel,ThemeDB.fallback_font.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size).x+20*pixel)
	var top := cell_to_world(path_cells[-1])-Vector2(0,iso_th*DESTINATION_SCALE)
	var rect := Rect2(top-Vector2(width*0.5,40*pixel),Vector2(width,30*pixel))
	var cut := 5*pixel
	var badge := PackedVector2Array([rect.position+Vector2(cut,0),Vector2(rect.end.x-cut,rect.position.y),Vector2(rect.end.x,rect.position.y+cut),rect.end-Vector2(0,cut),rect.end-Vector2(cut,0),Vector2(rect.position.x+cut,rect.end.y),Vector2(rect.position.x,rect.end.y-cut),rect.position+Vector2(0,cut)])
	draw_colored_polygon(badge,Color(0.01,0.05,0.06,0.95))
	badge.append(badge[0])
	draw_polyline(badge,ROUTE_COLOR,1.5*pixel,true)
	draw_string(ThemeDB.fallback_font,rect.position+Vector2(10*pixel,21*pixel),text,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size,ROUTE_COLOR)

func _draw_hover() -> void:
	_draw_blast_preview()
	if not blast_preview_label.is_empty():
		var pixel := _screen_unit()
		var font_size := maxi(1, roundi(16 * pixel))
		var width := ThemeDB.fallback_font.get_string_size(blast_preview_label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x + 20 * pixel
		var anchor := cell_to_world(blast_preview_center) - Vector2(0, iso_th)
		var badge := Rect2(anchor - Vector2(width * 0.5, 32 * pixel), Vector2(width, 26 * pixel))
		var amber := Color(1.0, 0.78, 0.38)
		draw_rect(badge, Color(0.06, 0.035, 0.014, 0.96))
		draw_rect(badge, amber, false, pixel)
		draw_string(ThemeDB.fallback_font, badge.position + Vector2(10, 18) * pixel,
			blast_preview_label, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size, amber)
	if hovered_cell.x < 0: return
	if toxin_markers.has(hovered_cell):
		var pixel := _screen_unit()
		var label := "SLUDGE ACTIVE" if toxin_markers[hovered_cell] else "TOXIN TARGET"
		var base := cell_to_world(hovered_cell) + Vector2(-56, -24) * pixel
		draw_rect(Rect2(base + Vector2(-5, -15) * pixel, Vector2(122, 21) * pixel), Color(0.07, 0.03, 0.12, 0.94))
		draw_string(ThemeDB.fallback_font, base, label, HORIZONTAL_ALIGNMENT_LEFT, -1, maxi(1, roundi(13 * pixel)), Color(0.91, 0.78, 1.0))
	if not path_cells.is_empty() and hovered_cell == path_cells[-1]: return
	var corners := _iso_corners_inner(hovered_cell,DESTINATION_SCALE)
	corners.append(corners[0])
	draw_polyline(corners,Color(0.7,1,1,0.85),2*_screen_unit(),true)

func _draw_atmosphere() -> void:
	if quality == 0: return
	var count := 90 if quality == 2 else 32
	for i in range(count):
		var u := fmod(float(i)*0.61803398875,1.0)
		var v := fmod(float(i)*0.754877666 + _elapsed*(0.085 if weather == "rain" else 0.008),1.0)
		var p := uv_to_world(Vector2(u,v))
		if weather == "rain":
			draw_line(p,p+Vector2(-3,14),Color(0.5,0.8,1,0.18),0.8,true)
		elif weather == "dust":
			draw_circle(p,1.2,Color(0.8,0.65,0.4,0.15))
		elif weather == "interior":
			draw_circle(p,0.7,Color(0.3,0.8,1,0.1))

# Visual 2.1: the catalogue images already contain isometric architecture.
# Their surveys explicitly use texture_top_left coordinates. Map that same UV
# plane without a second shear; tactical cells/A*/LOS remain the original IDs.
var source_rect := Rect2()
var _row_scale := 1.0
var _u_axis := Vector2.ZERO
var _v_axis := Vector2.ZERO

func _compute_rect() -> void:
	if has_environment_model():
		var width := maxf(300.0, viewport_size.x - LEFT_MARGIN * 2.0)
		var bounds := Rect2(_environment_uvs[0], Vector2.ZERO)
		for corner in _environment_uvs:
			bounds = bounds.expand(corner)
		var pixels := Vector2(_environment_view.size)
		var scale_to_width := width / (bounds.size.x * pixels.x)
		_u_axis = (_environment_uvs[1] - _environment_uvs[0]) * pixels * scale_to_width
		_v_axis = (_environment_uvs[3] - _environment_uvs[0]) * pixels * scale_to_width
		var origin := Vector2(LEFT_MARGIN, TOP_BAR_H + 8.0)
		iso_origin = origin + (_environment_uvs[0] - bounds.position) * pixels * scale_to_width
		source_rect = Rect2(origin, bounds.size * pixels * scale_to_width)
		battlefield_rect = source_rect
		iso_tw = _u_axis.length() / GRID_COLS * .5
		iso_th = iso_tw * .5
		return
	if top_down:
		var width := maxf(300.0,viewport_size.x-LEFT_MARGIN*2.0)
		var ratio := float(map_texture.get_height())/float(map_texture.get_width()) if map_texture!=null else 9.0/16.0
		iso_origin=Vector2(LEFT_MARGIN,TOP_BAR_H+8)
		_u_axis=Vector2(width,0)
		_v_axis=Vector2(0,width*ratio)
		_row_scale=float(GRID_COLS)*ratio/float(GRID_ROWS)
		iso_tw=width/float(GRID_COLS)*.5
		iso_th=width*ratio/float(GRID_ROWS)*.5
		source_rect=Rect2(iso_origin,Vector2(width,width*ratio))
		battlefield_rect=source_rect
		return
	# Calibrate the two isometric axes to actual source pixels, not 40:28 by fiat.
	# Equal source-pixel distances have equal projected scale on either axis.
	var width := maxf(300.0,viewport_size.x-LEFT_MARGIN*2.0)
	var ratio := float(map_texture.get_height())/float(map_texture.get_width()) if map_texture!=null else 9.0/16.0
	_row_scale=float(GRID_COLS)*ratio/float(GRID_ROWS)
	iso_tw=width/(float(GRID_COLS)+float(GRID_ROWS)*_row_scale)
	iso_th=iso_tw*.5
	iso_origin=Vector2(LEFT_MARGIN+float(GRID_ROWS)*_row_scale*iso_tw,TOP_BAR_H+8)
	_u_axis=Vector2(GRID_COLS*iso_tw,GRID_COLS*iso_th)
	_v_axis=Vector2(-GRID_ROWS*_row_scale*iso_tw,GRID_ROWS*_row_scale*iso_th)
	source_rect=Rect2(Vector2(LEFT_MARGIN,TOP_BAR_H+8),Vector2(width,width*.5))
	battlefield_rect=source_rect

func uv_to_world(uv: Vector2) -> Vector2:
	return iso_origin+uv.x*_u_axis+uv.y*_v_axis

func cell_to_world(cell: Vector2i) -> Vector2:
	return uv_to_world((Vector2(cell)+Vector2(.5,.5))/Vector2(GRID_COLS,GRID_ROWS))

func world_to_cell(point: Vector2) -> Vector2i:
	if has_environment_model():
		var uv := Transform2D(_u_axis, _v_axis, iso_origin).affine_inverse() * point
		return Vector2i(clampi(floori(uv.x * GRID_COLS), 0, GRID_COLS - 1),
			clampi(floori(uv.y * GRID_ROWS), 0, GRID_ROWS - 1))
	var local:=point-iso_origin
	if top_down:
		return Vector2i(clampi(floori(local.x/_u_axis.x*GRID_COLS),0,GRID_COLS-1),clampi(floori(local.y/_v_axis.y*GRID_ROWS),0,GRID_ROWS-1))
	var column: float=(local.x/iso_tw+local.y/iso_th)*.5
	var row: float=(local.y/iso_th-local.x/iso_tw)*.5/_row_scale
	return Vector2i(clampi(floori(column),0,GRID_COLS-1),clampi(floori(row),0,GRID_ROWS-1))

func _iso_corners(cell: Vector2i) -> PackedVector2Array:
	if top_down or has_environment_model():
		var uv := Vector2(cell)/Vector2(GRID_COLS,GRID_ROWS)
		var step := Vector2.ONE/Vector2(GRID_COLS,GRID_ROWS)
		return PackedVector2Array([uv_to_world(uv),uv_to_world(uv+Vector2(step.x,0)),uv_to_world(uv+step),uv_to_world(uv+Vector2(0,step.y))])
	var center:=cell_to_world(cell)
	return PackedVector2Array([center+Vector2(0,-iso_th),center+Vector2(iso_tw,0),center+Vector2(0,iso_th),center+Vector2(-iso_tw,0)])

var _environment_view: SubViewport
var _native_fog: ImageTexture
var _native_move_markers: MultiMeshInstance3D
var _native_marker_cells: Array[Vector2i] = []
var _environment_uvs := PackedVector2Array()
var _render_window := Rect2(Vector2.ZERO, Vector2.ONE)
var _full_camera_position := Vector3.ZERO
var _full_camera_size := 52.0
var environment_quarter_turns := 0
var _actor_models: Dictionary = {}
var _actor_root := ""
var _reported_sprite_fallbacks: Dictionary = {}
var _actor_scenes: Dictionary = {}
var _occluders: Array[Dictionary] = []
var _cutaway_camera := Vector3.INF
var _cutaway_target := Vector3.INF
var _cutaway_span := 0.0
var _cutaway_secondary: Array[Vector3] = []
var show_squad_cutaway := false
const ENVIRONMENT_MIN_PIXELS_PER_CELL := 40
const ENVIRONMENT_STANDARD_MAX_PIXELS_PER_CELL := 80
const ENVIRONMENT_HIGH_MAX_PIXELS_PER_CELL := 128
const ENVIRONMENT_HIGH_QUALITY_SAMPLE_SCALE := 1.6
const ENVIRONMENT_RESOLUTION_STEP := 8


# Keep the grid in full-map UVs. Only the orthographic render and its
# matching draw/pick coordinates move into the visible window.
func _update_render_window(magnification: float, budget: Vector2) -> void:
	var camera := _environment_view.get_camera_3d()
	if camera == null or camera.projection != Camera3D.PROJECTION_ORTHOGONAL:
		return
	var screen := get_viewport_rect().size
	# Keep a margin for panning and cover the entire display even at 4K.
	var coverage := maxf(1.0, maxf(screen.x / budget.x, screen.y / budget.y) * (1.8 if quality >= 2 else 1.15))
	var span := 1.0 / clampf(magnification / coverage, 1.0, 512.0)
	var center := Vector2(.5, .5)
	if span < 1.0:
		var focus := get_global_transform_with_canvas().affine_inverse() * (screen * .5)
		var grid := Transform2D(_u_axis, _v_axis, iso_origin)
		var projection := Transform2D(_environment_uvs[1] - _environment_uvs[0],
			_environment_uvs[3] - _environment_uvs[0], _environment_uvs[0])
		center = projection * (grid.affine_inverse() * focus)
	var window := Rect2(center - Vector2.ONE * span * .5, Vector2.ONE * span)
	if window == _render_window:
		return
	_render_window = window
	var offset := center - Vector2(.5, .5)
	var aspect := float(GRID_COLS) / GRID_ROWS
	camera.size = _full_camera_size * span
	camera.position = _full_camera_position + camera.basis * Vector3(offset.x * aspect, -offset.y, 0) * _full_camera_size
	if _actor_models.is_empty():
		_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	queue_redraw()


func _update_environment_resolution() -> void:
	if not has_environment_model() or source_rect.size.x <= 0.0:
		return
	var antialiasing := Viewport.MSAA_2X if quality >= 2 else Viewport.MSAA_DISABLED
	if _environment_view.msaa_3d != antialiasing:
		_environment_view.msaa_3d = antialiasing
		if _actor_models.is_empty():
			_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	var projected_width := absf(_environment_uvs[2].x - _environment_uvs[0].x)
	projected_width = maxf(projected_width, absf(_environment_uvs[3].x - _environment_uvs[1].x))
	if is_zero_approx(projected_width):
		return
	var screen_width := source_rect.size.x / _screen_unit()
	var pixels_per_cell := screen_width / (projected_width * GRID_COLS)
	var max_pixels_per_cell := ENVIRONMENT_STANDARD_MAX_PIXELS_PER_CELL
	if quality >= 2:
		# Keep extra samples at close zoom so the canvas does not soften actor edges.
		pixels_per_cell *= ENVIRONMENT_HIGH_QUALITY_SAMPLE_SCALE
		max_pixels_per_cell = ENVIRONMENT_HIGH_MAX_PIXELS_PER_CELL
	var budget := Vector2(GRID_COLS, GRID_ROWS) * max_pixels_per_cell
	_update_render_window(pixels_per_cell / max_pixels_per_cell, budget)
	# Keep render allocation bounded even at extreme manual magnification.
	pixels_per_cell = minf(pixels_per_cell, max_pixels_per_cell)
	var rounded := ceili(pixels_per_cell / ENVIRONMENT_RESOLUTION_STEP) * ENVIRONMENT_RESOLUTION_STEP
	var target := Vector2i(GRID_COLS, GRID_ROWS) * clampi(
		rounded, ENVIRONMENT_MIN_PIXELS_PER_CELL, max_pixels_per_cell)
	# Keep the aspect ratio fixed so tactical projection and picking stay aligned.
	if target != _environment_view.size:
		_environment_view.size = target
		if _actor_models.is_empty():
			_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func has_environment_model() -> bool:
	return _environment_view != null


func _sync_native_move_markers() -> void:
	if not is_instance_valid(_native_move_markers) or _native_marker_cells == move_range_cells:
		return
	_native_marker_cells = move_range_cells.duplicate()
	var instances := _native_move_markers.multimesh
	instances.instance_count = _native_marker_cells.size()
	for index in _native_marker_cells.size():
		var cell := Vector2(_native_marker_cells[index]) + Vector2(.5, .5)
		var position := Vector3(cell.x - GRID_COLS * .5, .022, cell.y - GRID_ROWS * .5)
		instances.set_instance_transform(index, Transform3D(Basis.IDENTITY, position))
	if _environment_view.render_target_update_mode != SubViewport.UPDATE_ALWAYS:
		_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func _import_glb_scene(path: String) -> Node3D:
	if path.is_empty() or not FileAccess.file_exists(path):
		return null
	var document := GLTFDocument.new()
	var state := GLTFState.new()
	if document.append_from_file(path, state) != OK:
		return null
	for node: Dictionary in state.json.get("nodes", []):
		if node.get("name", "") == "PreserveRestAnimationTracks":
			# These clips restore bones animated by the preceding stance.
			return document.generate_scene(state, 30.0, false, false) as Node3D
	return document.generate_scene(state) as Node3D


func load_environment_model(path: String) -> bool:
	# Release decoded import buffers before preparing the map's mipmaps.
	var scene := _import_glb_scene(path)
	if scene == null:
		return false
	var meshes := scene.find_children("*", "MeshInstance3D", true, false)
	if meshes.is_empty():
		scene.free()
		return false
	_prepare_albedo_sampling(meshes)
	if path.get_file() == "city_exterior_elevated_freeway.glb":
		# The original two-surface rails use building trim and a slice of the
		# rooftop atlas. Leave later dedicated divider materials untouched.
		for rail: MeshInstance3D in meshes:
			if rail.name not in ["upper_bridge_west_rail", "lower_bridge_east_rail"]:
				continue
			var source := rail.get_active_material(0) as BaseMaterial3D
			if not source or source.albedo_texture or rail.mesh.get_surface_count() != 2:
				continue
			var top := rail.get_active_material(1)
			if source.resource_name == "Anodized frames" and top and top.resource_name == "Original rooftop artwork":
				var steel := ShaderMaterial.new()
				steel.shader = preload("res://shaders/freeway_divider.gdshader")
				steel.set_shader_parameter("half_size",rail.get_aabb().size*.5)
				rail.material_override = steel

	_environment_view = SubViewport.new()
	_environment_view.own_world_3d = true
	_environment_view.transparent_bg = true
	_environment_view.size = Vector2i(GRID_COLS, GRID_ROWS) * ENVIRONMENT_MIN_PIXELS_PER_CELL
	_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(_environment_view)
	_environment_view.add_child(scene)
	var marker_mesh := PlaneMesh.new()
	marker_mesh.size = Vector2.ONE * MOVE_MARKER_SCALE
	var marker_material := ShaderMaterial.new()
	marker_material.shader = preload("res://scripts/move_marker.gdshader")
	marker_mesh.material = marker_material
	_native_move_markers = MultiMeshInstance3D.new()
	_native_move_markers.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_native_move_markers.multimesh = MultiMesh.new()
	_native_move_markers.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	_native_move_markers.multimesh.mesh = marker_mesh
	_environment_view.add_child(_native_move_markers)
	_native_marker_cells.clear()
	_register_environment_occluders(scene)
	_actor_root = path.get_base_dir().get_base_dir().path_join("actors_3d")
	top_down = false
	var camera := Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_environment_view.add_child(camera)
	camera.position = Vector3(34, 50, 34)
	camera.size = 52.0
	camera.look_at(Vector3.ZERO)
	camera.make_current()
	_update_environment_uvs(camera)
	_install_native_fog(camera)
	var sky_light := WorldEnvironment.new()
	sky_light.environment = Environment.new()
	sky_light.environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	sky_light.environment.ambient_light_color = Color.WHITE
	sky_light.environment.ambient_light_energy = 0.65
	_environment_view.add_child(sky_light)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-55, -35, 0)
	sun.shadow_enabled = true
	_environment_view.add_child(sun)
	# Lift shadowed actor surfaces without washing out the baked map art.
	var actor_fill := DirectionalLight3D.new()
	actor_fill.rotation_degrees = Vector3(-30, 145, 0)
	actor_fill.light_energy = 0.45
	actor_fill.light_cull_mask = ACTOR_LIGHT_LAYER
	_environment_view.add_child(actor_fill)
	# Rake across the camera-facing folds. The map sun and the existing
	# fill both graze the sides of a figure facing the board camera.
	var key := DirectionalLight3D.new()
	key.name = "TacticalKey"
	key.rotation_degrees = Vector3(-24, 72, 0)
	key.light_color = Color("#d0e6ff")
	key.light_energy = 1.65
	key.light_cull_mask = ACTOR_LIGHT_LAYER
	_environment_view.add_child(key)
	return true


func _install_native_fog(camera: Camera3D) -> void:
	var overlay := MeshInstance3D.new()
	overlay.name = "NativeFogOverlay"
	var quad := QuadMesh.new()
	quad.size = Vector2(2.0, 2.0)
	overlay.mesh = quad
	overlay.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	overlay.extra_cull_margin = 100.0
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://scripts/native_fog.gdshader")
	mat.render_priority = NATIVE_FOG_PRIORITY
	mat.set_shader_parameter("grid_size", Vector2(GRID_COLS, GRID_ROWS))
	_native_fog = ImageTexture.create_from_image(_native_fog_image())
	mat.set_shader_parameter("fog_cells", _native_fog)
	overlay.material_override = mat
	camera.add_child(overlay)


func _native_fog_image() -> Image:
	var mask := Image.create_empty(GRID_COLS, GRID_ROWS, false, Image.FORMAT_R8)
	for y in range(GRID_ROWS):
		for x in range(GRID_COLS):
			var cell := Vector2i(x, y)
			if not fog_visible_cells.has(cell):
				var opacity := 0.58 if fog_explored_cells.has(cell) else 0.94
				mask.set_pixel(x, y, Color(opacity, 0, 0))
	return mask


func set_fog(visible_cells: Dictionary, explored_cells: Dictionary) -> void:
	if fog_visible_cells == visible_cells and fog_explored_cells == explored_cells:
		return
	super.set_fog(visible_cells, explored_cells)
	if _native_fog != null:
		_native_fog.update(_native_fog_image())
		if _environment_view.render_target_update_mode != SubViewport.UPDATE_ALWAYS:
			_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE


func _draw_fog_of_war() -> void:
	if _native_fog == null:
		super._draw_fog_of_war()


func rotate_environment(steps: int) -> void:
	environment_quarter_turns = posmod(environment_quarter_turns + steps, 4)
	var camera := _environment_view.get_camera_3d()
	_update_render_window(1.0, Vector2(_environment_view.size))
	camera.position = camera.position.rotated(Vector3.UP, steps * PI * .5)
	camera.look_at(Vector3.ZERO)
	_update_environment_uvs(camera)
	_compute_rect()
	if _actor_models.is_empty():
		_environment_view.render_target_update_mode = SubViewport.UPDATE_ONCE
	queue_redraw()


func _update_environment_uvs(camera: Camera3D) -> void:
	_full_camera_position = camera.position
	_full_camera_size = camera.size
	_environment_uvs.clear()
	# Sample the projected ground rectangle so elevated objects gain depth
	# while ground positions still match the existing tactical grid.
	var half_width := GRID_COLS * .5
	var half_depth := GRID_ROWS * .5
	for corner in [
		Vector3(-half_width, 0, -half_depth), Vector3(half_width, 0, -half_depth),
		Vector3(half_width, 0, half_depth), Vector3(-half_width, 0, half_depth),
	]:
		_environment_uvs.append(camera.unproject_position(corner) / Vector2(_environment_view.size))


func weapon_animation_action(key: String, action_name: String, fallback: String, adjacent := false) -> String:
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	if is_instance_valid(actor):
		if actor.has_meta("tripo_weapon_hold"):
			actor.get_meta("tripo_weapon_hold").select_action(action_name)
		if actor.has_meta("studio_sidearm"):
			preload("res://scripts/studio_battle_cast.gd").select_visual(actor, action_name)
		if action_name == "Plasma Burst" and actor.has_meta("carbine_muzzle"):
			return "carbine_fire"
		if action_name == "Silent Kill" and actor.has_meta("knife_equipment"):
			return "knife_melee"
		var player := actor.get_meta("animation_player", null) as AnimationPlayer
		if adjacent and fallback == "fire" and player != null and player.has_animation(&"ShootClose"):
			return "close_fire"
	return fallback


func weapon_muzzle_position(key: String, tokens: Dictionary, sample_time := 0.22, missile := false) -> Vector2:
	if not is_instance_valid(tokens.get(key)):
		return Vector2.INF
	_sync_environment_actors(tokens, "", key)
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	if actor == null or not actor.visible:
		return Vector2.INF
	var socket := actor.get_meta("missile_muzzle") as Node3D if missile and actor.has_meta("missile_muzzle") else null
	if socket == null and actor.has_meta("weapon_muzzle_socket"):
		socket = actor.get_meta("weapon_muzzle_socket") as Node3D
	var skeleton := actor.get_meta("weapon_muzzle_skeleton") as Skeleton3D if actor.has_meta("weapon_muzzle_skeleton") else null
	var tripo_hold: Node = actor.get_meta("tripo_weapon_hold") if not missile and actor.has_meta("tripo_weapon_hold") else null
	var player := actor.get_meta("animation_player") as AnimationPlayer
	if player == null or player.assigned_animation not in ["Shoot", "ShootClose", "MissileSalvo", "CarbineFire"]:
		return Vector2.INF
	var tripo_muzzle: bool = tripo_hold != null and player.assigned_animation == &"Shoot" and tripo_hold.has_muzzle()
	if socket == null and skeleton == null and not tripo_muzzle and player.assigned_animation != &"CarbineFire":
		return Vector2.INF
	if player.assigned_animation == "CarbineFire":
		socket = actor.get_meta("carbine_muzzle", null) as Node3D
		if socket == null:
			return Vector2.INF
	var elapsed := player.current_animation_position
	player.seek(minf(sample_time, player.current_animation_length), true)
	if tripo_muzzle:
		var tip: Vector3 = tripo_hold.muzzle_at_current_pose()
		player.seek(elapsed, true)
		return _environment_point_to_world(tip)
	if player.assigned_animation in ["Shoot","CarbineFire"] and actor.has_meta("studio_driver"):
		var driver: Node = actor.get_meta("studio_driver")
		if driver.has_method("shared_grip") and driver.action_visual and driver.carry and driver.carry.has_meta("emitter"):
			driver.sync_pose()
			var tip: Vector3 = driver.carry.to_global(driver.carry.get_meta("emitter"))
			player.seek(elapsed,true)
			driver.sync_pose()
			return _environment_point_to_world(tip)
	var bone := int(actor.get_meta("weapon_muzzle_bone", -1))
	var point: Vector3
	if socket != null:
		point = socket.global_position
		var attachment := socket.get_parent() as BoneAttachment3D
		if attachment != null and attachment.bone_idx >= 0 and attachment.get_parent() is Skeleton3D:
			# The attachment node receives updates after animation evaluation.
			# Sample the bone directly while the player is at the firing pose.
			var owner_skeleton := attachment.get_parent() as Skeleton3D
			point = owner_skeleton.to_global(owner_skeleton.get_bone_global_pose(attachment.bone_idx) * socket.position)
	else:
		point = skeleton.to_global(skeleton.get_bone_global_pose(bone).origin)
	player.seek(elapsed, true)
	return _environment_point_to_world(point)


func _environment_point_to_world(point: Vector3) -> Vector2:
	var camera := _environment_view.get_camera_3d()
	var pixel := _render_window.position + _render_window.size * (camera.unproject_position(point) / Vector2(_environment_view.size))
	var projection := Transform2D(_environment_uvs[1] - _environment_uvs[0],
		_environment_uvs[3] - _environment_uvs[0], _environment_uvs[0])
	return uv_to_world(projection.affine_inverse() * pixel)

func psi_origin_position(key: String) -> Vector2:
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	if not is_instance_valid(actor) or not actor.visible:
		return Vector2.INF
	var origin := actor.find_child("PsiOrigin", true, false) as Node3D
	var player := actor.get_meta("animation_player", null) as AnimationPlayer
	if origin == null or player == null or player.assigned_animation != &"PsiCast":
		return Vector2.INF
	var attachment := origin.get_parent() as BoneAttachment3D
	if attachment == null or attachment.bone_idx < 0:
		return Vector2.INF
	var skeleton := attachment.get_parent() as Skeleton3D
	if skeleton == null:
		return Vector2.INF
	var elapsed := player.current_animation_position
	player.seek(minf(0.20, player.current_animation_length), true)
	var point := skeleton.to_global(skeleton.get_bone_global_pose(attachment.bone_idx) * origin.position)
	player.seek(elapsed, true)
	return to_global(_environment_point_to_world(point))


func actor_body_center(key: String) -> Vector2:
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	if not is_instance_valid(actor) or not actor.visible:
		return Vector2.INF
	var bounds: AABB = actor.get_meta("actor_bounds", AABB())
	if not bounds.has_volume():
		return Vector2.INF
	return to_global(_environment_point_to_world(actor.to_global(bounds.get_center())))

func actor_body_canvas_rect(token: Node2D) -> Rect2:
	var key := "e%d" % token.unit_id if token.is_enemy else "p%d" % token.unit_id
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	if not is_instance_valid(actor) or not actor.visible:
		return Rect2()
	var bounds: AABB = actor.get_meta("actor_bounds", AABB())
	if not bounds.has_volume():
		return Rect2()
	var canvas := get_global_transform_with_canvas()
	var rect := Rect2(canvas * _environment_point_to_world(actor.to_global(bounds.position)), Vector2.ZERO)
	for corner in range(1, 8):
		rect = rect.expand(canvas * _environment_point_to_world(actor.to_global(bounds.get_endpoint(corner))))
	return rect


func pick_native_combatant(screen_point: Vector2) -> Node2D:
	if not has_environment_model():
		return null
	var world := get_global_transform_with_canvas().affine_inverse() * screen_point
	var uv := Transform2D(_u_axis, _v_axis, iso_origin).affine_inverse() * world
	var projection := Transform2D(_environment_uvs[1] - _environment_uvs[0],
		_environment_uvs[3] - _environment_uvs[0], _environment_uvs[0])
	var pixel := ((projection * uv) - _render_window.position) / _render_window.size * Vector2(_environment_view.size)
	var camera := _environment_view.get_camera_3d()
	var start := camera.project_ray_origin(pixel)
	var end := start + camera.project_ray_normal(pixel) * camera.far
	var selected: Node2D
	var distance := INF
	for entry: Dictionary in _actor_models.values():
		var token = entry.token
		var actor: Node3D = entry.model
		if not is_instance_valid(token) or not is_instance_valid(actor):
			continue
		if not token.is_visible_in_tree() or not actor.visible or token.unit_id >= 1000 \
				or int(token.unit_data.get("hp", 0)) <= 0:
			continue
		for mesh: MeshInstance3D in actor.get_meta("pick_meshes", []):
			if not mesh.is_visible_in_tree() or mesh.mesh == null:
				continue
			var bounds := mesh.get_aabb()
			var hit: Variant = bounds.intersects_segment(mesh.to_local(start), mesh.to_local(end))
			if hit == null:
				continue
			var depth := start.distance_squared_to(mesh.to_global(hit))
			if depth < distance:
				distance = depth
				selected = token
	return selected


func sync_environment_actors(tokens: Dictionary, active_key: String, selection := "") -> void:
	_sync_environment_actors(tokens, active_key, "", selection)

func sync_environment_actor(tokens: Dictionary, key: String) -> void:
	_sync_environment_actors(tokens, "", key)

func actor_animation_player(key: String) -> AnimationPlayer:
	var actor: Node3D = _actor_models.get(key, {}).get("model")
	return actor.get_meta("animation_player", null) as AnimationPlayer if is_instance_valid(actor) else null


func _sync_environment_actors(tokens: Dictionary, active_key: String, sample_key := "", selection := "") -> void:
	if not has_environment_model():
		return
	# All actors share the same non-orthogonal projection in this sync.
	var inverse := Transform2D(_u_axis, _v_axis, iso_origin).affine_inverse()
	var projected_origin := _environment_point_to_world(Vector3.ZERO).y
	var health_height_scale := _environment_point_to_world(Vector3.UP).y - projected_origin
	var projected_y := Vector3.ZERO
	var previous_keys := _actor_models.keys() if sample_key.is_empty() else [sample_key]
	for key in previous_keys:
		if not _actor_models.has(key):
			continue
		if not tokens.has(key) or _actor_models[key].token != tokens[key]:
			_actor_models[key].model.queue_free()
			_actor_models.erase(key)
	var current_keys := tokens.keys() if sample_key.is_empty() else [sample_key]
	for key: String in current_keys:
		var token = tokens[key]
		if not is_instance_valid(token):
			continue
		if not _actor_models.has(key):
			var role := str(token.unit_data.get("role", "")).to_lower()
			var asset_type := str(token.unit_data.get("asset_type", "")).to_lower()
			var visual_key := str(token.visual_key)
			var declared_key := str(token.unit_data.get("visual_asset", ""))
			if key.begins_with("p") and not token.is_enemy:
				var replacement := str(RETIRED_ACTOR_MODELS.get(declared_key if not declared_key.is_empty() else visual_key, ""))
				if not replacement.is_empty() and _load_actor_scene("individual/" + replacement) != null:
					declared_key = replacement

				var profile := str(token.unit_data.get("studio_profile", ""))
				var story_models: Array = TRIPO_STORY_MODELS.get(profile, [])
				if not story_models.is_empty() and declared_key == story_models[0]:
					var tripo_key := str(story_models[1])
					if _load_actor_scene("individual/" + tripo_key) != null:
						declared_key = tripo_key
			var has_arcade_model := declared_key.begins_with("arcade_tripo_agent_") \
				and declared_key.is_valid_identifier() and _load_actor_scene("individual/" + declared_key) != null
			if key.begins_with("p") and not token.is_enemy and not has_arcade_model:
				declared_key = preload("res://scripts/studio_battle_cast.gd").animation_source(token.unit_data, declared_key)
			if declared_key.is_empty() and key.begins_with("e") and role != "vehicle":
				var theme := str(token.unit_data.get("enemy_theme", "")).to_lower().replace(" ", "_")
				var subtype := str(token.unit_data.get("enemy_subtype", "grunt")).to_lower()
				if not theme.is_empty() and theme != "generic":
					declared_key = "enemy_%s_%s" % [theme, subtype]
			# Native asset identity does not depend on the matching sprite loading.
			if declared_key.is_valid_identifier() and _load_actor_scene("individual/" + declared_key) != null:
				visual_key = declared_key
			elif LEGACY_SPECIALIST_MODELS.has(declared_key):
				var specialist: String = LEGACY_SPECIALIST_MODELS[declared_key]
				if _load_actor_scene("individual/" + specialist) != null:
					visual_key = specialist
			var kind := "vehicle" if key.begins_with("v") or role == "vehicle" else (
				"robot" if role == "robot" or asset_type.ends_with("_robot") else
				"enemy" if key.begins_with("e") else "agent")
			# The generic vehicle is a VTOL. Keep the tactical sprite visible
			# for a ground vehicle until its exact model is available.
			var ground_vehicle_key := str(token.unit_data.get("vehicle_key", ""))
			var legacy_ground_art: String = preload("res://scripts/encounter_generator.gd").FACTION_GROUND_VEHICLE_ART.get(
				ground_vehicle_key, "")
			if not legacy_ground_art.is_empty() and not visual_key.begins_with("vehicle_terrestrial_") \
					and (not visual_key.is_valid_identifier() or _load_actor_scene("individual/" + visual_key) == null):
				visual_key = legacy_ground_art
			if visual_key.begins_with("vehicle_terrestrial_") or not legacy_ground_art.is_empty():
				kind = ""
			var model := _instantiate_actor_model(kind, visual_key)
			if model == null:
				if not _reported_sprite_fallbacks.has(visual_key):
					_reported_sprite_fallbacks[visual_key] = true
					push_warning("Native battlefield uses a sprite for %s | model: %s | catalogue: %s" % [
						token.unit_data.get("name", key), visual_key, _actor_root])
				continue
			if key.begins_with("p") and not token.is_enemy and not has_arcade_model:
				preload("res://scripts/studio_battle_cast.gd").install(
					model, token.unit_data, ACTOR_LIGHT_LAYER, NATIVE_FOG_PRIORITY + 1)
			if key.begins_with("p") and not token.is_enemy and has_arcade_model:
				preload("res://scripts/tripo_starter_hold.gd").install_starter(
					model, visual_key, token.unit_data, _actor_root.path_join("equipment"), ACTOR_LIGHT_LAYER)
				if not model.has_meta("tripo_weapon_hold"):
					preload("res://scripts/tripo_rifle_hold.gd").install(model, visual_key, token.unit_data, ACTOR_LIGHT_LAYER)
			model.set_meta("combat_token", token)
			token.model_body_visible = false
			if token.has_defend and int(token.unit_data.get("hp", 0)) > 0:
				token.play_action("cover")
			token.queue_redraw()
			_actor_models[key] = {"token": token, "model": model}
		var actor: Node3D = _actor_models[key].model
		if sample_key.is_empty() and actor.has_meta("studio_sidearm"):
			preload("res://scripts/studio_battle_cast.gd").select_visual(actor, selection if key == active_key else "")
		token.native_health_top = health_height_scale * float(actor.get_meta("health_height", 0.0))
		var uv := inverse * Vector2(token.position)
		var target := Vector3(uv.x * GRID_COLS - GRID_COLS * .5, 0,
			uv.y * GRID_ROWS - GRID_ROWS * .5)
		var motion := target - actor.position
		var wheel_radius := float(actor.get_meta("wheel_radius", 0.0))
		var facing_offset := float(actor.get_meta("facing_offset", 0.0))
		if token.model_action == "move" or (token.model_action == "idle" and actor.get_meta("last_action", "") == "move"):
			facing_offset += float(actor.get_meta("walk_facing_offset", 0.0))
		var already_placed := bool(actor.get_meta("placed", false))
		var was_moving: bool = actor.get_meta("last_action", "") == "move"
		var travelled: bool = already_placed and (token.model_action == "move" or was_moving)
		if travelled and motion.length_squared() > .0001:
			actor.rotation.y = atan2(motion.x, motion.z) + facing_offset
		actor.position = target
		actor.set_meta("placed", true)
		actor.visible = token.visible and (token.displayed_hp() > 0 or token.model_action == "death")
		if token.unit_data.get("vehicle_key") == "vehicle_agent_vtol" and actor.has_meta("deployment_hover_base"):
			var airframe := actor.get_child(0) as Node3D
			var base_height := float(actor.get_meta("deployment_hover_base"))
			airframe.position.y = base_height if token.reduced_motion else base_height + sin(_elapsed * 2.4) * 0.045
		if wheel_radius > 0.0 and token.model_action != "move" and was_moving:
			_sync_wheel_roll(actor, motion.length(), wheel_radius)
		if actor.get_meta("action_sequence", -1) != token.model_action_sequence:
			actor.set_meta("action_sequence", token.model_action_sequence)
			var direction := inverse.basis_xform(Vector2(token.model_action_direction))
			if direction.length_squared() > .000001:
				actor.rotation.y = atan2(direction.x * GRID_COLS, direction.y * GRID_ROWS) + facing_offset
			_update_actor_clip(actor, token.model_action, true)
		if token.is_targeted:
			var body_center := actor_body_center(key)
			if body_center.is_finite():
				token.native_target_local = token.to_local(body_center)
		elif token.native_target_local.is_finite():
			token.native_target_local = Vector2.INF
		if actor.has_meta("throw_equipment"):
			var throw_player := actor.get_meta("animation_player") as AnimationPlayer
			var release_time := preload("res://scripts/combat_visual_fx.gd").THROW_RELEASE_TIME
			if throw_player.current_animation == "Shoot" and throw_player.current_animation_position >= release_time:
				for prop: Node3D in actor.get_meta("throw_equipment"):
					prop.hide()
		if actor.has_meta("vehicle_bounds") or actor.has_meta("health_vertices"):
			if projected_y == Vector3.ZERO:
				projected_y = Vector3(_environment_point_to_world(Vector3.RIGHT).y - projected_origin,
					health_height_scale, _environment_point_to_world(Vector3.BACK).y - projected_origin)
			var local_y := actor.basis.transposed() * projected_y
			if actor.has_meta("health_vertices"):
				var previous_projection: Vector3 = actor.get_meta("health_projection", Vector3.INF)
				if not previous_projection.is_equal_approx(local_y):
					var top := 0.0
					for vertex: Vector3 in actor.get_meta("health_vertices"):
						top = minf(top, local_y.dot(vertex))
					actor.set_meta("health_projection", local_y)
					actor.set_meta("health_projected_top", top)
				token.native_health_top = actor.get_meta("health_projected_top")
		if actor.has_meta("vehicle_bounds"):
			var local_y := actor.basis.transposed() * projected_y
			var bounds: AABB = actor.get_meta("vehicle_bounds")
			# The nearest roof corner depends on both camera and vehicle heading.
			var top_corner := Vector3(bounds.position.x if local_y.x >= 0.0 else bounds.end.x,
				bounds.position.y if local_y.y >= 0.0 else bounds.end.y,
				bounds.position.z if local_y.z >= 0.0 else bounds.end.z)
			token.native_health_top = local_y.dot(top_corner)
			token.native_vehicle_health_world_y = token.position.y + token.native_health_top
		if wheel_radius > 0.0 and token.model_action == "move":
			_sync_wheel_roll(actor, motion.length() if already_placed else 0.0, wheel_radius)
		var tread_player := actor.get_meta("tread_player") as AnimationPlayer if actor.has_meta("tread_player") else null
		if tread_player != null and travelled and motion.length_squared() > 0.0:
			var period := float(actor.get_meta("tread_cycle_distance"))
			_seek_distance_cycle(actor, tread_player, "Wheel_Roll", "tread_phase", motion.length(), period)
		var stride := float(actor.get_meta("walk_cycle_distance", 0.0))
		if stride > 0.0:
			if token.model_action == "move":
				if actor.has_meta("studio_driver") and token.has_meta("route_segment"):
					_align_route_step(actor,token,inverse,facing_offset)
				elif actor.has_meta("arcade_walk_corner") and token.has_meta("route_segment"):
					_align_arcade_corner(actor, token, inverse, facing_offset)
				_seek_distance_cycle(actor, actor.get_meta("animation_player"), "Walk", "walk_phase",
					motion.length() if already_placed else 0.0, stride)
			else:
				actor.set_meta("walk_phase", 0.0)
	if not sample_key.is_empty():
		return
	if not _actor_models.is_empty():
		_environment_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	_layout_native_health_bars()
	var active: Node3D = _actor_models.get(active_key, {}).get("model")
	var focus := Vector2(0.65, 0.0)
	var secondary_foci: Array[Vector3] = []
	if active != null and active.visible:
		focus = active.get_meta("cutaway_focus", focus)
		# A prop may hide the operative's legs and selection tile while
		# leaving the upper-body ray clear.
		secondary_foci.append(active.position + Vector3.UP * minf(focus.x * 0.4, 0.25))
	if show_squad_cutaway and active != null and active.visible:
		for key: String in _actor_models:
			if key == active_key or not key.begins_with("p"):
				continue
			var ally: Node3D = _actor_models[key].model
			var token = _actor_models[key].token
			if ally.visible and token.displayed_hp() > 0:
				var ally_focus: Vector2 = ally.get_meta("cutaway_focus", Vector2(0.65, 0.0))
				secondary_foci.append(ally.position + Vector3.UP * ally_focus.x)
				secondary_foci.append(ally.position + Vector3.UP * minf(ally_focus.x * 0.4, 0.25))
	for key: String in _actor_models:
		if not key.begins_with("e"):
			continue
		var entry: Dictionary = _actor_models[key]
		if entry.model.visible and entry.token.is_targeted and entry.token.displayed_hp() > 0:
			var bounds: AABB = entry.model.get_meta("actor_bounds")
			secondary_foci.append(entry.model.to_global(bounds.get_center()))
			break
	_update_environment_cutaway(
		active.position + Vector3.UP * focus.x if active != null and active.visible else Vector3.INF,
		focus.y, secondary_foci)


func _layout_native_health_bars() -> void:
	var occupied: Array[Rect2] = []
	var view := get_viewport_rect().grow(-3.0)
	for entry: Dictionary in _actor_models.values():
		var token = entry.token
		token.native_health_lift = 0.0
		if not token.visible or token.unit_id >= 1000 or int(token.unit_data.get("hp", 0)) <= 0:
			continue
		var transform: Transform2D = token.get_global_transform_with_canvas()
		var screen_rect: Rect2 = transform * token._health_bar_rect(false)
		var original_y := screen_rect.position.y
		var keep_in_view := view.intersects(screen_rect) or view.has_point(transform.origin)
		if keep_in_view:
			screen_rect.position.y = clampf(original_y, view.position.y, view.end.y - screen_rect.size.y)
		var above := _available_health_bar_y(screen_rect, occupied, -1)
		if keep_in_view and above < view.position.y:
			var below := _available_health_bar_y(screen_rect, occupied, 1)
			if below + screen_rect.size.y <= view.end.y:
				above = below
		screen_rect.position.y = above
		token.native_health_lift = original_y - screen_rect.position.y
		occupied.append(screen_rect)


func _available_health_bar_y(bar: Rect2, occupied: Array[Rect2], direction: int) -> float:
	while true:
		var candidate := bar.position.y
		for other: Rect2 in occupied:
			if other.grow(1.0).intersects(bar.grow(1.0)):
				if direction < 0:
					candidate = minf(candidate, other.position.y - bar.size.y - 2.0)
				else:
					candidate = maxf(candidate, other.end.y + 2.0)
		if candidate == bar.position.y:
			return candidate
		bar.position.y = candidate
	return bar.position.y


func _register_environment_occluders(scene: Node3D) -> void:
	for node in scene.find_children("Occludable_*", "Node3D", true, false):
		var group := node as Node3D
		var bounds: Array[AABB] = []
		for child in group.find_children("*", "MeshInstance3D", true, false):
			var mesh := child as MeshInstance3D
			if mesh.visible and mesh.mesh != null:
				var pieces := mesh.find_children("CutawayBounds_*", "Node3D", false, false)
				if pieces.is_empty():
					bounds.append(mesh.global_transform * mesh.get_aabb())
				else:
					# Batched geometry keeps the individual bounds used for scenery cutaway.
					for piece: Node3D in pieces:
						bounds.append(piece.global_transform * AABB(-Vector3.ONE * 0.5, Vector3.ONE))
		if group.visible and not bounds.is_empty():
			_occluders.append({"group": group, "bounds": bounds})


func _update_environment_cutaway(target: Vector3, span := 0.0, secondary_foci: Array[Vector3] = []) -> void:
	var camera := _environment_view.get_camera_3d()
	if target == _cutaway_target and camera.position == _cutaway_camera and span == _cutaway_span and secondary_foci == _cutaway_secondary:
		return
	_cutaway_target = target
	_cutaway_span = span
	_cutaway_camera = camera.position
	_cutaway_secondary = secondary_foci
	var origin := Vector3.ZERO
	if target != Vector3.INF:
		origin = camera.project_ray_origin(camera.unproject_position(target))
	var lateral := camera.global_basis.x * span
	var secondary_origins: Array[Vector3] = []
	for secondary_focus in secondary_foci:
		secondary_origins.append(camera.project_ray_origin(camera.unproject_position(secondary_focus)))
	for entry in _occluders:
		var blocked := false
		if target != Vector3.INF:
			for bounds: AABB in entry.bounds:
				if bounds.intersects_segment(origin, target) != null or (span > 0.0 and (
					bounds.intersects_segment(origin - lateral, target - lateral) != null or
					bounds.intersects_segment(origin + lateral, target + lateral) != null)):
					blocked = true
					break
				for index in secondary_foci.size():
					if bounds.intersects_segment(secondary_origins[index], secondary_foci[index]) != null:
						blocked = true
						break
				if blocked:
					break
		entry.group.visible = not blocked


func _instantiate_actor_model(kind: String, visual_key: String = "") -> Node3D:
	var scene: PackedScene
	var model_key := "individual/" + visual_key
	if visual_key.is_valid_identifier():
		scene = _load_actor_scene(model_key)
	if scene == null:
		var chassis := visual_key.get_slice("_", visual_key.get_slice_count("_") - 1)
		var family := visual_key.trim_suffix("_" + chassis)
		if family in ["enemy_corp_37_robot", "enemy_corp_samurai_robot",
				"enemy_corp_37_power_armor", "enemy_corp_samurai_power_armor"]:
			var counterpart: String = {"sniper": "elite", "psi": "commander"}.get(chassis, "")
			if not counterpart.is_empty():
				model_key = "individual/" + family + "_" + counterpart
				scene = _load_actor_scene(model_key)
	var exact_aerial := scene != null and visual_key.begins_with("vehicle_aerial_")
	var is_wreck := visual_key.begins_with("vehicle_aerial_") and visual_key.ends_with("_crashed")
	if scene == null and not kind.is_empty() and not is_wreck:
		model_key = kind
		scene = _load_actor_scene(kind)
	if scene == null:
		return null
	var actor := Node3D.new()
	actor.set_meta("catalogue_model_key", model_key)
	var body := scene.instantiate() as Node3D
	_environment_view.add_child(actor)
	actor.add_child(body)
	var pick_meshes := body.find_children("*", "MeshInstance3D", true, false)
	for mesh: MeshInstance3D in pick_meshes:
		mesh.layers |= ACTOR_LIGHT_LAYER
		if kind in ["agent", "enemy", "robot"] and mesh.mesh != null:
			# Combatant visibility is resolved by the token's tactical cell.
			# Keep opaque equipment and bodies depth-tested against the map, but
			# draw their color after the per-fragment fog applied to scenery.
			for surface in mesh.mesh.get_surface_count():
				var source := mesh.get_active_material(surface) as BaseMaterial3D
				if source == null or source.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
					continue
				var material := source.duplicate() as BaseMaterial3D
				# Temper baked highlights on body atlases while preserving weapons.
				if source.resource_name == "Material_0":
					var body_grade := 1.0
					match model_key:
						"individual/agent_samurai", "individual/agent_diverse_04_trench_sniper":
							body_grade = 0.78
						"individual/power_armor":
							body_grade = 0.63
						"individual/robot_combat", "individual/robot_recruit_assault", "individual/robot_recruit_sentinel":
							body_grade = 0.72
					var albedo := material.albedo_color
					material.albedo_color = Color(albedo.r * body_grade, albedo.g * body_grade, albedo.b * body_grade, albedo.a)
				material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
				material.render_priority = NATIVE_FOG_PRIORITY + 1
				mesh.set_surface_override_material(surface, material)
	var model_scale := 1.0
	if kind == "agent" and model_key.begins_with("individual/arcade_tripo_agent_"):
		var skinned_meshes := pick_meshes.filter(func(mesh: Node) -> bool:
			return mesh is MeshInstance3D and mesh.skin != null)
		var bounds := _visible_mesh_bounds(skinned_meshes)
		# Older Tripo exports use unit-height normalization.
		if bounds.size.y > 0.001 and bounds.size.y < 1.35:
			var humanoid_scale := 1.8 / bounds.size.y
			body.scale *= humanoid_scale
			body.position.y = (body.position.y - bounds.position.y) * humanoid_scale
	if visual_key == "robot_support":
		# Keep the small rotorcraft readable and clear of the board as it settles.
		body.scale *= 1.35
		body.position.y += 0.18
		actor.set_meta("cutaway_focus", Vector2(0.28, 0.38))
	if visual_key == "robot_combat" or visual_key.begins_with("robot_recruit_"):
		actor.set_meta("cutaway_focus", Vector2(0.65, 0.42))
	if visual_key == "robot_k9_breacher":
		body.scale *= 0.55
	if visual_key in ["enemy_corp_37_robot_sniper", "enemy_corp_samurai_robot_sniper",
			"enemy_corp_37_robot_psi", "enemy_corp_samurai_robot_psi"]:
		body.scale *= 0.73
	if exact_aerial or visual_key in [
		"vehicle_terrestrial_civil_01_neon_taxi",
		"vehicle_terrestrial_civil_02_courier_van",
		"vehicle_terrestrial_civil_03_street_food_truck",
		"vehicle_terrestrial_civil_04_armored_ambulance",
		"vehicle_terrestrial_civil_05_executive_sedan",
		"vehicle_terrestrial_civil_06_utility_crawler",
		"vehicle_terrestrial_civil_07_cargo_hauler",
		"vehicle_terrestrial_civil_08_family_transport",
		"vehicle_terrestrial_civil_09_delivery_rover",
		"vehicle_terrestrial_civil_10_bus_shuttle",
		"vehicle_terrestrial_military_01_battle_tank",
		"vehicle_terrestrial_military_02_missile_truck",
		"vehicle_terrestrial_military_03_apc",
		"vehicle_terrestrial_military_04_riot_crawler",
		"vehicle_terrestrial_military_05_railgun_destroyer",
		"vehicle_terrestrial_military_06_recon_buggy",
		"vehicle_terrestrial_military_07_drone_command_halftrack",
		"vehicle_terrestrial_military_08_mine_clearer",
		"vehicle_terrestrial_military_09_anti_air_truck",
		"vehicle_terrestrial_military_10_shield_generator_carrier",
	]:
		# These exports are centered, one-unit meshes. The tactical ground plane
		# stays at zero and the vehicle model spans about two cells.
		var bounds := _visible_mesh_bounds(pick_meshes)
		model_scale = 2.2
		body.scale *= model_scale
		body.position.y -= bounds.position.y * model_scale
		if body.find_child("HoverAirframe", true, false) != null:
			body.position.y += 0.18
		if visual_key == "vehicle_aerial_military_01_vtol_gunship":
			body.position.y += 0.20
			actor.set_meta("deployment_hover_base", body.position.y)
	if body.find_child("TankHull", true, false) != null or visual_key in [
		"vehicle_terrestrial_military_07_drone_command_halftrack",
		"vehicle_terrestrial_military_08_mine_clearer",
	]:
		actor.set_meta("facing_offset", -PI * 0.5)
	var players := body.find_children("*", "AnimationPlayer", true, false)
	if not players.is_empty():
		actor.set_meta("drawn_equipment", body.find_children("EquipmentDrawn_*", "Node3D", true, false))
		if body.find_child("EquipmentDrawnInCover", true, false) != null:
			actor.set_meta("draw_equipment_in_cover", true)
		actor.set_meta("holstered_equipment", body.find_children("EquipmentHolstered_*", "Node3D", true, false))
		actor.set_meta("melee_equipment", body.find_children("EquipmentMelee_*", "Node3D", true, false))
		var knife := body.find_children("EquipmentKnife_*", "Node3D", true, false)
		if not knife.is_empty():
			for part: Node3D in knife:
				part.hide()
			actor.set_meta("knife_equipment", knife)
		actor.set_meta("heal_equipment", body.find_children("EquipmentHeal_*", "Node3D", true, false))
		var carry_equipment := body.find_children("EquipmentCarry_*", "Node3D", true, false)
		if not carry_equipment.is_empty():
			actor.set_meta("carry_equipment", carry_equipment)
		var psi_equipment := body.find_children("EquipmentPsi_*", "Node3D", true, false)
		if not psi_equipment.is_empty():
			for part: Node3D in psi_equipment:
				part.hide()
			actor.set_meta("psi_equipment", psi_equipment)
		var throw_equipment := body.find_children("EquipmentThrown_*", "Node3D", true, false)
		if not throw_equipment.is_empty():
			actor.set_meta("throw_equipment", throw_equipment)
		var player := players[0] as AnimationPlayer
		actor.set_meta("animation_player", player)
		var equipped_novatek := model_key == "individual/enemy_novatek_hybrid_heavy" \
			and body.find_child("EquipmentDrawn_NovatekShotgun", true, false) != null
		if equipped_novatek:
			# The equipped model and its locomotion face local -Z.
			actor.set_meta("facing_offset", PI)
		if model_key == "individual/enemy_novatek_hybrid_psi" \
			and body.find_child("NovatekPsiForwardNegativeX", true, false) != null:
			actor.set_meta("facing_offset", PI * 0.5)
		var rigged_novatek_sniper := model_key == "individual/enemy_novatek_hybrid_sniper" \
			and body.find_child("NovatekSniperBoreReference", true, false) != null
		if rigged_novatek_sniper:
			actor.set_meta("facing_offset", 0.74)
			actor.set_meta("walk_facing_offset", 0.608144389 - 0.74)
		if model_key == "individual/agent_diverse_04_trench_sniper":
			# The reconstructed coat and face point along +X in this GLB.
			actor.set_meta("walk_facing_offset", -PI * 0.5)
			_restore_sniper_walk(actor, player)
		var carbine := body.find_children("EquipmentCarbine_*", "Node3D", true, false)
		for part: Node3D in carbine:
			part.hide()
		var carbine_muzzle := body.find_child("CarbineMuzzle", true, false) as Node3D
		if not carbine.is_empty() and carbine_muzzle != null and player.has_animation("CarbineFire"):
			actor.set_meta("carbine_equipment", carbine)
			actor.set_meta("carbine_muzzle", carbine_muzzle)
		if visual_key in ["vehicle_terrestrial_military_01_battle_tank", "vehicle_terrestrial_military_05_railgun_destroyer"] \
				and body.find_child("TankTrackShoes", true, false) != null:
			_keep_scanned_road_wheels_static(player)
		for skeleton: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
			var muzzle_bone := skeleton.find_bone("ThrowReleaseSocket")
			if muzzle_bone < 0:
				muzzle_bone = skeleton.find_bone("WeaponMuzzle")
			if muzzle_bone >= 0:
				actor.set_meta("weapon_muzzle_skeleton", skeleton)
				actor.set_meta("weapon_muzzle_bone", muzzle_bone)
				break
		if not actor.has_meta("weapon_muzzle_skeleton"):
			var socket := body.find_child("WeaponMuzzle", true, false) as Node3D
			if socket != null:
				actor.set_meta("weapon_muzzle_socket", socket)
		var missile_muzzle := body.find_child("MissileMuzzle", true, false) as Node3D
		if missile_muzzle != null and player.has_animation("MissileSalvo"):
			actor.set_meta("missile_muzzle", missile_muzzle)
		if player.has_animation("Walk") and kind in ["agent", "enemy", "robot"]:
			var cycle_tiles := BIPED_WALK_CYCLE_TILES
			var walk_cycle_marker := body.find_child("WalkCycleDistance", true, false) as Node3D
			# The marker's local X records the distance per cycle in board tiles.
			if walk_cycle_marker != null and is_finite(walk_cycle_marker.position.x) and walk_cycle_marker.position.x > 0.0:
				cycle_tiles = walk_cycle_marker.position.x
			elif visual_key in CALIBRATED_ARCADE_WALK_MODELS:
				cycle_tiles = float(CALIBRATED_ARCADE_WALK_MODELS[visual_key])
				actor.set_meta("arcade_walk_corner", true)
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key in ARCADE_ARMOR_WALK_TUNING:
				var tuning: Array = ARCADE_ARMOR_WALK_TUNING[visual_key]
				cycle_tiles = float(tuning[0])
				if tuning[1]:
					actor.set_meta("arcade_walk_corner", true)
					actor.set_meta("walk_blend_seconds", 0.16)
			elif equipped_novatek:
				cycle_tiles = 0.836674
			elif rigged_novatek_sniper:
				cycle_tiles = 0.813089
			elif visual_key == "robot_k9_breacher":
				cycle_tiles = 0.40
			elif visual_key in ["enemy_giant_robot_02_quadruped_siege",
					"enemy_giant_robot_07_drone_carrier", "enemy_giant_robot_09_spider_tank"]:
				cycle_tiles = 0.72
			actor.set_meta("walk_cycle_distance", cycle_tiles)
			if visual_key == "enemy_psi" and body.find_child("PsiCoatWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.24)
			elif visual_key == "enemy_commander" and body.find_child("CommanderWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key == "enemy_corp_37_commander" and body.find_child("Corp37CommanderWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key == "enemy_corp_37_elite" and body.find_child("Corp37EliteWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key == "enemy_corp_37_grunt" and body.find_child("Corp37GruntWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key == "enemy_corp_37_heavy" and body.find_child("Corp37HeavyWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.16)
			elif visual_key == "enemy_raider_01_sawblade_marauder" \
					and body.find_child("SawbladeWalkBlend", true, false) != null:
				actor.set_meta("walk_blend_seconds", 0.18)
				if body.find_child("SawbladeDetachedSaw", true, false) != null:
					for skeleton: Skeleton3D in body.find_children("*", "Skeleton3D", true, false):
						var saw := skeleton.find_bone("SawGrip")
						var hand := skeleton.find_bone("RightHand")
						if saw < 0 or hand < 0 or skeleton.get_bone_parent(saw) >= 0:
							continue
						var hold := preload("res://scripts/sawblade_weapon_hold.gd").new()
						hold.name = "SawbladeWeaponHold"
						hold.animation_player = player
						hold.saw = saw
						hold.hand = hand
						hold.hold_transform = skeleton.get_bone_global_rest(hand).affine_inverse() * skeleton.get_bone_global_rest(saw)
						if body.find_child("SawbladeEarlyRelease", true, false) != null:
							hold.release_seconds = 0.30
						skeleton.add_child(hold)
						break
		var wheel := body.find_child("VehicleWheel_*", true, false) as MeshInstance3D
		if wheel == null:
			wheel = body.find_child("CargoWheel_*", true, false) as MeshInstance3D
		if wheel != null and player.has_animation("Wheel_Roll"):
			actor.set_meta("wheel_radius", wheel.get_aabb().size.y * 0.5 * model_scale)
			# The mounted Scout is authored along the forward Z axis.
			if body.find_child("BikeScoutMounted", true, false) == null:
				actor.set_meta("facing_offset", -PI * 0.5)
		var tread_profile: Vector3 = {
			"vehicle_terrestrial_civil_06_utility_crawler": Vector3(0.55, 0.095, 6),
			"vehicle_terrestrial_military_04_riot_crawler": Vector3(0.620922, 0.06, 7),
			"vehicle_terrestrial_military_07_drone_command_halftrack": Vector3(0.62, 0.052, 7),
			"vehicle_terrestrial_military_08_mine_clearer": Vector3(0.63, 0.078, 6),
		}.get(visual_key, Vector3.ZERO)
		if visual_key == "vehicle_terrestrial_military_01_battle_tank" and wheel == null:
			tread_profile = Vector3(0.494, 0.058, 8)
		elif visual_key == "vehicle_terrestrial_military_05_railgun_destroyer" and wheel == null:
			tread_profile = Vector3(0.493, 0.048, 8)
		elif body.find_child("TripoTrackedService", true, false) != null:
			if visual_key == "vehicle_terrestrial_military_07_drone_command_halftrack":
				tread_profile = Vector3(0.628, 0.066, 6)
			elif visual_key == "vehicle_terrestrial_military_08_mine_clearer":
				tread_profile = Vector3(0.425, 0.077, 8)
		if tread_profile != Vector3.ZERO and player.has_animation("Wheel_Roll") \
				and body.find_child("TankTrackShoes", true, false) != null:
			var tread_player := AnimationPlayer.new()
			tread_player.root_node = player.root_node
			var library := AnimationLibrary.new()
			library.add_animation("Wheel_Roll", player.get_animation("Wheel_Roll"))
			tread_player.add_animation_library("", library)
			player.get_parent().add_child(tread_player)
			tread_player.play("Wheel_Roll")
			tread_player.pause()
			tread_player.seek(0.0, true)
			actor.set_meta("tread_player", tread_player)
			actor.set_meta("facing_offset", -PI * 0.5)
			# The Blender loop advances a whole number of the 36 shoe pitches.
			actor.set_meta("tread_cycle_distance",
				model_scale * 2.0 * (tread_profile.x + PI * tread_profile.y) * tread_profile.z / 36.0)
		player.animation_finished.connect(_on_actor_clip_finished.bind(actor))
		_update_actor_clip(actor, "idle")
	# Headless catalogue imports have no rendering skeleton for pose baking.
	var project_silhouette := visual_key.begins_with("enemy_giant_robot_") and DisplayServer.get_name() != "headless"
	if project_silhouette and actor.has_meta("animation_player"):
		# The baked idle pose accounts for skeleton transforms missing from mesh bounds.
		actor.get_meta("animation_player").advance(0.0)
	var health_height := 0.0
	var actor_bounds := AABB()
	var project_vehicle_bounds := model_scale > 1.0
	var health_vertices := PackedVector3Array()
	for mesh: MeshInstance3D in pick_meshes:
		if mesh.is_visible_in_tree() and mesh.mesh != null:
			var mesh_to_actor := actor.global_transform.affine_inverse() * mesh.global_transform
			if project_silhouette:
				var silhouette_mesh: Mesh = mesh.mesh if mesh.skin == null else mesh.bake_mesh_from_current_skeleton_pose()
				if silhouette_mesh == null:
					silhouette_mesh = mesh.mesh
				for surface in silhouette_mesh.get_surface_count():
					for vertex: Vector3 in silhouette_mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
						health_vertices.append(mesh_to_actor * vertex)
			var bounds := mesh_to_actor * mesh.get_aabb()
			health_height = maxf(health_height, bounds.end.y)
			actor_bounds = actor_bounds.merge(bounds) if actor_bounds.has_volume() else bounds
	if not health_vertices.is_empty():
		actor.set_meta("health_vertices", health_vertices)
	actor.set_meta("health_height", health_height)
	actor.set_meta("actor_bounds", actor_bounds)
	actor.set_meta("pick_meshes", pick_meshes)
	if project_vehicle_bounds:
		actor.set_meta("vehicle_bounds", actor_bounds.merge(AABB()))
	return actor


func _visible_mesh_bounds(meshes: Array[Node]) -> AABB:
	var bounds := AABB()
	var found := false
	for mesh: MeshInstance3D in meshes:
		if mesh.mesh == null or not mesh.is_visible_in_tree():
			continue
		var mesh_bounds := mesh.global_transform * mesh.get_aabb()
		bounds = bounds.merge(mesh_bounds) if found else mesh_bounds
		found = true
	return bounds


func _restore_sniper_walk(actor: Node3D, player: AnimationPlayer) -> void:
	if not player.has_animation("Walk"):
		return
	# The rifle-grip export attenuated the whole gait to 30%, including the legs.
	# Restore forward swing and bring the planted firing stance inward for walking.
	var walk := player.get_animation("Walk").duplicate() as Animation
	var animation_root := player.get_node(player.root_node)
	for track in walk.get_track_count():
		if walk.track_get_type(track) != Animation.TYPE_ROTATION_3D:
			continue
		var path := walk.track_get_path(track)
		var bone_name := String(path.get_concatenated_subnames())
		if not bone_name.begins_with("thigh_") and not bone_name.begins_with("calf_") \
				and not bone_name.begins_with("foot_") and not bone_name.begins_with("ball_"):
			continue
		var skeleton := animation_root.get_node_or_null(NodePath(path.get_concatenated_names())) as Skeleton3D
		if skeleton == null:
			continue
		var bone := skeleton.find_bone(bone_name)
		if bone < 0:
			continue
		var rest := skeleton.get_bone_rest(bone).basis.get_rotation_quaternion()
		var parent := skeleton.get_bone_parent(bone)
		var parent_basis := skeleton.global_basis * skeleton.get_bone_global_rest(parent).basis
		var up := (parent_basis.inverse() * actor.global_basis.y).normalized()
		var gait_yaw := Quaternion(up, PI * 0.5)
		var stance := Quaternion.IDENTITY
		if bone_name.begins_with("thigh_"):
			var old_forward := (parent_basis.inverse() * actor.global_basis.z).normalized()
			var new_forward := (parent_basis.inverse() * actor.global_basis.x).normalized()
			var side := 1.0 if bone_name.ends_with("_l") else -1.0
			stance = Quaternion(new_forward, deg_to_rad(10.0 * side)) \
				* Quaternion(old_forward, deg_to_rad(-21.0 * side))
		for key in walk.track_get_key_count(track):
			var pose: Quaternion = walk.track_get_key_value(track, key)
			var swing := rest.slerp(pose, 2.0) * rest.inverse()
			walk.track_set_key_value(track, key, (stance * gait_yaw * swing * gait_yaw.inverse() * rest).normalized())
	var library := player.get_animation_library("").duplicate() as AnimationLibrary
	library.remove_animation("Walk")
	library.add_animation("Walk", walk)
	player.remove_animation_library("")
	player.add_animation_library("", library)


func _keep_scanned_road_wheels_static(player: AnimationPlayer) -> void:
	if not player.has_animation("Wheel_Roll"):
		return
	# The scanned wheel meshes include fragments of the surrounding track.
	# Animate the separate track shoes to keep those fragments above the road.
	var roll := player.get_animation("Wheel_Roll").duplicate() as Animation
	for index in range(roll.get_track_count() - 1, -1, -1):
		var path := roll.track_get_path(index)
		var target := String(path.get_concatenated_names()).get_file()
		if target.begins_with("VehicleWheel_"):
			roll.remove_track(index)
	var library := player.get_animation_library("").duplicate() as AnimationLibrary
	library.remove_animation("Wheel_Roll")
	library.add_animation("Wheel_Roll", roll)
	player.remove_animation_library("")
	player.add_animation_library("", library)


func _sync_wheel_roll(actor: Node3D, distance: float, radius: float) -> void:
	_seek_distance_cycle(actor, actor.get_meta("animation_player"), "Wheel_Roll", "wheel_phase", distance, TAU * radius)


func _align_arcade_corner(actor: Node3D, token: Node2D, inverse: Transform2D, offset: float) -> void:
	var segment: Dictionary = token.get_meta("route_segment")
	var scale := Vector2(GRID_COLS, GRID_ROWS)
	var direction := inverse.basis_xform(segment.end - segment.start) * scale
	if not is_equal_approx(direction.length(), 1.0):
		return
	var remaining := clampf((inverse.basis_xform(segment.end - token.position) * scale).dot(direction), 0.0, 1.0)
	var neighbour: Vector2 = segment.before if remaining > 0.5 else segment.after
	var heading := atan2(direction.x, direction.y)
	if not neighbour.is_zero_approx():
		var adjacent := inverse.basis_xform(neighbour) * scale
		var distance_to_corner := minf(remaining, 1.0 - remaining)
		var weight := 0.5 * (1.0 - smoothstep(0.0, 0.4, distance_to_corner))
		heading = lerp_angle(heading, atan2(adjacent.x, adjacent.y), weight)
	actor.rotation.y = heading + offset


func _align_route_step(actor: Node3D, token: Node2D, inverse: Transform2D, offset: float) -> void:
	var segment: Dictionary = token.get_meta("route_segment")
	var driver: Node = actor.get_meta("studio_driver")
	var stance = driver.stance
	stance.corner_weight = 0.
	stance.track_yaw = 0.
	stance.route_phase = INF
	stance.remaining = INF
	var size := Vector2(GRID_COLS,GRID_ROWS)
	var direction := inverse.basis_xform(segment.end-segment.start)*size
	# Only standard single-cell route legs have a known landing phase.
	if absf(direction.length()-1.) > .001:
		return
	var left := clampf((inverse.basis_xform(segment.end-token.position)*size).length(),0.,1.)
	var heading := atan2(direction.x,direction.y)
	var neighbour: Vector2 = segment.before if left > .5 else segment.after
	if not neighbour.is_zero_approx():
		var adjacent := inverse.basis_xform(neighbour)*size
		var mix_weight := .5*smoothstep(.15,.5,absf(left-.5))
		var angle := angle_difference(heading,atan2(adjacent.x,adjacent.y))
		heading += angle*mix_weight
		if absf(absf(angle)-PI/2.) < .001:
			var along := left if left <= .5 else left-1.
			stance.corner_weight = 1.-smoothstep(.25,.46,absf(along))
			stance.corner_yaw = angle*(.5-mix_weight)
			stance.track_yaw = -angle*mix_weight*smoothstep(0.,.25,absf(along))
			stance.corner_offset = Vector3(direction.x,0,direction.y).rotated(Vector3.UP,-heading)*along
	actor.rotation.y = heading+offset
	stance.route_phase = 1.-left
	stance.remaining = left if segment.after == Vector2.ZERO else INF

func _seek_distance_cycle(actor: Node3D, player: AnimationPlayer, clip: StringName,
		phase_key: StringName, distance: float, period: float) -> void:
	var length := player.get_animation(clip).length
	var phase := float(actor.get_meta(phase_key, 0.0))
	phase = fposmod(phase + distance / period * length, length)
	# Let the mixer advance the departure blend while the route controls the clip phase.
	if clip != &"Walk" or Time.get_ticks_msec() >= int(actor.get_meta("walk_blend_deadline", 0)):
		player.pause()
	var sample := phase
	if clip == "Walk" and actor.has_meta("studio_driver"):
		var driver: Node = actor.get_meta("studio_driver")
		if not driver.arrival:
			if is_inf(driver.stance.departure):
				driver.start_walk()
			driver.stance.departure = minf(.75,driver.stance.departure+distance/period)
			if is_finite(driver.stance.route_phase):
				# A frame spanning a corner cuts across the two segments.
				# Re-anchor to the actual endpoint instead of that chord.
				phase = driver.stance.route_phase*length
			sample = fposmod(phase+.25*length,length)
	player.seek(sample, true)
	actor.set_meta(phase_key, phase)


func _prepare_albedo_sampling(meshes: Array[Node]) -> void:
	var sampled_textures: Dictionary = {}
	var sampled_materials: Dictionary = {}
	for mesh: MeshInstance3D in meshes:
		for surface in mesh.get_surface_override_material_count():
			var material := mesh.get_active_material(surface) as BaseMaterial3D
			if material == null or sampled_materials.has(material):
				continue
			sampled_materials[material] = true
			material.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
			var atlas := material.albedo_texture
			if atlas == null:
				continue
			if not sampled_textures.has(atlas):
				var pixels := atlas.get_image()
				sampled_textures[atlas] = atlas
				if pixels != null and not pixels.is_compressed() and not pixels.has_mipmaps() \
						and pixels.generate_mipmaps() == OK:
					sampled_textures[atlas] = ImageTexture.create_from_image(pixels)
			material.albedo_texture = sampled_textures[atlas]


func _load_actor_scene(asset_key: String) -> PackedScene:
	if not _actor_scenes.has(asset_key):
		var packed: PackedScene
		var model := _import_glb_scene(_actor_root.path_join(asset_key + ".glb"))
		if model != null:
			# Smooth imported actor materials before caching the scene.
			_prepare_albedo_sampling(model.find_children("*", "MeshInstance3D", true, false))
			packed = PackedScene.new()
			if packed.pack(model) != OK:
				packed = null
			model.free()
		_actor_scenes[asset_key] = packed
	return _actor_scenes[asset_key]


func _on_actor_clip_finished(_clip: StringName, actor: Node3D) -> void:
	if actor.get_meta("last_action", "") in ["death", "cover"]:
		return
	var token = actor.get_meta("combat_token") if actor.has_meta("combat_token") else null
	if is_instance_valid(token) and token.has_defend and int(token.unit_data.get("hp", 0)) > 0:
		token.play_action("cover")
	else:
		_update_actor_clip(actor, "idle")


func _update_actor_clip(actor: Node3D, action: String, restart := false) -> void:
	if not actor.has_meta("animation_player"):
		return
	var player := actor.get_meta("animation_player") as AnimationPlayer
	if player == null or (not restart and actor.get_meta("last_action", "") == action):
		return
	actor.set_meta("last_action", action)
	var patterns: Array = {
		"idle": ["idle", "hard stand", "rotor_spin"],
		"move": ["walk", "wheel_roll"], "fire": ["shootstudy", "pistol_attack", "shoot"],
		"close_fire": ["shootclose"],
		"carbine_fire": ["carbinefire"],
		"missile_salvo": ["missilesalvo", "shoot"],
		"melee": ["melee", "attack"], "knife_melee": ["melee", "attack"], "servo_punch": ["melee", "attack"],
		"psi": ["psicast"], "heal": ["medicalaid"],
		"cover": ["coverstudy", "crouch"], "hit": ["hit"], "death": ["death"],
	}.get(action, [])
	var blend_cover_reaction: bool = actor.get_meta("catalogue_model_key", "") == "individual/enemy_psi" \
		and actor.has_meta("walk_blend_seconds") \
		and player.assigned_animation == &"CoverStudy" and action in ["hit", "death"]
	var blend_sawblade_death: bool = actor.get_meta("catalogue_model_key", "") == "individual/enemy_raider_01_sawblade_marauder" \
		and actor.has_meta("walk_blend_seconds") \
		and player.assigned_animation == &"Idle" and action == "death"
	if blend_cover_reaction and action == "hit" and player.has_animation(&"CoverReaction"):
		patterns = ["coverreaction", "hit"]
	for pattern: String in patterns + ["idle", "hard stand", "rotor_spin"]:
		if pattern == "wheel_roll" and actor.has_meta("tread_player"):
			continue
		for clip_name in player.get_animation_list():
			if clip_name == &"ShootClose" and action != "close_fire":
				continue
			if pattern in clip_name.to_lower():
				var looped := pattern in ["idle", "hard stand", "rotor_spin", "walk", "wheel_roll"] \
					or clip_name == "CoverStudyRotor"
				player.get_animation(clip_name).loop_mode = Animation.LOOP_LINEAR if looped else Animation.LOOP_NONE
				if actor.has_meta("studio_driver") and player.assigned_animation in ["CoverStudy","Walk"] and clip_name != player.assigned_animation:
					# Some clips omit constant tracks. Discard the previous
					# crouch and walk rotations before sampling the next clip.
					actor.get_meta("studio_driver").source.reset_bone_poses()
				if restart and not looped and not (blend_cover_reaction or blend_sawblade_death):
					player.stop()
				# Keep the selected cosmetic on its animated rig through the clip.
				var custom := actor.has_meta("studio_driver") and action in ["fire","carbine_fire","melee","knife_melee"]
				if actor.has_meta("studio_driver"):
					actor.get_meta("studio_driver").action_visual = custom
				var equipment_drawn := action in ["fire", "close_fire"] and pattern in patterns and not custom
				var cover_equipment_drawn := action == "cover" and pattern in patterns \
					and bool(actor.get_meta("draw_equipment_in_cover", false))
				for prop: Node3D in actor.get_meta("drawn_equipment", []):
					prop.visible = equipment_drawn or cover_equipment_drawn
				for prop: Node3D in actor.get_meta("carbine_equipment", []):
					prop.visible = not custom and action == "carbine_fire" and pattern in patterns
				for prop: Node3D in actor.get_meta("holstered_equipment", []):
					prop.visible = not (equipment_drawn or cover_equipment_drawn)
				for prop: Node3D in actor.get_meta("melee_equipment", []):
					prop.visible = not custom and action in ["melee", "servo_punch"] and pattern in patterns
				for prop: Node3D in actor.get_meta("knife_equipment", []):
					prop.visible = not custom and action == "knife_melee" and pattern in patterns
				for prop: Node3D in actor.get_meta("heal_equipment", []):
					prop.visible = action == "heal" and pattern in patterns
				for prop: Node3D in actor.get_meta("carry_equipment", []):
					prop.visible = (action in ["idle", "move"] and pattern in ["idle", "walk"]) \
						or (prop.name.begins_with("EquipmentCarry_CoverHit_") and action in ["cover", "hit"] and pattern in patterns)
				for prop: Node3D in actor.get_meta("psi_equipment", []):
					prop.visible = action == "psi" and pattern in patterns
				for prop: Node3D in actor.get_meta("throw_equipment", []):
					prop.visible = equipment_drawn
				var speed := 1.0
				if action == "servo_punch" and pattern in patterns:
					speed = 2.0
				elif action == "melee" and pattern in patterns \
						and str(actor.get_meta("catalogue_model_key", "")).begins_with("individual/robot_recruit_"):
					speed = preload("res://scripts/combat_visual_fx.gd").ROBOT_RECRUIT_MELEE_SPEED
				var blend := -1.0
				if blend_cover_reaction or blend_sawblade_death:
					blend = 0.18
				elif action == "idle" and "medicalaid" in player.assigned_animation.to_lower():
					blend = 0.20
				elif actor.has_meta("walk_blend_seconds") or actor.get_meta("catalogue_model_key", "") in [
					"individual/enemy_raider_15_skull_helm_heavy",
					"individual/enemy_novatek_hybrid_heavy",
				]:
					actor.remove_meta("walk_blend_deadline")
					var walk_blend := float(actor.get_meta("walk_blend_seconds", 0.16))
					if action == "idle" and player.assigned_animation in [&"Walk", &"Run"]:
						blend = walk_blend
					elif action == "move" and clip_name == &"Walk" and player.assigned_animation == &"Idle":
						blend = walk_blend
						actor.set_meta("walk_blend_deadline", Time.get_ticks_msec() + roundi(walk_blend * 1000.0))
				player.play(clip_name, blend, speed)
				return
	if action == "idle" and "wheel_roll" in player.current_animation.to_lower():
		player.pause()


func _draw_map() -> void:
	var texture_corners := PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN])
	var quad := PackedVector2Array()
	if _environment_view != null:
		# Map the cropped camera image back onto the full tactical grid.
		var projection := Transform2D(_environment_uvs[1] - _environment_uvs[0],
			_environment_uvs[3] - _environment_uvs[0], _environment_uvs[0]).affine_inverse()
		for corner in texture_corners:
			quad.append(uv_to_world(projection * (_render_window.position + corner * _render_window.size)))
		draw_polygon(quad, PackedColorArray([Color.WHITE]), texture_corners, _environment_view.get_texture())
		return
	for corner in texture_corners:
		quad.append(uv_to_world(corner))
	if map_texture!=null:draw_polygon(quad,PackedColorArray([Color.WHITE]),PackedVector2Array([Vector2.ZERO,Vector2(1,0),Vector2.ONE,Vector2(0,1)]),map_texture)
	else:draw_colored_polygon(quad,Color(.025,.055,.065))
	if surface_texture != null and surface_feather > 0.0:
		_draw_feathered_surface()
	elif surface_texture != null:
		var corners := PackedVector2Array([
			uv_to_world(surface_uv.position),
			uv_to_world(Vector2(surface_uv.end.x, surface_uv.position.y)),
			uv_to_world(surface_uv.end),
			uv_to_world(Vector2(surface_uv.position.x, surface_uv.end.y)),
		])
		var uvs := PackedVector2Array([Vector2.ZERO, Vector2.RIGHT, Vector2.ONE, Vector2.DOWN])
		if surface_vertical:
			uvs = PackedVector2Array([Vector2.DOWN, Vector2.ZERO, Vector2.RIGHT, Vector2.ONE])
		for i in range(uvs.size()):
			uvs[i] = surface_sample_uv.position + uvs[i] * surface_sample_uv.size
		draw_polygon(corners, PackedColorArray([Color.WHITE]), uvs, surface_texture)
	for prop: Node2D in _depth_props:
		if is_instance_valid(prop) and prop.visible: prop.draw_ground(self,quality)

func _draw_feathered_surface() -> void:
	var step := [0.0, surface_feather, 1.0 - surface_feather, 1.0]
	for y in range(3):
		for x in range(3):
			var points := PackedVector2Array()
			var uvs := PackedVector2Array()
			var colors := PackedColorArray()
			for offset: Vector2i in [Vector2i.ZERO, Vector2i.RIGHT, Vector2i.ONE, Vector2i.DOWN]:
				var index := Vector2i(x, y) + offset
				var fraction := Vector2(step[index.x], step[index.y])
				points.append(uv_to_world(surface_uv.position + fraction * surface_uv.size))
				uvs.append(surface_sample_uv.position + fraction * surface_sample_uv.size)
				var edge := index.x in [0, 3] or index.y in [0, 3]
				colors.append(Color(1, 1, 1, 0 if edge else 1))
			draw_polygon(points, colors, uvs, surface_texture)

func _draw_cover_nodes() -> void:
	var seen: Dictionary={}
	for cover: Dictionary in cover_nodes:
		if bool(cover.get("solid",false)):
			if not debug_walls_visible:continue
			var id:=str(cover.get("wall_id",""))
			if seen.has(id):continue
			seen[id]=true
			var polygon:=PackedVector2Array()
			for uv: Array in cover.get("outline_uv",[]):polygon.append(uv_to_world(Vector2(uv[0],uv[1])))
			if polygon.size()<3:continue
			draw_colored_polygon(polygon,Color(1,.1,.5,.22))
			polygon.append(polygon[0]);draw_polyline(polygon,Color(1,.8,.15),2*_screen_unit(),true)
		else:
			var center:=cell_to_world(cover.get("cell",Vector2i.ZERO))
			var pixel:=_screen_unit()
			draw_arc(center,13*pixel,PI,TAU,12,Color(.3,.9,1,.7),2*pixel,true)
			draw_line(center-Vector2(9,0)*pixel,center+Vector2(9,0)*pixel,Color(.3,.9,1,.7),2*pixel,true)

func _draw_objective() -> void:
	var center:=cell_to_world(objective_cell)
	var pixel:=_screen_unit()
	if objective_data.get("type", "") == "defend":
		_draw_defense_zone()
	if objective_data.get("type", "") == "containment":
		var half_width:=int(objective_data.get("breach_half_width_cells",3))
		for row in range(objective_cell.y-half_width,objective_cell.y+half_width+1):
			if row<0 or row>=GRID_ROWS:continue
			var zone:=_iso_corners_inner(Vector2i(objective_cell.x,row),.16)
			draw_colored_polygon(zone,Color(1,.08,.06,.32))
			zone.append(zone[0])
			draw_polyline(zone,Color(1,.24,.20,.95),3*pixel,true)
		draw_string(ThemeDB.fallback_font,center+Vector2(-45,-30)*pixel,"BREACH ZONE",
				HORIZONTAL_ALIGNMENT_LEFT,-1,maxi(1,roundi(12*pixel)),Color(1,.3,.24))
	var ring:=_iso_corners_inner(objective_cell,.62)
	draw_colored_polygon(ring,Color(1,.72,.18,.10))
	ring.append(ring[0])
	draw_polyline(ring,Color(1,.72,.18,.12),8*pixel,true)
	draw_polyline(ring,Color(1,.8,.3),2*pixel,true)
	draw_line(center-Vector2(0,8*pixel),center-Vector2(0,35*pixel),Color(1,.72,.18,.8),2*pixel,true)
	draw_string(ThemeDB.fallback_font,center+Vector2(9,-24)*pixel,"OBJ",HORIZONTAL_ALIGNMENT_LEFT,-1,maxi(1,roundi(14*pixel)),Color(1,.8,.3))

func set_depth_props(props: Array[Node2D]) -> void:
	_depth_props=props.duplicate()
	queue_redraw()

func token_terrain_scale() -> float:
	# Presentation only: never rescale cells, PA costs, pathfinding or LOS.
	if not top_down:return 1.0
	return source_rect.size.x*human_height_ratio/maxf(.001,iso_tw*2.0*.70*1.10)
