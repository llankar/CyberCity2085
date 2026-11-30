"""Animate treatment on the painted support drone with propulsion running."""

import argparse
from math import radians, tau
from pathlib import Path
import sys

import bpy


def add_track(obj, name):
    animation = obj.animation_data
    action = animation.action
    action.name = f"{obj.name}_{name}"
    track = animation.nla_tracks.new()
    track.name = name
    track.strips.new(name, 1, action)
    animation.action = None
    return action


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    hull = scene.objects["TaxiHull"]
    rotors = [obj for obj in scene.objects if obj.name.startswith("TaxiRotor_")]
    if len(rotors) != 4:
        raise ValueError("Expected four articulated support drone rotors")
    pivot = bpy.data.objects.new("TreatmentFlight", None)
    scene.collection.objects.link(pivot)
    for obj in (hull, *rotors):
        obj.parent = pivot

    for frame, height, tilt in ((1, 0, 0), (8, -0.035, -9), (20, -0.035, -9), (31, 0, 0)):
        pivot.location.z = height
        pivot.rotation_euler.x = radians(tilt)
        pivot.keyframe_insert("location", frame=frame)
        pivot.keyframe_insert("rotation_euler", frame=frame)
    add_track(pivot, "MedicalAid")
    for rotor in rotors:
        spin = rotor.animation_data.nla_tracks["Rotor_Spin"].strips[0].action
        sign = 1 if spin.fcurves.find("rotation_euler", index=2).keyframe_points[-1].co.y > 0 else -1
        for frame, angle in ((1, 0), (31, sign * 2 * tau)):
            rotor.rotation_euler.z = angle
            rotor.keyframe_insert("rotation_euler", frame=frame)
        action = add_track(rotor, "MedicalAid")
        for curve in action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"

    scene.frame_end = 31
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj in (pivot, hull, *rotors))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "robot_support.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "robot_support.glb"), export_format="GLB", use_selection=True,
        export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
