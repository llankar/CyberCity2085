extends RefCounted
## A single rigid, purely decorative silhouette for the arrival camera.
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

static func build() -> Node3D:
	var mount := Node3D.new()
	mount.name = "ArrivalProp"
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	tool.set_smooth_group(-1)
	var graphite := Color("#343c48")
	var titanium := Color("#94a1ae")
	var slate := Color("#495566")
	var amber := Color("#ff9d37")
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
	tool.generate_normals()
	var shell := MeshInstance3D.new()
	shell.name = "ArcShell"
	shell.mesh = tool.commit()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shaders/studio_arrival_prop.gdshader")
	mat.set_shader_parameter("finish_map",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
	shell.material_override = mat
	mount.add_child(shell)
	return mount
