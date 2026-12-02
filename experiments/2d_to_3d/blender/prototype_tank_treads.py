"""Fit animated track shoes to the existing painted tank wheels."""

import argparse
from math import cos, pi, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Quaternion


# Wheel count, track radius, outboard offset and shoe width in source units.
PROFILES = {
    "battle-tank": (12, 0.057, 0.028, 0.042),
    "railgun-destroyer": (10, 0.071, 0.028, 0.052),
}
# Hull node, rear/front centers, height, radius, lateral centers and shoe width.
SCANNER_PROFILES = {
    "command-halftrack": ("CommandHalftrackHull", -0.39, 0.23, -0.17, 0.052, (-0.13, 0.13), 0.045),
    "mine-clearer": ("MineClearerHull", -0.31, 0.32, -0.238, 0.078, (-0.018, 0.29), 0.092),
}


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
    parser.add_argument("--profile", choices=(*PROFILES, *SCANNER_PROFILES), default="battle-tank")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.context.scene.render.fps = 30
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    if args.profile in SCANNER_PROFILES:
        hull, rear, front, height, radius, lateral_centers, width = SCANNER_PROFILES[args.profile]
        if bpy.data.objects.get(hull) is None:
            raise ValueError(f"Expected the painted {hull} hull")
        nominal_travel = 0.30
    else:
        wheels = [obj for obj in bpy.context.scene.objects if obj.name.startswith("VehicleWheel_")]
        wheel_count, radius, outboard_offset, width = PROFILES[args.profile]
        if len(wheels) != wheel_count:
            raise ValueError(f"{args.profile} requires {wheel_count} authored wheels")
        rear, front = min(w.location.x for w in wheels), max(w.location.x for w in wheels)
        height = wheels[0].location.z
        half_track = max(abs(w.location.y) for w in wheels) + outboard_offset
        lateral_centers = (-half_track, half_track)
        nominal_travel = pi * wheels[0].dimensions.z
    perimeter = 2 * (front - rear) + tau * radius
    count = 36
    pitch = perimeter / count
    travel = pitch * round(nominal_travel / pitch)

    bpy.ops.mesh.primitive_cube_add(size=1)
    template = bpy.context.object
    template.dimensions = (pitch * 0.84, width, 0.009)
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
    vertices = [tuple(vertex.co) for vertex in mesh.vertices]
    faces = [tuple(face.vertices) for face in mesh.polygons]
    bpy.data.objects.remove(template, do_unlink=True)

    armature = bpy.data.armatures.new("Tank track rig")
    rig = bpy.data.objects.new("Tank track rig", armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    shoes = {}
    for side, center in enumerate(lateral_centers):
        for index in range(count):
            name = f"TrackShoe_{side}_{index:02d}"
            bone = armature.edit_bones.new(name)
            x, z, _ = track_pose(pitch * index, rear, front, height, radius)
            rest = (x, center, z)
            bone.head = rest
            bone.tail = (x, rest[1] + 0.03, z)
            shoes[name] = (index, rest)
    bpy.ops.object.mode_set(mode="OBJECT")

    combined = bpy.data.meshes.new("Track shoe mesh")
    combined.from_pydata([
        (x + rest[0], y + rest[1], z + rest[2])
        for _, rest in shoes.values() for x, y, z in vertices
    ], [], [
        tuple(index * len(vertices) + vertex for vertex in face)
        for index in range(len(shoes)) for face in faces
    ])
    combined.materials.append(material)
    tread = bpy.data.objects.new("TankTrackShoes", combined)
    bpy.context.collection.objects.link(tread)
    tread.parent = rig
    modifier = tread.modifiers.new("Track shoe skin", "ARMATURE")
    modifier.object = rig
    for slot, (name, (index, rest)) in enumerate(shoes.items()):
        group = tread.vertex_groups.new(name=name)
        group.add(list(range(slot * len(vertices), (slot + 1) * len(vertices))), 1.0, "REPLACE")
        bone = rig.pose.bones[name]
        for frame in range(1, 32):
            position = pitch * index + travel * (frame - 1) / 30
            x, z, angle = track_pose(position, rear, front, height, radius)
            bone.location = (x - rest[0], 0, z - rest[2])
            bone.rotation_quaternion = Quaternion((0, 1, 0), angle + tau * int(position / perimeter))
            bone.keyframe_insert(data_path="location", frame=frame)
            bone.keyframe_insert(data_path="rotation_quaternion", frame=frame)
    animation = rig.animation_data
    action = animation.action
    track = animation.nla_tracks.new()
    track.name = "Wheel_Roll"
    track.strips.new(track.name, 1, action)
    animation.action = None

    args.output.mkdir(parents=True, exist_ok=True)
    bpy.context.scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / f"{args.profile}-treads.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / f"{args.profile}-treads.glb"),
                              export_format="GLB", export_animation_mode="NLA_TRACKS",
                              export_force_sampling=True)


if __name__ == "__main__":
    main()
