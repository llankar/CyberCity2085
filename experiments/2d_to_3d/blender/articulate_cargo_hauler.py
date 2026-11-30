"""Extract the cargo hauler's six textured wheels and export a roll cycle."""
import argparse
from math import tau
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector


def keep_faces(mesh, predicate):
    edit = bmesh.new()
    edit.from_mesh(mesh)
    bmesh.ops.delete(edit, geom=[face for face in edit.faces if not predicate(face.index)], context="FACES")
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = "CargoHaulerHull"
    source = hull.data
    wheel_faces = set()
    wheels = []
    for axle, x in enumerate((-0.371, -0.202, 0.267), start=1):
        for side in (-1, 1):
            center = Vector((x, side * 0.151, -0.201))
            candidates = {
                face.index for face in source.polygons
                if 0.106 < face.center.y * side < 0.198
                and (face.center.x - x) ** 2 + (face.center.z - center.z) ** 2 < 0.083 ** 2
            }
            if len(candidates) < 150 or wheel_faces.intersection(candidates):
                raise ValueError(f"Invalid wheel segmentation at axle {axle}, side {side}")
            wheel_faces.update(candidates)
            mesh = source.copy()
            keep_faces(mesh, candidates.__contains__)
            mesh.transform(Matrix.Translation(-center))
            wheel = bpy.data.objects.new(f"CargoWheel_{axle}_{'L' if side > 0 else 'R'}", mesh)
            scene.collection.objects.link(wheel)
            wheel.location = center
            for frame, angle in ((1, 0), (31, tau)):
                wheel.rotation_euler.y = angle
                wheel.keyframe_insert("rotation_euler", frame=frame)
            animation = wheel.animation_data
            action = animation.action
            for curve in action.fcurves:
                for key in curve.keyframe_points:
                    key.interpolation = "LINEAR"
            track = animation.nla_tracks.new()
            track.name = "Wheel_Roll"
            track.strips.new(track.name, 1, action)
            animation.action = None
            wheels.append(wheel)

    keep_faces(source, lambda index: index not in wheel_faces)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj == hull or obj in wheels)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "cargo-hauler.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "cargo-hauler.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )
    print("Cargo wheel faces:", [len(wheel.data.polygons) for wheel in wheels])


if __name__ == "__main__":
    main()
