"""Separate painted ground vehicle wheels and export a roll cycle."""
import argparse
from math import pi, tau
from pathlib import Path
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector


# Axle positions, vertical center, half-track, lateral cut band and radius.
PROFILES = {
    "neon-taxi": ((-0.321, 0.329), -0.212, 0.191, (0.137, 0.246), 0.103),
    "courier-van": ((-0.311, 0.323), -0.185, 0.178, (0.131, 0.222), 0.076),
    "executive-sedan": ((-0.282, 0.315), -0.074, 0.161, (0.118, 0.196), 0.077),
    "street-food-truck": ((-0.231, 0.322), -0.315, 0.190, (0.140, 0.240), 0.084),
    "armored-ambulance": ((-0.344, 0.298), -0.238, 0.191, (0.135, 0.240), 0.105),
    "bus-shuttle": ((-0.297, 0.304), -0.148, 0.101, (0.056, 0.135), 0.059),
    "utility-crawler": ((-0.365, 0.215), -0.208, 0.179, (0.121, 0.239), 0.072),
    "delivery-rover": ((-0.278, -0.001, 0.272), -0.294, 0.240, (0.166, 0.329), 0.127),
    "cargo-hauler": ((-0.371, -0.202, 0.267), -0.201, 0.151, (0.106, 0.198), 0.083),
    "family-transport": ((-0.280, 0.321), -0.233, 0.209, (0.155, 0.266), 0.091),
    "apc": ((-0.289, -0.103, 0.087, 0.277), -0.320, 0.177, (0.125, 0.234), 0.092),
    "recon-buggy": ((-0.366, -0.053, 0.154, 0.349), -0.181, 0.145, (0.095, 0.205), 0.095),
    "missile-truck": ((-0.286, -0.091, 0.110, 0.292), -0.253, 0.154, (0.102, 0.203), 0.087),
    "anti-air-truck": ((-0.301, 0.099, 0.326), -0.198, 0.129, (0.084, 0.199), 0.083),
    "riot-crawler": ((-0.356, -0.239, -0.122, -0.006, 0.11, 0.229), -0.298, 0.192, (0.146, 0.247), 0.055),
    "shield-carrier": ((-0.326, 0.312), -0.253, 0.153, (0.090, 0.207), 0.089),
}


def keep_faces(mesh, predicate):
    edit = bmesh.new()
    edit.from_mesh(mesh)
    bmesh.ops.delete(edit, geom=[face for face in edit.faces if not predicate(face.index)], context="FACES")
    edit.to_mesh(mesh)
    edit.free()
    mesh.update()


def articulate_wheels(hull, profile, *, minimum_faces=150):
    scene = bpy.context.scene
    source = hull.data
    wheel_faces = set()
    wheels = []
    axles, height, half_track, (inner, outer), radius = profile
    for axle, x in enumerate(axles, start=1):
        for side in (-1, 1):
            center = Vector((x, side * half_track, height))
            candidates = {
                face.index for face in source.polygons
                if inner < face.center.y * side < outer
                and (face.center.x - x) ** 2 + (face.center.z - center.z) ** 2 < radius ** 2
            }
            if len(candidates) < minimum_faces or wheel_faces.intersection(candidates):
                raise ValueError(f"Invalid wheel segmentation at axle {axle}, side {side}")
            wheel_faces.update(candidates)
            mesh = source.copy()
            keep_faces(mesh, candidates.__contains__)
            mesh.transform(Matrix.Translation(-center))
            wheel = bpy.data.objects.new(f"VehicleWheel_{axle}_{'L' if side > 0 else 'R'}", mesh)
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
    return wheels


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=PROFILES, default="cargo-hauler")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    alignment = Matrix.Identity(4)
    if args.profile in ("recon-buggy", "anti-air-truck"):
        alignment = Matrix.Rotation(-pi / 2, 4, "Z")
    elif args.profile == "shield-carrier":
        alignment = Matrix.Rotation(pi / 2, 4, "Z")
    hull.data.transform(alignment @ hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = args.profile + "_Hull"
    if args.profile == "anti-air-truck":
        # The reconstruction includes a second, detached strip beside the cab.
        keep_faces(hull.data, lambda index: -0.20 < hull.data.polygons[index].center.y < 0.26)
    minimum_faces = 80 if args.profile == "riot-crawler" else 150
    wheels = articulate_wheels(hull, PROFILES[args.profile], minimum_faces=minimum_faces)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj == hull or obj in wheels)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / f"{args.profile}.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / f"{args.profile}.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )
    print("Wheel faces:", [len(wheel.data.polygons) for wheel in wheels])


if __name__ == "__main__":
    main()
