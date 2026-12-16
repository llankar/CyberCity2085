extends RefCounted
## Low perennial planting for the district arrival shots. Keep each root
## on a real top triangle rather than filling the rectangular mesh bounds.
var beds: Array[MultiMeshInstance3D] = []
var cards: Array[MeshInstance3D] = []
var tuft: ArrayMesh
var earth: ShaderMaterial
var stone: ShaderMaterial

func plant(part: MeshInstance3D, origin: Vector3) -> void:
	var pot := str(part.name).ends_with("_small_tree pot")
	if not pot and ("planter" not in str(part.name) or part.name.ends_with(" rim")):
		return
	var box := part.get_aabb()
	if part.to_global(box.get_center()).distance_to(origin) > 8. or box.size.y > .35:
		return
	var top := -1
	for i in part.mesh.get_surface_count():
		var mat := part.get_active_material(i)
		if (mat and not part.get_surface_override_material(i)
				and mat.resource_name == ("Anodized frames" if pot else "Original rooftop artwork")):
			top = i
	if top < 0:
		return
	var arrays := part.mesh.surface_get_arrays(top)
	var verts: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var rng := RandomNumberGenerator.new()
	rng.seed = str(part.name).hash()
	var roots: Array[Transform3D] = []
	for row in ceili(box.size.z/.22):
		for col in ceili(box.size.x/.22):
			var x := box.position.x + (col+rng.randf_range(.18,.82))*.22
			var z := box.position.z + (row+rng.randf_range(.18,.82))*.22
			var point := Vector2(x,z)
			for i in range(0,indices.size(),3):
				var a := verts[indices[i]]
				var b := verts[indices[i+1]]
				var c := verts[indices[i+2]]
				if minf(a.y,minf(b.y,c.y)) < box.end.y-.001:
					continue
				if not Geometry2D.point_is_inside_triangle(point,Vector2(a.x,a.z),Vector2(b.x,b.z),Vector2(c.x,c.z)):
					continue
				var scale := rng.randf_range(.65,1.17)
				var height := scale*rng.randf_range(.55,1.42)
				var axes := Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(scale,height,scale))
				roots.append(Transform3D(axes,Vector3(x,box.end.y-.007,z)))
				break
	if roots.is_empty():
		return
	if not tuft:
		tuft = make_tuft()
		earth = ShaderMaterial.new()
		earth.shader = preload("res://shaders/studio_soil.gdshader")
		var grain := preload("res://scripts/studio_materials.gd").texture_for("hide")
		earth.set_shader_parameter("grain_map",grain)
		stone = ShaderMaterial.new()
		stone.shader = preload("res://shaders/studio_planter.gdshader")
		stone.set_shader_parameter("grain_map",grain)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	batch.mesh = tuft
	batch.instance_count = roots.size()
	for i in roots.size():
		batch.set_instance_transform(i,roots[i])
		var tint := Color(.57,.82,.96).lerp(Color(1.,.94,.57),rng.randf())
		if rng.randf() < .12:
			tint = Color(1.,.61,.71)
		batch.set_instance_color(i,tint)
	var bed := MultiMeshInstance3D.new()
	bed.multimesh = batch
	bed.layers = part.layers
	if not pot:
		bed.set_meta("surface",top)
		part.set_surface_override_material(top,earth)
	for i in part.mesh.get_surface_count():
		var side := part.get_active_material(i)
		if side and not part.get_surface_override_material(i) and side.resource_name in ["Dark ceramic cladding","Anodized frames"]:
			bed.set_meta("wall",i)
			part.set_surface_override_material(i,stone)
			break
	# Suppress only the original floating leaf cards of the filled bed.
	for sibling in part.get_parent().get_children():
		if sibling is MeshInstance3D and sibling.visible and " foliage" in str(sibling.name):
			cards.append(sibling)
			sibling.hide()
	part.add_child(bed)
	beds.append(bed)

func restore() -> void:
	for bed in beds:
		if bed.has_meta("surface"):
			bed.get_parent().set_surface_override_material(bed.get_meta("surface"),null)
		if bed.has_meta("wall"):
			bed.get_parent().set_surface_override_material(bed.get_meta("wall"),null)
		bed.free()
	beds.clear()
	for card in cards:
		card.show()
	cards.clear()

static func make_tuft() -> ArrayMesh:
	# Spiral phyllotaxis. Older outer leaves arch over the younger blades.
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var material := StandardMaterial3D.new()
	material.cull_mode = BaseMaterial3D.CULL_DISABLED
	material.vertex_color_use_as_albedo = true
	material.vertex_color_is_srgb = true
	material.roughness = .57
	surface.set_material(material)
	for i in 17:
		var age := float(i)/16.
		var radial := Vector3.RIGHT.rotated(Vector3.UP,2.4*i)
		var across := Vector3.UP.cross(radial)
		var tip := Color("#a7bc53").lerp(Color("#21504a"),age)
		for j in 6:
			var t := float(j)/5.
			var blade := radial*(.05+.154*age)*pow(t,1.36)
			blade.y = (.29-.16*age)*t+.082*age*sin(t*PI)
			var width := .002+.032*pow(maxf(0.,sin(PI*t)),.78)
			for k in 3:
				var ridge := .009*sin(PI*t) if k == 1 else 0.
				surface.set_color(Color("#283729").lerp(tip,t)*(.88 if k != 1 else 1.16))
				surface.add_vertex(blade+across*(k-1)*width+Vector3.UP*ridge)
				if j > 0 and k > 0:
					var v := i*18+j*3+k
					for idx in [v-4,v-3,v,v-4,v,v-1]:
						surface.add_index(idx)
	surface.generate_normals()
	return surface.commit()
