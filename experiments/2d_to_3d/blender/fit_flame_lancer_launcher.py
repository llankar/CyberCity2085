"""Fit the inventory-derived launcher to the existing Flame Lancer rig."""

import argparse
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Euler, Matrix, Quaternion, Vector


def raise_firing_grip(rig, track, scene, angle):
    """Lift the launcher forearm in Shoot while preserving the original recoil."""
    strip = track.strips[0]
    forearm = rig.pose.bones["lowerarm_l"]
    lift = Quaternion((1, 0, 0), radians(-angle))
    poses = {}
    for frame in range(round(strip.frame_start), round(strip.frame_end) + 1):
        scene.frame_set(frame)
        rotation = forearm.matrix.to_quaternion()
        poses[frame] = forearm.rotation_quaternion.copy() @ rotation.inverted() @ lift @ rotation

    animation = rig.animation_data
    track.mute = True
    animation.action = strip.action
    animation.action_slot = strip.action_slot
    action_offset = strip.action_frame_start - strip.frame_start
    for frame, rotation in poses.items():
        forearm.rotation_quaternion = rotation
        forearm.keyframe_insert("rotation_quaternion", frame=frame + action_offset)
    animation.action = None
    track.mute = False


def align_carry_grip(rig, scene, hand, firing_orientation):
    """Keep the tank under the barrel in the main walking pose."""
    tracks = rig.animation_data.nla_tracks
    track = tracks["Walk"]
    strip = track.strips[0]
    tracks["Shoot"].mute = True
    track.mute = False
    start, end = round(strip.frame_start), round(strip.frame_end)
    scene.frame_set((start + end) // 2)
    correction = hand.matrix.to_quaternion().inverted() @ firing_orientation
    poses = {}
    for frame in range(start, end + 1):
        scene.frame_set(frame)
        poses[frame] = hand.rotation_quaternion.copy() @ correction

    animation = rig.animation_data
    track.mute = True
    animation.action = strip.action
    animation.action_slot = strip.action_slot
    offset = strip.action_frame_start - strip.frame_start
    for frame, rotation in poses.items():
        hand.rotation_quaternion = rotation
        hand.keyframe_insert("rotation_quaternion", frame=frame + offset)
    animation.action = None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--launcher", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--rotation", type=float, nargs=3, required=True)
    parser.add_argument("--grip", type=float, nargs=3, required=True,
                        help="Grip coordinates within the rotated mesh bounds, from 0 to 1.")
    parser.add_argument("--length", type=float, default=0.78)
    parser.add_argument("--triangles", type=int, default=6000)
    parser.add_argument("--aim-lift", type=float, default=0.0, help="Firing forearm lift in degrees.")
    parser.add_argument("--align-carry", action="store_true")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    scene = bpy.context.scene
    rig = next(
        obj for obj in scene.objects
        if obj.type == "ARMATURE" and obj.animation_data
        and "Shoot" in obj.animation_data.nla_tracks
    )
    tracks = rig.animation_data.nla_tracks
    fragments = bpy.data.objects.get("RaiderFlameLancerProp")
    if fragments is None:
        raise ValueError("Expected the Flame Lancer refit with separated source fragments")
    bpy.data.objects.remove(fragments, do_unlink=True)

    before = set(scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(args.launcher))
    imported = set(scene.objects) - before
    meshes = [obj for obj in imported if obj.type == "MESH"]
    if not meshes or args.triangles < 4:
        raise ValueError("A launcher mesh and a positive triangle budget are required")
    rotation = Euler(tuple(map(radians, args.rotation))).to_matrix().to_4x4()
    coordinates = [
        rotation @ obj.matrix_world @ vertex.co
        for obj in meshes for vertex in obj.data.vertices
    ]
    lower = Vector(tuple(min(point[i] for point in coordinates) for i in range(3)))
    upper = Vector(tuple(max(point[i] for point in coordinates) for i in range(3)))
    dimensions = upper - lower
    if dimensions.y <= 0 or args.length <= 0:
        raise ValueError("Launcher must have a positive length along the rotated Y axis")
    grip = lower + Vector(tuple(fraction * extent for fraction, extent in zip(args.grip, dimensions)))
    scale = args.length / dimensions.y

    for track in tracks:
        track.mute = track.name != "Shoot"
    if args.aim_lift:
        raise_firing_grip(rig, tracks["Shoot"], scene, args.aim_lift)
    strip = tracks["Shoot"].strips[0]
    scene.frame_set(round((strip.frame_start + strip.frame_end) / 2))
    hand = rig.pose.bones["hand_l"]
    palm = hand.head.lerp(hand.tail, 0.6)
    placement = Matrix.Translation(palm - grip * scale) @ Matrix.Scale(scale, 4)
    bind = hand.bone.matrix_local @ hand.matrix.inverted() @ placement @ rotation
    if args.align_carry:
        align_carry_grip(rig, scene, hand, hand.matrix.to_quaternion())

    for obj in meshes:
        mesh_transform = bind @ obj.matrix_world
        obj.parent = rig
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = Matrix.Identity(4)
        obj.name = "FlameLancerLauncher"
        obj.data = obj.data.copy()
        obj.data.transform(mesh_transform)
        obj.data.calc_loop_triangles()
        triangle_count = len(obj.data.loop_triangles)
        if triangle_count > args.triangles:
            reduction = obj.modifiers.new(name="Tactical mesh reduction", type="DECIMATE")
            reduction.ratio = args.triangles / triangle_count
            with bpy.context.temp_override(object=obj):
                bpy.ops.object.modifier_apply(modifier=reduction.name)
        group = obj.vertex_groups.new(name=hand.name)
        group.add(list(range(len(obj.data.vertices))), 1.0, "REPLACE")
        modifier = obj.modifiers.new(name="Launcher grip", type="ARMATURE")
        modifier.object = rig
    for obj in imported.difference(meshes):
        bpy.data.objects.remove(obj, do_unlink=True)

    for track in tracks:
        track.mute = True
    scene.frame_set(0)
    children = set(rig.children_recursive)
    for obj in scene.objects:
        obj.select_set(obj == rig or obj in children)
    bpy.context.view_layer.objects.active = rig
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "human.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "human.glb"), export_format="GLB",
        use_selection=True, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_frame_range=False,
    )


if __name__ == "__main__":
    main()
