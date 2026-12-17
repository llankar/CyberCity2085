extends SceneTree

func _initialize() -> void:
	var cast := preload("res://scripts/studio_battle_cast.gd")
	var props := preload("res://scripts/studio_arrival_prop.gd")
	var unit := {"primary_visual":"katana","sidearm_visual":"shock_pistol"}
	assert(cast.displayed_item(unit) == "katana")
	unit.primary_visual = "plasma_carbine"
	assert(cast.displayed_item(unit) == "plasma_carbine")
	unit.primary_visual = ""
	assert(cast.displayed_item(unit) == "shock_pistol")
	assert(props.build(cast.displayed_item({})) == null)
	assert(props.build("unknown") == null)
	for item in OS.get_cmdline_user_args():
		var prop := props.build(item)
		if not prop or prop.get_meta("item_id") != item:
			push_error("Missing visual for "+item)
			quit(1)
			return
		var shell := prop.get_node("ArcShell") as MeshInstance3D
		assert(shell.get_aabb().has_volume() and shell.get_aabb().is_finite())
		assert(shell.mesh.get_surface_count() == 1)
		if item == "plasma_carbine":
			var ring := {}
			for point: Vector3 in shell.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
				if is_equal_approx(point.z,.426):
					ring[Vector2(point.x,point.y-.065).snapped(Vector2.ONE*.0001)] = true
			if ring.size() != 40 or shell.get_aabb().end.y < .129:
				push_error("Missing carbine emitter or top ribs")
				quit(1)
				return
		prop.free()
		print("ITEM_VISUAL ",item)
	quit()
