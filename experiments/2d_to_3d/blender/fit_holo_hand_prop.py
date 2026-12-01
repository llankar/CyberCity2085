"""Fit a separate fictional pistol prop to the Holo Hacker's right hand."""
import argparse
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector


def close_shooting_hand(rig, strip, scene):
    """Add finger flexion to the shot without editing the PSI or idle clips."""
    bones = rig.pose.bones
    samples = {}
    for frame in range(round(strip.frame_start), round(strip.frame_end) + 1):
        scene.frame_set(frame)
        hand = bones["hand_r"]
        across = (bones["index_01_r"].head - bones["pinky_01_r"].head).normalized()
        forward = (bones["middle_01_r"].head - hand.head).normalized()
        palm_normal = forward.cross(across).normalized()
        # The right thumb establishes the flexion side of the palm.
        if palm_normal.dot(bones["thumb_02_r"].head - hand.head) < 0:
            palm_normal.negate()
        axis = forward.cross(palm_normal).normalized()
        rotations = {}
        for finger in ("middle", "ring", "pinky"):
            for segment, angle in enumerate((25, 35, 22), start=1):
                bone = bones[f"{finger}_{segment:02d}_r"]
                local_axis = bone.matrix.to_quaternion().inverted() @ axis
                rotations[bone.name] = bone.rotation_quaternion @ Quaternion(local_axis, radians(angle))
        samples[frame] = rotations

    track = rig.animation_data.nla_tracks["Shoot"]
    track.mute = True
    rig.animation_data.action = strip.action
    rig.animation_data.action_slot = strip.action_slot
    for frame, rotations in samples.items():
        for name, rotation in rotations.items():
            bone = bones[name]
            bone.rotation_quaternion = rotation
            bone.keyframe_insert("rotation_quaternion", frame=frame)
    rig.animation_data.action = None
    track.mute = False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rig", default="HoloHackerRigTrial")
    parser.add_argument("--prop-library", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects[args.rig]
    if args.prop_library:
        with bpy.data.libraries.load(str(args.prop_library)) as (available, loaded):
            loaded.objects = [name for name in available.objects if name.startswith("EquipmentHolstered_")]
        for prop in loaded.objects:
            prop.name = prop.name.replace("EquipmentHolstered_", "HoloPistol_", 1)
            bpy.context.scene.collection.objects.link(prop)
            prop.parent = rig
            for modifier in prop.modifiers:
                if modifier.type == "ARMATURE":
                    modifier.object = rig
    if not any(obj.name.startswith("HoloPistol_") for obj in rig.children):
        raise ValueError("No HoloPistol prop meshes available for binding")
    tracks = rig.animation_data.nla_tracks
    for track in tracks:
        track.mute = track.name != "Shoot"
    strip = tracks["Shoot"].strips[0]
    scene = bpy.context.scene
    close_shooting_hand(rig, strip, scene)
    scene.frame_set(round((strip.frame_start + strip.frame_end) / 2))

    hand_bone = rig.pose.bones["hand_r"]
    wrist = hand_bone.head
    knuckle = rig.pose.bones["middle_01_r"].head
    palm = wrist.lerp(knuckle, 0.68)
    forward = wrist - rig.pose.bones["lowerarm_r"].head
    forward.z = 0
    forward.normalize()
    up = Vector((0, 0, 1))
    placement = Matrix(((-forward).cross(up), -forward, up)).transposed().to_4x4()
    grip = Vector((0, -0.012, 0.052))
    placement.translation = palm - placement.to_3x3() @ grip
    bind = hand_bone.bone.matrix_local @ hand_bone.matrix.inverted() @ placement

    # Undo the previous hip placement before binding the geometry to the hand.
    holster = Matrix.Translation(Vector((-0.23, 0.055, 0.93))) @ Matrix.Rotation(1.57, 4, "X")
    hand_binding = bind @ holster.inverted()
    for obj in list(rig.children):
        if not obj.name.startswith("HoloPistol_"):
            continue
        holstered = obj.copy()
        holstered.name = obj.name.replace("HoloPistol_", "EquipmentHolstered_", 1)
        scene.collection.objects.link(holstered)
        obj.name = obj.name.replace("HoloPistol_", "EquipmentDrawn_", 1)
        obj.data = obj.data.copy()
        obj.data.transform(hand_binding)
        obj.vertex_groups.clear()
        group = obj.vertex_groups.new(name="hand_r")
        group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")

    for track in tracks:
        track.mute = True
    scene.frame_set(0)
    for obj in scene.objects:
        obj.select_set(obj == rig or obj in rig.children_recursive)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "human.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "human.glb"), export_format="GLB",
        use_selection=True, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_frame_range=False,
    )


if __name__ == "__main__":
    main()
