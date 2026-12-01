"""Animate an intact thruster-powered airframe without cutting its hull."""

import argparse
from math import radians, sin, tau
from pathlib import Path
import sys

import bpy


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lift", type=float, required=True)
    parser.add_argument("--bank", type=float, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(hull.matrix_world)
    hull.parent = None
    hull.matrix_world.identity()
    hull.name = "HoverAirframe"
    hull.rotation_mode = "XYZ"
    animation = hull.animation_data_create()
    for name, duration, lift, bank in (
        ("Idle", 90, args.lift, args.bank),
        ("Walk", 60, args.lift * 0.6, args.bank * 1.4),
    ):
        action = bpy.data.actions.new(name)
        animation.action = action
        for frame in range(1, duration + 2, 3):
            phase = tau * (frame - 1) / duration
            hull.location.z = lift * sin(phase)
            hull.rotation_euler.x = radians(bank) * sin(phase + tau / 8)
            hull.keyframe_insert("location", index=2, frame=frame)
            hull.keyframe_insert("rotation_euler", index=0, frame=frame)
        animation.action = None
        track = animation.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj == hull)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "hover-airframe.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "hover-airframe.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
