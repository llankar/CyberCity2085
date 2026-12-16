extends SceneTree
## Measure the line between the actual arm sockets through the dialogue.

func _initialize() -> void:
	review.call_deferred()

func review() -> void:
	for actor in ["longshot","oracle"]:
		var shot = load("res://scenes/"+actor+"_studio.tscn").instantiate()
		root.add_child(shot)
		shot.set_process(false)
		var rig: Skeleton3D = shot.skeleton
		var left := rig.find_bone("ArmL")
		var right := rig.find_bone("ArmR")
		var neck := rig.find_bone("Neck")
		var head := rig.find_bone("Head")
		var width := rig.get_bone_global_rest(left).origin.distance_to(rig.get_bone_global_rest(right).origin)
		var axes := PackedVector3Array()
		var previous := Vector3.ZERO
		for i in 168:
			shot.pose((i+1)/24.)
			var axis := rig.get_bone_global_pose(left).origin - rig.get_bone_global_pose(right).origin
			var up := rig.get_bone_global_pose(head).origin - rig.get_bone_global_pose(neck).origin
			if absf(axis.length()-width) > .0001 or (i > 0 and
					(axis.angle_to(axes[-1]) > .016 or up.angle_to(previous) > .035)):
				push_error("Discontinuous shoulder or neck pose %s at %d" % [actor,i])
				quit(1)
				return
			axes.append(axis.normalized())
			previous = up
		# Opposite three-quarter entries, settling towards the last reaction.
		var depth := axes[7].z-axes[145 if actor=="longshot" else 70].z
		var slope := axes[7 if actor=="longshot" else 70].y-axes[145].y
		print("SHOULDER_LINE ",actor," ",depth," ",slope)
		if slope > -.035 or (depth > -.21 if actor=="longshot" else depth < .16):
			quit(1)
			return
		shot.free()
	print("SHOULDERS_OK 168 x 2")
	quit()
