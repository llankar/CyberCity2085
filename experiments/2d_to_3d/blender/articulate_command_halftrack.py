"""Separate the two scanner dishes from the reconstructed command halftrack."""

import argparse
from math import pi, radians
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from articulate_cargo_hauler import keep_faces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(Matrix.Rotation(-pi / 2, 4, "Z") @ hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = "CommandHalftrackHull"
    # Omit the detached lateral vehicle scraps visible in the source projection.
    keep_faces(hull.data, lambda index: abs(hull.data.polygons[index].center.y) < 0.18)
    removed = set()
    dishes = []
    for index, (left, right, pivot) in enumerate(((-0.31, -0.18, -0.266), (-0.13, 0.02, -0.068)), start=1):
        faces = {face.index for face in hull.data.polygons
                 if left < face.center.x < right and face.center.z > 0.10}
        if len(faces) < 100:
            raise ValueError(f"Scanner {index} was not resolved in the source mesh")
        removed.update(faces)
        mesh = hull.data.copy()
        keep_faces(mesh, faces.__contains__)
        center = Vector((pivot, 0, 0.10))
        mesh.transform(Matrix.Translation(-center))
        dish = bpy.data.objects.new(f"CommandScanner_{index}", mesh)
        scene.collection.objects.link(dish)
        dish.location = center
        for frame, angle in ((1, 0), (19, 26), (55, -26), (73, 0)):
            dish.rotation_euler.z = radians(angle if index == 1 else -angle)
            dish.keyframe_insert("rotation_euler", index=2, frame=frame)
        animation = dish.animation_data
        action = animation.action
        track = animation.nla_tracks.new()
        track.name = "Idle"
        track.strips.new(track.name, 1, action)
        animation.action = None
        dishes.append(dish)
    keep_faces(hull.data, lambda index: index not in removed)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj == hull or obj in dishes)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "command-halftrack.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "command-halftrack.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
