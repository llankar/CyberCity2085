extends SkeletonModifier3D

var animation_player: AnimationPlayer
var hand: int
var saw: int
var hold_transform: Transform3D
var release_seconds := 0.55


func _process_modification() -> void:
	if animation_player.assigned_animation == &"Death" \
			and (not animation_player.is_playing() or animation_player.current_animation_position >= release_seconds):
		return
	var skeleton := get_skeleton()
	skeleton.set_bone_global_pose(saw, skeleton.get_bone_global_pose(hand) * hold_transform)
