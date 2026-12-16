extends SceneTree
## Signed angular distance from the lens in the camera's horizontal plane.
## Average the two visual axes to cancel convergence. The helmet is rigid.

func _initialize() -> void:
	review.call_deferred()

func direction(shot, mechanical: bool) -> float:
	var origin := Vector3.ZERO
	var axis := Vector3.ZERO
	if mechanical:
		origin = shot.helmet.global_position
		axis = shot.helmet.global_basis.z
	else:
		var rig: Skeleton3D = shot.skeleton
		for eye in ["EyeL","EyeR"]:
			var idx := rig.find_bone(eye)
			var pose := rig.get_bone_global_pose(idx)
			origin += rig.to_global(pose.origin)*.5
			axis += (rig.global_basis*pose.basis*rig.get_bone_global_rest(idx).basis.inverse()).z*.5
	var ray := origin.direction_to(shot.camera.global_position)
	var right := Vector3.UP.cross(ray).normalized()
	return rad_to_deg(asin(axis.normalized().dot(right)))

func review() -> void:
	for take in OS.get_cmdline_user_args():
		var fields := take.split(":")
		var actor := fields[0]
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		for frame in range(int(fields[1]), int(fields[2])):
			# studio_takes.gd samples frame zero at the end of the first tick.
			shot.pose((frame+1)/24.)
			print("EYELINE ",actor," ",frame," ",direction(shot,actor=="wraith"))
		shot.free()
	quit()
