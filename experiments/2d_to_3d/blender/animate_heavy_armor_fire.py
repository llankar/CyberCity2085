"""Add an aim, recoil and recovery clip to an existing powered armor rig."""
import argparse
from collections import defaultdict
from math import radians
from pathlib import Path
import sys

import bpy


def mesh_islands(body):
    """Group rigid faces across coincident positions at UV seams."""
    vertices = body.data.vertices
    keys = [tuple(round(value, 5) for value in vertex.co) for vertex in vertices]
    parents = {key: key for key in keys}

    def root(key):
        while parents[key] != key:
            parents[key] = parents[parents[key]]
            key = parents[key]
        return key

    for polygon in body.data.polygons:
        first = root(keys[polygon.vertices[0]])
        for index in polygon.vertices[1:]:
            parents[root(keys[index])] = first
    components = defaultdict(list)
    for index, key in enumerate(keys):
        components[root(key)].append(index)

    return components.values()


def bind_left_gauntlet(rig):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    vertices = body.data.vertices
    components = mesh_islands(body)
    gauntlet = [
        indices for indices in components
        if len(indices) > 1200
        and min(vertices[index].co.x for index in indices) > 0.45
        and 0.58 < min(vertices[index].co.z for index in indices) < 0.66
        and 1.19 < max(vertices[index].co.z for index in indices) < 1.27
    ]
    if len(gauntlet) != 1:
        raise ValueError("Expected one Corp 37 heavy left gauntlet island")
    indices = list(gauntlet[0])
    for component in components:
        if len(component) >= 500:
            continue
        points = [vertices[index].co for index in component]
        if (
            min(point.x for point in points) > 0.46
            and min(point.z for point in points) > 0.58
            and max(point.z for point in points) < 1.27
        ):
            indices.extend(component)
    for group in body.vertex_groups:
        group.remove(indices)
    body.vertex_groups["forearm.L"].add(indices, 1.0, "REPLACE")
    print(f"Bound {len(indices)} gauntlet vertices to forearm.L")


def bind_playable_heavy_weapon(rig):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    vertices = body.data.vertices
    weapon = [
        indices for indices in mesh_islands(body)
        if len(indices) > 1000
        and max(vertices[index].co.x for index in indices) < -0.55
        and min(vertices[index].co.y for index in indices) < -0.55
        and 0.60 < min(vertices[index].co.z for index in indices) < 0.75
    ]
    if len(weapon) != 1:
        raise ValueError("Expected one playable heavy weapon island")
    for group in body.vertex_groups:
        group.remove(weapon[0])
    body.vertex_groups["forearm.R"].add(weapon[0], 1.0, "REPLACE")


# (frame, right arm, left arm, torso, helmet), with the right arm
# carrying the painted weapon on both playable variants.
FIRE_POSES = {
    "corp37": ((1, 0, 0, 0, 0), (7, 26, 58, -4, 4), (10, 32, 69, 7, -6),
               (13, 26, 58, -3, 3), (22, 0, 0, 0, 0)),
    "power_armor": ((1, 0, 0, 0, 0), (6, 57, 18, -3, 3), (8, 65, 20, 4, -3),
                    (12, 58, 18, 0, 0), (20, 0, 0, 0, 0)),
    "power_armor_heavy": ((1, 0, 0, 0, 0), (8, 46, 10, -3, 3), (10, 55, 12, 6, -4),
                          (15, 47, 10, 0, 0), (24, 0, 0, 0, 0)),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--profile", choices=FIRE_POSES, default="corp37")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    rig = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    if args.profile == "corp37":
        bind_left_gauntlet(rig)
    elif args.profile == "power_armor_heavy":
        bind_playable_heavy_weapon(rig)
    animation = rig.animation_data
    for track in animation.nla_tracks:
        track.mute = True
    action = bpy.data.actions.new("Shoot")
    animation.action = action
    # Keep the boots planted. Read the brief recoil through the shoulders and arms.
    for frame, right_arm, left_arm, chest, head in FIRE_POSES[args.profile]:
        for name, pitch in {
            "upper_arm.R": -right_arm,
            "upper_arm.L": -left_arm,
            "forearm.L": -left_arm * 0.18,
            "chest": chest,
            "head": head,
        }.items():
            bone = rig.pose.bones[name]
            bone.rotation_mode = "XYZ"
            bone.rotation_euler = (radians(pitch), 0, 0)
            bone.keyframe_insert("rotation_euler", frame=frame)
    animation.action = None
    track = animation.nla_tracks.new()
    track.name = action.name
    track.strips.new(action.name, 1, action)
    track.mute = True

    bpy.context.scene.frame_set(1)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == rig or obj in rig.children_recursive)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "robot_actions.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "robot_actions.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="ACTIONS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
