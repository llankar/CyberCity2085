"""Fit animated track shoes to the existing painted Battle Tank wheels."""

import argparse
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy


def track_pose(distance, rear, front, height, radius):
    straight = front - rear
    half_turn = pi * radius
    distance %= 2 * (straight + half_turn)
    if distance < straight:
        return rear + distance, height + radius, 0.0
    distance -= straight
    if distance < half_turn:
        angle = distance / radius
        return front + radius * sin(angle), height + radius * cos(angle), angle
    distance -= half_turn
    if distance < straight:
        return front - distance, height - radius, pi
    angle = pi + (distance - straight) / radius
    return rear + radius * sin(angle), height + radius * cos(angle), angle


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    wheels = [obj for obj in bpy.context.scene.objects if obj.name.startswith("VehicleWheel_")]
    if len(wheels) != 12:
        raise ValueError("Expected the twelve authored Battle Tank wheels")

    rear, front = min(w.location.x for w in wheels), max(w.location.x for w in wheels)
    height = wheels[0].location.z
    radius = 0.057
    perimeter = 2 * (front - rear) + tau * radius
    count = 36
    pitch = perimeter / count
    travel = pitch * round(tau * (wheels[0].dimensions.z / 2) / pitch)

    bpy.ops.mesh.primitive_cube_add(size=1)
    template = bpy.context.object
    template.dimensions = (pitch * 0.84, 0.042, 0.009)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel = template.modifiers.new("Cast edges", "BEVEL")
    bevel.width = 0.002
    bevel.segments = 2
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    material = bpy.data.materials.new("Weathered track shoe steel")
    material.diffuse_color = (0.075, 0.067, 0.053, 1)
    material.metallic = 0.65
    material.roughness = 0.8
    mesh = template.data
    mesh.materials.append(material)
    for side in (-1, 1):
        for index in range(count):
            shoe = bpy.data.objects.new(f"TrackShoe_{side}_{index:02d}", mesh)
            bpy.context.collection.objects.link(shoe)
            for frame in range(1, 32):
                position = pitch * index + travel * (frame - 1) / 30
                x, z, angle = track_pose(position, rear, front, height, radius)
                shoe.location = (x, side * 0.191, z)
                shoe.rotation_euler.y = angle + tau * int(position / perimeter)
                shoe.keyframe_insert(data_path="location", frame=frame)
                shoe.keyframe_insert(data_path="rotation_euler", frame=frame)
            animation = shoe.animation_data
            track = animation.nla_tracks.new()
            track.name = "Wheel_Roll"
            track.strips.new(track.name, 1, animation.action)
            animation.action = None
    bpy.data.objects.remove(template, do_unlink=True)

    args.output.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.render.fps = 30
    bpy.context.scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "battle-tank-treads.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / "battle-tank-treads.glb"),
                              export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_force_sampling=True)


if __name__ == "__main__":
    main()
