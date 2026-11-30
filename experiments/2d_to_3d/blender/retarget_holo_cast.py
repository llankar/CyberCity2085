"""Retarget one authored spell clip to the fitted Holo Hacker rig."""
import argparse
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def add_pistol_muzzle(rig):
    """Bind the forward end of the drawn barrel to the same hand as the pistol."""
    scene = bpy.context.scene
    track = rig.animation_data.nla_tracks["Shoot"]
    track.mute = False
    scene.frame_set(round(sum(track.strips[0].action.frame_range) / 2))
    hand = rig.pose.bones["hand_r"]
    forearm = rig.pose.bones["lowerarm_r"]
    forward = (hand.head - forearm.head).normalized()
    barrel = next(obj for obj in rig.children if obj.name == "EquipmentDrawn_barrel")
    evaluated = barrel.evaluated_get(bpy.context.evaluated_depsgraph_get())
    points = sorted((vertex.co.copy() for vertex in evaluated.data.vertices),
                    key=forward.dot, reverse=True)
    tip = sum(points[:8], Vector()) / 8
    rest_tip = hand.bone.matrix_local @ hand.matrix.inverted() @ tip
    track.mute = True
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    marker = rig.data.edit_bones.new("WeaponMuzzle")
    marker.head = rest_tip
    marker.tail = rest_tip + Vector((0, 0, 0.02))
    marker.parent = rig.data.edit_bones["hand_r"]
    bpy.ops.object.mode_set(mode="OBJECT")


def retarget_clip(source, target, source_name, target_name):
    source_action = bpy.data.actions[source_name]
    source.animation_data.action = source_action
    if source_action.slots:
        source.animation_data.action_slot = source_action.slots[0]

    animation = target.animation_data
    for track in animation.nla_tracks:
        track.mute = True
    cast = bpy.data.actions.new(target_name)
    animation.action = cast
    ordered_bones = sorted(target.pose.bones, key=lambda bone: len(bone.parent_recursive))
    first, last = source_action.frame_range
    steps = max(1, round(last - first))
    previous = {}
    for frame in range(steps + 1):
        sample = first + (last - first) * frame / steps
        bpy.context.scene.frame_set(math.floor(sample), subframe=sample % 1)
        poses = {}
        for bone in ordered_bones:
            rest = bone.bone.matrix_local
            authored = source.pose.bones[bone.name]
            desired = authored.matrix.to_quaternion().to_matrix().to_4x4()
            parent_args = {}
            head_transform = rest
            if bone.parent:
                parent_rest = bone.parent.bone.matrix_local
                parent_pose = poses[bone.parent.name]
                head_transform = parent_pose @ parent_rest.inverted() @ rest
                parent_args = {"parent_matrix": parent_pose, "parent_matrix_local": parent_rest}
            desired.translation = head_transform @ authored.location
            poses[bone.name] = desired
            bone.rotation_mode = "QUATERNION"
            bone.matrix_basis = bone.bone.convert_local_to_pose(desired, rest, invert=True, **parent_args)
            if bone.name in previous:
                bone.rotation_quaternion.make_compatible(previous[bone.name])
            previous[bone.name] = bone.rotation_quaternion.copy()
            bone.keyframe_insert("location", frame=frame)
            bone.keyframe_insert("rotation_quaternion", frame=frame)

    cast.use_fake_user = True
    animation.action = None
    track = animation.nla_tracks.new()
    track.name = cast.name
    track.strips.new(cast.name, 0, cast)
    track.mute = True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--combat-reactions", action="store_true", help="Add hit and cover to an already equipped rig")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    target = bpy.data.objects["HoloHackerRigTrial"]
    source = bpy.data.objects["Armature"]
    clips = (("Hit_Chest", "Hit"), ("Crouch_Idle_Loop", "CoverStudy")) if args.combat_reactions else (
        ("Spell_Simple_Shoot", "PsiCast"),
    )
    for source_name, target_name in clips:
        retarget_clip(source, target, source_name, target_name)
    if args.combat_reactions:
        add_pistol_muzzle(target)
    for bone in target.pose.bones:
        bone.matrix_basis.identity()
    bpy.context.scene.frame_set(0)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == target or obj in target.children_recursive)
    bpy.context.view_layer.objects.active = target
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "human.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "human.glb"), export_format="GLB",
        use_selection=True, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_frame_range=False,
    )


if __name__ == "__main__":
    main()
