extends RefCounted
## Cosmetic silhouettes shared by tactical and arrival cameras.
## Draw convex outlines in the local Z/Y plane. The inset rings catch rim light.
static func panel(tool: SurfaceTool, outline: Array, width: float, color: Color) -> void:
	var center := Vector2.ZERO
	for point: Vector2 in outline:
		center += point
	center /= outline.size()
	var rings := []
	for layer in [-1.,-.83,.83,1.]:
		var ring := PackedVector3Array()
		for point: Vector2 in outline:
			var p := point.move_toward(center,3.) if absf(layer) == 1. else point
			ring.append(Vector3(layer*width,p.y,p.x)*.001)
		rings.append(ring)
	tool.set_color(color)
	for i in outline.size():
		var j := (i+1)%outline.size()
		for k in 3:
			for vertex in [rings[k][i],rings[k][j],rings[k+1][j],rings[k][i],rings[k+1][j],rings[k+1][i]]:
				tool.add_vertex(vertex)
		if i > 0 and j != 0:
			for vertex in [rings[3][0],rings[3][i],rings[3][j],rings[0][0],rings[0][j],rings[0][i]]:
				tool.add_vertex(vertex)

# Each profile is a fictional inventory icon extruded in local art space.
# Unknown items never inherit a different item's appearance.
const SHARED_ITEMS := ["plasma_carbine","sniper_rifle","gravity_lance","pulse_rifle","arc_caster","flamethrower","combat_shotgun"]
const LIGHTS := {
	"plasma_carbine":"66f3ff", "sniper_rifle":"fc7360", "combat_shotgun":"ffaf41",
	"arc_caster":"ab8cff", "gravity_lance":"73caff", "pulse_rifle":"6affb7",
	"flamethrower":"ff5426", "katana":"9ff7ff", "monoblade":"ff757f",
	"mono_knife":"79ffe3", "stun_baton":"77adff", "shock_pistol":"8eabff",
	"plasma_pistol":"65f4ff", "heavy_pistol":"ff9d37", "micro_uzi":"fed435"
}

