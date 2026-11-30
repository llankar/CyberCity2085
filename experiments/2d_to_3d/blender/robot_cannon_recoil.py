"""Add the Combat Robot's mounted-cannon recoil to its existing mechanical rig."""

from math import radians

import bpy
from mathutils import Vector


def add_cannon_recoil(rig):
    animation = rig.animation_data
    if "Shoot" in animation.nla_tracks:
        raise ValueError("Combat Robot already has a Shoot track")
    action = bpy.data.actions.new("Shoot")
    animation.action = action
    shoulder = rig.pose.bones["upper_arm.R"]
    chest = rig.pose.bones["chest"]
    head = rig.pose.bones["head"]
    # The cannon is already rigidly assigned to the right shoulder. Its
    # rest-space motion is along the chassis, so convert it to bone axes.
    rearward = shoulder.bone.matrix_local.to_3x3().inverted() @ Vector((0, 1, 0))
    for frame, slide, chest_pitch, visor_pitch in (
        (1, 0.0, 0, 0),
        (5, 0.0, -2, 1),
        (7, 0.105, 5, -2),
        (11, 0.045, 2, -1),
        (17, 0.0, 0, 0),
    ):
        shoulder.location = rearward * slide
        shoulder.keyframe_insert("location", frame=frame)
        for bone, pitch in ((chest, chest_pitch), (head, visor_pitch)):
            bone.rotation_mode = "XYZ"
            bone.rotation_euler = (radians(pitch), 0, 0)
            bone.keyframe_insert("rotation_euler", frame=frame)
    animation.action = None
    track = animation.nla_tracks.new()
    track.name = action.name
    track.strips.new(action.name, 1, action)
    track.mute = True
    shoulder.location = (0, 0, 0)
    chest.rotation_euler = head.rotation_euler = (0, 0, 0)
