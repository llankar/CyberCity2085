extends RefCounted
## Folded metal strips follow the seven one-metre cells of the north bench.

static func build(seat: MeshInstance3D) -> MeshInstance3D:
	var top := -1
	for i in seat.mesh.get_surface_count():
		if seat.get_active_material(i).resource_name == "Original neon market wall top artwork":
			top = i
	if top < 0:
		return null
	var source := seat.get_active_material(top) as BaseMaterial3D
	if not source or not source.albedo_texture:
		return null
	var arrays := seat.mesh.surface_get_arrays(top)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var cells := {}
	for i in range(0,indices.size(),3):
		var centre := (points[indices[i]]+points[indices[i+1]]+points[indices[i+2]])/3.
		cells[Vector2(centre.x,centre.z).floor()] = centre.y
	var strips := SurfaceTool.new()
	strips.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Keep the shallow rolled edges from tilting the flat top normals.
	strips.set_smooth_group(-1)
	for cell: Vector2 in cells:
		for row in 4:
			var start := Vector3(cell.x+.125+.25*row,cells[cell]-.002,cell.y+.5)
			var lower := ring(start,.119,.492)
			var bevel := ring(start+Vector3.UP*.038,.119,.492)
			var upper := ring(start+Vector3.UP*.049,.108,.481)
			for j in 4:
				var k := (j+1)%4
				quad(strips,lower[j],lower[k],bevel[k],bevel[j])
				quad(strips,bevel[j],bevel[k],upper[k],upper[j])
			quad(strips,upper[0],upper[1],upper[2],upper[3])
	strips.generate_normals()
	var deck := MeshInstance3D.new()
	deck.mesh = strips.commit()
	var finish := ShaderMaterial.new()
	finish.shader = preload("res://shaders/studio_market_seat.gdshader")
	finish.set_shader_parameter("art",source.albedo_texture)
	finish.set_shader_parameter("wear",preload("res://scripts/studio_materials.gd").texture_for("alloy"))
	deck.material_override = finish
	seat.add_child(deck)
	return deck

static func ring(c: Vector3, x: float, z: float) -> PackedVector3Array:
	return PackedVector3Array([c+Vector3(-x,0,-z),c+Vector3(x,0,-z),
		c+Vector3(x,0,z),c+Vector3(-x,0,z)])

static func quad(tool: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	for p in [a,b,c,a,c,d]:
		tool.add_vertex(p)
