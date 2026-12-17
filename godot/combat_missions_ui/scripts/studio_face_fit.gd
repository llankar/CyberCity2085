extends RefCounted
## Fit the portrait in bind space, before speech, blinking and skinning.
const Landmarks = preload("res://scripts/studio_landmarks.gd")

static func fit(model: MeshInstance3D, skin: ShaderMaterial, identity: String) -> void:
	if not Landmarks.DATA.has(identity):
		return
	var marks: Array = Landmarks.DATA[identity]
	var eyes := Vector3(marks[0], marks[1], marks[2])
	var lips := Vector3(marks[3], marks[4], marks[5])
	var nose: float = marks[6]
	var temple: float = marks[7]
	var chin: float = marks[8]
	var original := model.mesh as ArrayMesh
	var arrays := original.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var female := identity.begins_with("female")
	for i in points.size():
		var p := points[i] * 10.
		# Undo the floor offset and neck drop of studio_human.py.
		var y := p.y - 7.8776
		if y < 5.96 or p.z < .46:
			continue
		var x := absf(p.x)
		# Fill the hollow under the cheek and soften the abrupt zygomatic
		# ridge. Keep lip contact, eye sockets, ears and throat stationary.
		var lateral := smoothstep(.22,.58,x)
		var front := smoothstep(.46,.93,p.z)
		var jaw := (y-6.49)/.32
		var cheek := (y-6.94)/.18
		var fill := (.064 if female else .009)*exp(-jaw*jaw)
		var trim := (.034 if female else .015)*exp(-cheek*cheek)
		var amount := signf(p.x)*lateral*front
		points[i].x += .1*amount*(fill-trim)
		var n := normals[i]
		n.y -= n.x*amount*(-2.*jaw*fill/.32+2.*cheek*trim/.18)
		normals[i] = n.normalized()
		# Fit eyes and lips independently. Continue above
		# the brows to the hairline at the portrait scale.
		var upper := smoothstep(6.64,7.23,y)
		var center := lerpf(lips.x,eyes.x,upper)
		var scale_x := lerpf(lips.z/.218,eyes.z/.31,upper)
		var v := remap(y,6.15,6.604,chin,lips.y)
		if y > 7.284:
			v = remap(y,7.284,8.26,eyes.y,eyes.y-2.75*eyes.z)
		elif y > 6.86:
			v = remap(y,6.86,7.284,nose,eyes.y)
		elif y > 6.604:
			v = remap(y,6.604,6.86,lips.y,nose)
		uv[i] = Vector2(center+p.x*scale_x,v)
	arrays[Mesh.ARRAY_VERTEX] = points
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uv
	# Godot imports absolute targets. Apply the same rest correction
	# to every expression so additive speech cannot invert it.
	var shapes := original.surface_get_blend_shape_arrays(0)
	if original.blend_shape_mode == Mesh.BLEND_SHAPE_MODE_NORMALIZED:
		var base := original.surface_get_arrays(0)
		var rest: PackedVector3Array = base[Mesh.ARRAY_VERTEX]
		var directions: PackedVector3Array = base[Mesh.ARRAY_NORMAL]
		for shape in shapes:
			var positions: PackedVector3Array = shape[Mesh.ARRAY_VERTEX]
			var slopes: PackedVector3Array = shape[Mesh.ARRAY_NORMAL]
			for i in points.size():
				if rest[i].y < 1.38:
					continue
				positions[i] += points[i]-rest[i]
				slopes[i] = (slopes[i]+normals[i]-directions[i]).normalized()
			shape[Mesh.ARRAY_VERTEX] = positions
			shape[Mesh.ARRAY_NORMAL] = slopes
	var fitted := ArrayMesh.new()
	fitted.blend_shape_mode = original.blend_shape_mode
	for index in original.get_blend_shape_count():
		fitted.add_blend_shape(original.get_blend_shape_name(index))
	fitted.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, shapes)
	fitted.surface_set_material(0, original.surface_get_material(0))
	model.mesh = fitted
	skin.set_shader_parameter("guard_jaw",female)
	skin.set_shader_parameter("lid_center",eyes)
	skin.set_shader_parameter("lip_center",Vector2(lips.x,lips.y))
	skin.set_shader_parameter("portrait_width",temple*.97)
	skin.set_shader_parameter("fit_bounds",Vector3(eyes.y-1.66*eyes.z,chin,temple))
