"""Add a loss-of-lift clip to the painted, articulated support drone."""

import argparse
from math import radians
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).parent))
from animate_support_drone_aid import add_track


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    pivot = scene.objects["TreatmentFlight"]
    poses = (
        (1, 0.0, 0, 0),
        (6, -0.02, 6, -11),
        (17, -0.23, -13, -31),
        (21, -0.19, -10, -26),
        (28, -0.23, -13, -31),
    )
    for frame, height, pitch, roll in poses:
        pivot.location.z = height
        pivot.rotation_euler = (radians(pitch), radians(roll), 0)
        pivot.keyframe_insert("location", frame=frame)
        pivot.keyframe_insert("rotation_euler", frame=frame)
    add_track(pivot, "Death")
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj == pivot or obj.parent == pivot)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "robot_support.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "robot_support.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
