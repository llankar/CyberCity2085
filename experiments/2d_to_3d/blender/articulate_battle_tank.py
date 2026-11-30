"""Export the painted tank with an articulated turret recoil clip."""

import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Matrix

from articulate_cargo_hauler import articulate_wheels, keep_faces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = "TankHull"
    # The measured turret ring sits in the horizontal seam above the hull.
    turret_faces = {face.index for face in hull.data.polygons if face.center.z > -0.066}
    if not turret_faces or len(turret_faces) == len(hull.data.polygons):
        raise ValueError("The turret cut must retain geometry on both sides")
    turret_mesh = hull.data.copy()
    keep_faces(turret_mesh, turret_faces.__contains__)
    keep_faces(hull.data, lambda index: index not in turret_faces)
    turret = bpy.data.objects.new("TankTurret", turret_mesh)
    scene.collection.objects.link(turret)

    for frame, recoil in ((1, 0.0), (4, -0.035), (7, -0.016), (14, 0.0)):
        turret.location.x = recoil
        turret.keyframe_insert(data_path="location", index=0, frame=frame)
    animation = turret.animation_data
    action = animation.action
    action.name = "Shoot"
    track = animation.nla_tracks.new()
    track.name = "Shoot"
    track.strips.new(track.name, 1, action)
    animation.action = None
    wheels = articulate_wheels(
        hull, ((-0.337, -0.223, -0.107, 0.013, 0.135, 0.257), -0.269, 0.163, (0.100, 0.238), 0.049)
    )
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj in (hull, turret) or obj in wheels)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "battle-tank.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "battle-tank.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
