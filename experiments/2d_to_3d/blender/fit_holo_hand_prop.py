"""Fit a separate fictional pistol prop to the Holo Hacker's right hand."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["HoloHackerRigTrial"]
    tracks = rig.animation_data.nla_tracks
    for track in tracks:
        track.mute = track.name != "Shoot"
    strip = tracks["Shoot"].strips[0]
    scene = bpy.context.scene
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
