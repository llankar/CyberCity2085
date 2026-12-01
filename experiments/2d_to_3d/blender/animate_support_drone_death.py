"""Add firing and loss-of-lift clips to the articulated support drone."""

import argparse
from math import radians, tau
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
    muzzle = bpy.data.objects.new("WeaponMuzzle", None)
    scene.collection.objects.link(muzzle)
    muzzle.parent = pivot
    muzzle.location = (0, -0.44, 0)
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
    for frame, height, pitch in ((1, 0, 0), (6, 0.045, 9), (12, -0.02, -3), (20, 0, 0)):
        pivot.location.z = height
        pivot.rotation_euler = (radians(pitch), 0, 0)
        pivot.keyframe_insert("location", frame=frame)
        pivot.keyframe_insert("rotation_euler", frame=frame)
    add_track(pivot, "Shoot")
    for rotor in pivot.children:
        if not rotor.name.startswith("TaxiRotor_"):
            continue
        spin = rotor.animation_data.nla_tracks["Rotor_Spin"].strips[0].action
        sign = 1 if spin.fcurves.find("rotation_euler", index=2).keyframe_points[-1].co.y > 0 else -1
        for frame, angle in ((1, 0), (20, sign * tau)):
            rotor.rotation_euler.z = angle
            rotor.keyframe_insert("rotation_euler", frame=frame)
        action = add_track(rotor, "Shoot")
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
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
