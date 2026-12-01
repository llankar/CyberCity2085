"""Extract two rolling wheels from the textured Bike Scout reconstruction."""
import argparse
from math import pi, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

from articulate_cargo_hauler import keep_faces


def animate_rider(hull, scene):
    armature = bpy.data.armatures.new("Bike Scout rider")
    rig = bpy.data.objects.new("Bike Scout rider", armature)
    scene.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    frame = armature.edit_bones.new("BikeFrame")
    frame.head = (0, 0, 0)
    frame.tail = (0, 0, .30)
    rider = armature.edit_bones.new("RiderTorso")
    rider.head = (0, .03, .51)
    rider.tail = (0, .03, .85)
    rider.parent = frame
    bpy.ops.object.mode_set(mode="OBJECT")
    group = hull.vertex_groups.new(name="RiderTorso")
    stationary = hull.vertex_groups.new(name="BikeFrame")
    for vertex in hull.data.vertices:
        _, y, z = vertex.co
        weight = min(1.0, max(0.0, (z - .52) / .16), max(0.0, (y + .24) / .16))
        if weight > 0.0:
            group.add([vertex.index], weight, "REPLACE")
        if weight < 1.0:
            stationary.add([vertex.index], 1.0 - weight, "REPLACE")
    hull.parent = rig
    hull.modifiers.new("Mounted rider deformation", "ARMATURE").object = rig
    rig.animation_data_create()
    bone = rig.pose.bones["RiderTorso"]
    bone.rotation_mode = "XYZ"
    for clip, length, angle in (("Idle", 45, 2), ("Shoot", 18, -12), ("Hit", 16, -16), ("Death", 28, 38)):
        action = bpy.data.actions.new(clip)
        rig.animation_data.action = action
        for frame in range(1, length + 2):
            phase = (frame - 1) / length
            amplitude = phase * phase * (3 - 2 * phase) if clip == "Death" else sin(pi * phase) ** 2
            bone.rotation_euler.x = radians(angle) * amplitude
            bone.keyframe_insert("rotation_euler", frame=frame)
        rig.animation_data.action = None
        track = rig.animation_data.nla_tracks.new()
        track.name = clip
        track.strips.new(clip, 1, action)
        track.mute = True
    bone.rotation_euler.x = 0
    return rig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = "BikeScoutMounted"

    # This reconstruction has a second, detached wheel off the centerline.
    # The in-line tires are identified from the textured side view.
    wheel_faces = set()
    wheels = []
    for label, axle, lateral in (("Front", -.33, -.25), ("Rear", .32, -.16)):
        center = Vector((lateral, axle, -.31))
        faces = {
            face.index for face in hull.data.polygons
            if face.center.x < .10
            and (face.center.y - axle) ** 2 + (face.center.z - center.z) ** 2 < .158 ** 2
        }
        if len(faces) < 150 or wheel_faces.intersection(faces):
            raise ValueError(f"Invalid {label.lower()} wheel selection")
        wheel_faces.update(faces)
        mesh = hull.data.copy()
        keep_faces(mesh, faces.__contains__)
        mesh.transform(Matrix.Translation(-center))
        wheel = bpy.data.objects.new(f"VehicleWheel_{label}", mesh)
        scene.collection.objects.link(wheel)
        wheel.location = center
        for frame, angle in ((1, 0), (31, -tau)):
            wheel.rotation_euler.x = angle
            wheel.keyframe_insert("rotation_euler", frame=frame)
        animation = wheel.animation_data
        for curve in animation.action.fcurves:
            for key in curve.keyframe_points:
                key.interpolation = "LINEAR"
        track = animation.nla_tracks.new()
        track.name = "Wheel_Roll"
        track.strips.new(track.name, 1, animation.action)
        animation.action = None
        wheels.append(wheel)
    keep_faces(hull.data, lambda index: index not in wheel_faces and hull.data.polygons[index].center.x < .14)
    ground = min(vertex.co.z + obj.location.z for obj in [hull, *wheels] for vertex in obj.data.vertices)
    offset = Vector((.20, 0, -ground))
    hull.data.transform(Matrix.Translation(offset))
    for wheel in wheels:
        wheel.location += offset
    rig = animate_rider(hull, scene)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj in (hull, rig) or obj in wheels)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "bike_scout.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / "bike_scout.glb"), export_format="GLB",
                              use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True)
    print("BIKE_SCOUT_WHEEL_FACES", [len(wheel.data.polygons) for wheel in wheels])


if __name__ == "__main__":
    main()
