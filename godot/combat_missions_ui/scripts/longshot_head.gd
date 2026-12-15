extends MeshInstance3D
## Portrait coordinates use a 500-unit square. Each ring defines height,
## half-width, forward depth and rear depth in the head's local frame.
const SCALE := 0.00057
const REST_ORIGIN := Vector3(0.052, 1.596, 0.006)
const RINGS := [
	Vector4(-48, 1, 0, -5),
	Vector4(-28, 119, 122, -120),
	Vector4(12, 161, 175, -165),
	Vector4(60, 173, 192, -198),
	Vector4(104, 161, 172, -202),
	Vector4(150, 155, 164, -197),
	Vector4(194, 149, 167, -181),
	Vector4(220, 145, 159, -169),
	Vector4(255, 142, 164, -149),
	Vector4(296, 130, 157, -125),
	Vector4(325, 126, 158, -99),
	Vector4(354, 122, 161, -97),
	Vector4(375, 115, 157, -96),
	Vector4(404, 105, 159, -98),
	Vector4(434, 98, 154, -100),
	Vector4(450, 96, 142, -102),
	Vector4(464, 90, 103, -106),
	Vector4(485, 106, 92, -118),
	Vector4(520, 122, 107, -143),
	Vector4(555, 177, 130, -178),
	Vector4(585, 248, 145, -208),
	Vector4(610, 270, 120, -230),
	Vector4(675, 270, 47, -240),
	Vector4(720, 245, 36, -223),
]
const SEGMENTS := 160

func _bump(x: float, y: float, width: float, height: float) -> float:
	return exp(-pow(x / width, 2) - pow(y / height, 2))

func _relief(x: float, y: float) -> float:
	var side := absf(x)
	var depth := 30.0 * _bump(x, y - 255, 20, 58)
	depth += 41.0 * _bump(x, y - 294, 24, 21)
	depth += 17.0 * _bump(side - 25, y - 301, 13, 12)
	depth -= 10.0 * _bump(side - 63, y - 216, 39, 19)
	depth += 9.0 * _bump(side - 63, y - 191, 48, 14)
	depth += 11.0 * _bump(side - 85, y - 264, 44, 36)
	depth += 8.0 * _bump(x, y - 348, 44, 8)
	depth += 9.0 * _bump(x, y - 363, 40, 9)
	return depth

func build(texture: Texture2D) -> void:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var row := 0
	for section in range(RINGS.size() - 1):
		var start: Vector4 = RINGS[section]
		var end: Vector4 = RINGS[section + 1]
		var previous: Vector4 = RINGS[maxi(0, section - 1)]
		var following: Vector4 = RINGS[mini(RINGS.size() - 1, section + 2)]
		var steps := ceili((end.x - start.x) / 3.0)
		for step in steps:
			var ring := start.cubic_interpolate(end, previous, following, float(step) / steps)
			for column in SEGMENTS:
				var angle := TAU * column / SEGMENTS
				var front := cos(angle)
				var x := ring.y * sin(angle)
				var depth := lerpf(ring.w, ring.z, (front + 1.0) / 2.0)
				depth += _relief(x, ring.x) * smoothstep(0.0, 0.6, front)
				# Sweep the underside of the jaw up to the ears before widening into the neck.
				var jaw := smoothstep(275.0, 465.0, ring.x) * (1.0 - smoothstep(450.0, 585.0, ring.x))
				var y := ring.x - jaw * 63.0 * (1.0 - smoothstep(0.0, 1.0, front))
				var sample_y := maxf(1.0, y * 0.86 + 16.0) if y < 114.0 else y
				var neck := smoothstep(436.0, 475.0, ring.x)
				var uv := Vector2(250.0 + x, minf(sample_y, 454.0)) / 500.0
				var anchor := smoothstep(445.0, 586.0, ring.x)
				surface.set_uv(uv)
				surface.set_uv2(Vector2(x, ring.x))
				surface.set_color(Color(smoothstep(-0.15, 0.32, front), neck, anchor))
				surface.add_vertex(Vector3(depth, 214.0 - y, -x) * SCALE)
				if row > 0:
					var a := (row - 1) * SEGMENTS + column
					var b := (row - 1) * SEGMENTS + (column + 1) % SEGMENTS
					for index in [a, b, a + SEGMENTS, b, b + SEGMENTS, a + SEGMENTS]:
						surface.add_index(index)
			row += 1
	surface.generate_normals()
	mesh = surface.commit()
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/longshot_face.gdshader")
	material.set_shader_parameter("face_albedo", texture)
	material_override = material

	for side in [-1, 1]:
		_add_ear(side, material)

func _add_ear(side: int, material: ShaderMaterial) -> void:
	var ear := SurfaceTool.new()
	ear.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row in 33:
		var latitude := PI * (row / 32.0 - 0.5)
		var y := 250.0 + 54.0 * sin(latitude)
		for column in 48:
			var angle := TAU * column / 48.0
			var x := 143.0 + 23.0 * cos(latitude) * sin(angle)
			var depth := 20.0 + 18.0 * cos(latitude) * cos(angle)
			ear.set_uv(Vector2(250.0 + side * x, y) / 500.0)
			ear.set_color(Color(1, 0, 0))
			ear.add_vertex(Vector3(depth, 214.0 - y, -side * x) * SCALE)
			if row > 0:
				var a := (row - 1) * 48 + column
				var b := (row - 1) * 48 + (column + 1) % 48
				if side < 0:
					var swap := a
					a = b
					b = swap
				for index in [a, b, a + 48, b, b + 48, a + 48]:
					ear.add_index(index)
	ear.generate_normals()
	var instance := MeshInstance3D.new()
	instance.mesh = ear.commit()
	instance.material_override = material
	add_child(instance)

func anchor_neck(target: Vector3, torso_basis := Basis.IDENTITY) -> void:
	var local_base := Vector3(0, (214.0 - 610.0) * SCALE, 0)
	var shoulder_frame := global_basis.inverse() * torso_basis
	material_override.set_shader_parameter("shoulder_frame", shoulder_frame)
	material_override.set_shader_parameter("neck_offset", to_local(target) - shoulder_frame * local_base)