static func build(item := "heavy_pistol") -> Node3D:
	if not LIGHTS.has(item):
		return null
	var mount := Node3D.new()
	mount.name = "ArrivalProp"
	mount.set_meta("item_id",item)
	if item == "plasma_carbine":
		mount.set_meta("emitter",Vector3(0,.065,.426))
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var accent := Color.from_string(LIGHTS[item],Color.WHITE)
	if item in ["katana","monoblade","mono_knife","stun_baton"]:
		edge_icon(tool,item,accent)
	else:
		compact_icon(tool,accent)
		if item not in ["shock_pistol","plasma_pistol","heavy_pistol"]:
			crest(tool,item,accent)
	tool.generate_normals()
	var shell := MeshInstance3D.new()
	shell.name = "ArcShell"
	shell.mesh = tool.commit()
	if item in ["katana","monoblade","mono_knife","stun_baton"]:
		shell.rotation.x = -.87
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/studio_arrival_prop.gdshader")
	mat.set_shader_parameter("accent",accent)
	mat.set_shader_parameter("finish_map",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
	shell.material_override = mat
	mount.add_child(shell)
	return mount

static func edge_icon(tool: SurfaceTool, item: String, accent: Color) -> void:
	var ink := Color("#212230")
	var gold := Color("#ae7543")
	var length: float = {"katana":710., "monoblade":510., "mono_knife":210., "stun_baton":340.}[item]
	var tip := 106. if item == "katana" else 38.
	var width := 18. if item == "katana" else 31.
	panel(tool,[Vector2(-168,-16),Vector2(105,-16),Vector2(105,16),Vector2(-168,16)],15,ink)
	for x in [-155,-128,-101,-74,64]:
		panel(tool,[Vector2(x,-16),Vector2(x+9,-16),Vector2(x+16,16),Vector2(x+7,16)],16,gold)
	panel(tool,[Vector2(79,-59),Vector2(97,-53),Vector2(97,53),Vector2(79,59)],39,gold)
	var prev := Vector2(94,0)
	for i in range(1,9):
		var t := i/8.
		var point := Vector2(94.+length*t,tip*t*t)
		var dy := Vector2(0,width)
		var end := dy*.06 if i == 8 and item != "stun_baton" else dy
		panel(tool,[prev-dy,point-end,point+end,prev+dy],8,Color("#a3bacc"))
		panel(tool,[prev-dy,point-end,point-end*.58,prev-dy*.58],9,accent)
		prev = point

static func crest(tool: SurfaceTool, item: String, accent: Color) -> void:
	var span: float = {"sniper_rifle":730., "gravity_lance":645., "pulse_rifle":475.,
		"plasma_carbine":408., "flamethrower":340., "combat_shotgun":370.,
		"arc_caster":302., "micro_uzi":235.}[item]
	var dark := Color("#263040")
	var steel := Color("#63728a")
	var tall := item in ["gravity_lance","combat_shotgun","flamethrower"]
	var h := 51. if tall else 29.
	panel(tool,[Vector2(126,63-h),Vector2(span-21,63-h),Vector2(span,64),Vector2(span-8,68+h),Vector2(126,68+h)],23,dark)
	var end := minf(span-24,356.)
	panel(tool,[Vector2(119,28),Vector2(end-20,28),Vector2(end,70),Vector2(end-30,111),Vector2(146,111)],36,steel)
	panel(tool,[Vector2(134,58),Vector2(end-22,58),Vector2(end-33,79),Vector2(147,79)],37,accent)
	for i in 3:
		var x := span-16.-16.*i
		panel(tool,[Vector2(x,61-h),Vector2(x+7,61-h),Vector2(x+7,71+h),Vector2(x,71+h)],25,accent if i==1 else steel)
	if item in ["sniper_rifle","pulse_rifle","combat_shotgun"]:
		panel(tool,[Vector2(-174,16),Vector2(-29,55),Vector2(-22,95),Vector2(-146,95),Vector2(-174,77)],22,dark)
		panel(tool,[Vector2(-151,51),Vector2(-73,72),Vector2(-59,88),Vector2(-144,88)],24,steel)
	if item == "sniper_rifle":
		panel(tool,[Vector2(-26,112),Vector2(152,101),Vector2(168,149),Vector2(-38,149)],22,dark)
		panel(tool,[Vector2(30,124),Vector2(140,124),Vector2(125,134),Vector2(30,134)],24,accent)
	if item == "plasma_carbine":
		plasma_housing(tool,accent)

static func plasma_housing(tool: SurfaceTool, glow: Color) -> void:
	var carbon := Color("#17202a")
	var casing := Color("#374757")
	var alloy := Color("#8295a1")
	# Raised cheek pad, stepped charge indicator and a recessed power cell.
	panel(tool,[Vector2(-136,16),Vector2(-29,55),Vector2(-22,95),Vector2(-116,95),Vector2(-136,77)],22,carbon)
	panel(tool,[Vector2(-124,51),Vector2(-73,72),Vector2(-59,88),Vector2(-119,88)],24,alloy)
	panel(tool,[Vector2(-141,16),Vector2(-126,22),Vector2(-126,94),Vector2(-141,87)],26,carbon)
	panel(tool,[Vector2(-122,96),Vector2(-105,107),Vector2(-59,107),Vector2(-47,94)],21,casing)
	panel(tool,[Vector2(-34,105),Vector2(84,105),Vector2(74,114),Vector2(-26,114)],14,carbon)
	for i in 5:
		var z := -22.+i*17.
		panel(tool,[Vector2(z,113),Vector2(z+10,113),Vector2(z+8,118),Vector2(z,118)],9,glow if i < 3 else casing)
	panel(tool,[Vector2(71,36),Vector2(130,36),Vector2(149,-55),Vector2(97,-64)],21,casing)
	panel(tool,[Vector2(91,-54),Vector2(148,-45),Vector2(151,-59),Vector2(95,-69)],23,carbon)
	# Wrap the ridges around the spine to read from the overhead camera.
	panel(tool,[Vector2(129,91),Vector2(313,90),Vector2(307,119),Vector2(155,119)],26,carbon)
	panel(tool,[Vector2(154,116),Vector2(298,116),Vector2(294,122),Vector2(160,122)],9,glow)
	for i in 6:
		var z := 146.+i*28.
		panel(tool,[Vector2(z,71),Vector2(z+13,71),Vector2(z+25,121),Vector2(z+11,127)],39,casing)
		panel(tool,[Vector2(z+11,124),Vector2(z+25,118),Vector2(z+25,124),Vector2(z+12,130)],31,alloy)
	panel(tool,[Vector2(202,33),Vector2(248,33),Vector2(239,-38),Vector2(205,-39)],18,carbon)
	# Annular emitter with a dark bore. Keep the visual in one draw surface.
	var rings := [Vector2(393,28),Vector2(402,38),Vector2(411,38),Vector2(415,34),
		Vector2(419,34),Vector2(426,31),Vector2(426,22),Vector2(423,18),Vector2(408,18)]
	var paints := [casing,carbon,alloy,glow,casing,alloy,glow,carbon]
	for i in rings.size()-1:
		tool.set_color(paints[i])
		for j in 20:
			for corner in [Vector2i(0,0),Vector2i(0,1),Vector2i(1,1),Vector2i(0,0),Vector2i(1,1),Vector2i(1,0)]:
				var ring: Vector2 = rings[i+corner.x]
				var angle: float = -TAU*(j+corner.y)/20.
				tool.add_vertex(Vector3(cos(angle)*ring.y,65.+sin(angle)*ring.y,ring.x)*.001)

static func compact_icon(tool: SurfaceTool, amber: Color) -> void:
	var graphite := Color("#343c48")
	var titanium := Color("#94a1ae")
	var slate := Color("#495566")
	panel(tool,[Vector2(-41,-73),Vector2(-3,-73),Vector2(42,65),Vector2(-14,65)],17,graphite)
	panel(tool,[Vector2(-46,48),Vector2(91,25),Vector2(154,39),Vector2(154,80),Vector2(-46,80)],22,graphite)
	panel(tool,[Vector2(-48,59),Vector2(169,59),Vector2(169,91),Vector2(152,102),Vector2(-35,102),Vector2(-48,90)],24,slate)
	panel(tool,[Vector2(-42,73),Vector2(44,73),Vector2(70,105),Vector2(-26,105),Vector2(-42,94)],27,titanium)
	panel(tool,[Vector2(63,68),Vector2(144,68),Vector2(156,91),Vector2(146,103),Vector2(88,103)],27,titanium)
	panel(tool,[Vector2(81,35),Vector2(139,35),Vector2(157,57),Vector2(62,57)],21,slate)
	panel(tool,[Vector2(159,52),Vector2(176,52),Vector2(182,59),Vector2(182,88),Vector2(163,97)],25,graphite)
	for z in [-22,-10,2]:
		panel(tool,[Vector2(z,79),Vector2(z+7,79),Vector2(z+15,97),Vector2(z+8,97)],28,graphite)
	panel(tool,[Vector2(89,76),Vector2(139,76),Vector2(142,84),Vector2(96,84)],28,amber)
	panel(tool,[Vector2(42,60),Vector2(51,60),Vector2(83,103),Vector2(75,103)],25,amber)
	panel(tool,[Vector2(-30,101),Vector2(26,101),Vector2(16,113),Vector2(-24,113)],13,graphite)
	panel(tool,[Vector2(81,99),Vector2(145,99),Vector2(137,108),Vector2(92,108)],11,slate)
