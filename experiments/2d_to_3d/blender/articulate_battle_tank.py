"""Export the painted tank with an articulated turret recoil clip."""

import argparse
from math import pi
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from articulate_cargo_hauler import articulate_wheels, keep_faces


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=("battle-tank", "railgun-destroyer"), default="battle-tank")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    hull = next(obj for obj in scene.objects if obj.type == "MESH")
    hull.data.transform(hull.matrix_world)
    hull.parent = None
    hull.matrix_world = Matrix.Identity(4)
    hull.name = "TankHull"
    railgun = args.profile == "railgun-destroyer"
    if railgun:
        # A partial second vehicle lies outside the main hull in the source.
        keep_faces(hull.data, lambda index: hull.data.polygons[index].center.x < 0.26)
        hull.data.transform(Matrix.Rotation(pi / 2, 4, "Z") @ Matrix.Translation((0.113, 0, 0)))
    # The measured turret ring sits in the horizontal seam above the hull.
    turret_height = 0.046 if railgun else -0.066
    turret_faces = {face.index for face in hull.data.polygons if face.center.z > turret_height}
    if not turret_faces or len(turret_faces) == len(hull.data.polygons):
        raise ValueError("The turret cut must retain geometry on both sides")
    turret_mesh = hull.data.copy()
    keep_faces(turret_mesh, turret_faces.__contains__)
    keep_faces(hull.data, lambda index: index not in turret_faces)
    turret = bpy.data.objects.new("TankTurret", turret_mesh)
    scene.collection.objects.link(turret)
    muzzle = None
    if railgun:
        tip = sorted((vertex.co for vertex in turret_mesh.vertices), key=lambda point: point.x)[-12:]
        muzzle = bpy.data.objects.new("WeaponMuzzle", None)
        scene.collection.objects.link(muzzle)
        muzzle.parent = turret
        muzzle.location = sum(tip, Vector()) / len(tip)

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
    wheel_profile = (
        ((-0.304, -0.146, 0.010, 0.168, 0.327), -0.227, 0.234, (0.165, 0.345), 0.064)
        if railgun else
        ((-0.337, -0.223, -0.107, 0.013, 0.135, 0.257), -0.269, 0.163, (0.100, 0.238), 0.049)
    )
    wheels = articulate_wheels(hull, wheel_profile, minimum_faces=65 if railgun else 150)
    scene.render.fps = 30
    scene.frame_set(1)
    for obj in scene.objects:
        obj.select_set(obj in (hull, turret, muzzle) or obj in wheels)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / f"{args.profile}.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / f"{args.profile}.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
