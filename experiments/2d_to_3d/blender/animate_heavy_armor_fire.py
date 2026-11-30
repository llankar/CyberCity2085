"""Add an aim, recoil and recovery clip to an existing powered armor rig."""
import argparse
from collections import defaultdict
from math import radians
from pathlib import Path
import sys

import bpy
from mathutils import Vector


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


def bind_samurai_right_arm(rig):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    shoulder = body.vertex_groups["upper_arm.R"]
    forearm = body.vertex_groups["forearm.R"]
    chest = body.vertex_groups["chest"]
    matched = set()
    for island in mesh_islands(body):
        points = [body.data.vertices[index].co for index in island]
        if max(point.x for point in points) > -0.12 or min(point.x for point in points) > -0.52:
            continue
        bottom = min(point.z for point in points)
        top = max(point.z for point in points)
        if 0.90 < bottom < 1.04 and 1.0 < top < 1.14 and len(island) < 100 and all(point.x < -0.50 for point in points):
            for group in body.vertex_groups:
                group.remove(island)
            forearm.add(island, 1.0, "REPLACE")
            matched.add("wrist")
        elif (
            1.70 < bottom < 1.96 and 2.06 < top < 2.13
            and 800 < len(island) < 1800 and all(point.x < -0.25 for point in points)
        ):
            # This upper plate is part of the torso shell, above the arm hinge.
            for group in body.vertex_groups:
                group.remove(island)
            chest.add(island, 1.0, "REPLACE")
            matched.add("pauldron")
        elif 1.0 < bottom < 1.05 and 2.0 < top < 2.12 and len(island) > 5000:
            for group in body.vertex_groups:
                group.remove(island)
            for index, point in zip(island, points):
                # Keep the medial edge at the torso and blend the elbow on
                # the outer portion of the reconstructed sleeve.
                torso = clamp((point.x + 0.42) / 0.26) * clamp((point.z - 1.40) / 0.45)
                wrist = clamp((1.50 - point.z) / 0.35) * (1.0 - torso)
                for group, weight in ((chest, torso), (forearm, wrist), (shoulder, 1.0 - torso - wrist)):
                    if weight > 0.0:
                        group.add([index], weight, "REPLACE")
            matched.add("sleeve")
    if matched != {"wrist", "sleeve", "pauldron"}:
        raise ValueError("Expected Samurai wrist, right sleeve and pauldron islands")


def clamp(value):
    return max(0.0, min(1.0, value))


def bind_corp37_robot_rifle(rig):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    barrel = []
    for island in mesh_islands(body):
        points = [body.data.vertices[index].co for index in island]
        if (
            all(-0.73 < point.x < -0.37 and 0.79 < point.z < 1.53 for point in points)
            and min(point.y for point in points) < -0.27
        ):
            barrel.extend(island)
    if len(barrel) < 1800:
        raise ValueError("Expected Corp 37 heavy robot rifle components")
    for group in body.vertex_groups:
        group.remove(barrel)
    body.vertex_groups["forearm.R"].add(barrel, 1.0, "REPLACE")


def bind_samurai_weapon(rig, profile):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    elite = profile == "samurai_line_elite"
    weapons = {"forearm.L": [], "forearm.R": []}
    for island in mesh_islands(body):
        points = [body.data.vertices[index].co for index in island]
        x0, y0, z0 = (min(point[axis] for point in points) for axis in range(3))
        x1, _, z1 = (max(point[axis] for point in points) for axis in range(3))
        if elite:
            if x0 > 0.70 and y0 < -0.5 and z1 < 1.25:
                weapons["forearm.L"].extend(island)
            elif x0 < -0.70 and x1 < -0.30 and z0 > 0.6 and z1 < 1.45:
                weapons["forearm.R"].extend(island)
        elif x1 < 0.02 and y0 < -0.5 and z1 < 1.30:
            weapons["forearm.R"].extend(island)
    if len(weapons["forearm.R"]) < 2000 or (elite and len(weapons["forearm.L"]) < 2000):
        raise ValueError(f"Missing rigid Samurai weapon islands for {profile}")
    for joint, indices in weapons.items():
        if indices:
            for group in body.vertex_groups:
                group.remove(indices)
            body.vertex_groups[joint].add(indices, 1.0, "REPLACE")


def bind_commander_weapon(rig, profile):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    indices = []
    for island in mesh_islands(body):
        points = [body.data.vertices[index].co for index in island]
        x0, y0, z0 = (min(point[axis] for point in points) for axis in range(3))
        x1, _, z1 = (max(point[axis] for point in points) for axis in range(3))
        if profile == "corp37_armor_commander":
            matches = -0.5 < x0 and x1 < -0.18 and y0 < -0.2 and 1.36 < z0 and z1 < 1.72
        else:
            matches = x0 < -0.61 and x1 < -0.26 and y0 < -0.20 and 0.63 < z0 and z1 < 1.58
        if matches:
            indices.extend(island)
    if len(indices) < 1200:
        raise ValueError(f"Missing reconstructed weapon islands for {profile}")
    for group in body.vertex_groups:
        group.remove(indices)
    body.vertex_groups["forearm.R"].add(indices, 1.0, "REPLACE")


def bind_playable_weapon(rig, profile):
    body = next(obj for obj in rig.children if obj.type == "MESH")
    heavy = profile == "power_armor_heavy"
    indices = []
    for island in mesh_islands(body):
        points = [body.data.vertices[index].co for index in island]
        min_x, min_y, min_z = (min(point[axis] for point in points) for axis in range(3))
        max_x, max_y, max_z = (max(point[axis] for point in points) for axis in range(3))
        if heavy:
            is_weapon = max_x < -0.55 and min_x > -0.80 and min_y < -0.27 and max_z < 1.32 and min_z > 0.60
        else:
            is_weapon = min_x > -0.36 and max_x < 0.11 and min_y < -0.27 and max_z < 1.72 and min_z > 0.65
        if is_weapon:
            indices.extend(island)
    if len(indices) < 1500:
        raise ValueError(f"Missing firing geometry for {profile}")
    if not heavy:
        # Bring the centrally painted rifle to the right gauntlet in rest pose.
        offset = Vector((-0.44, -0.05, -0.32))
        for index in indices:
            body.data.vertices[index].co += offset
    for group in body.vertex_groups:
        group.remove(indices)
    body.vertex_groups["forearm.R"].add(indices, 1.0, "REPLACE")


# (frame, right arm, left arm, torso, helmet), with the right arm
# carrying the painted weapon on both playable variants.
FIRE_POSES = {
    "corp37_armor_commander": ((1, 0, 0, 0, 0), (6, 9, 0, -2, 1),
                               (8, 15, 0, 4, -2), (21, 0, 0, 0, 0)),
    "samurai_armor_commander": ((1, 0, 0, 0, 0), (6, 5, 0, -2, 1),
                                (8, 11, 0, 5, -2), (21, 0, 0, 0, 0)),
    "samurai_line_grunt": ((1, 0, 0, 0, 0), (6, 12, 0, -2, 1),
                          (8, 18, 0, 4, -2), (20, 0, 0, 0, 0)),
    "samurai_line_elite": ((1, 0, 0, 0, 0), (6, 12, 0, -2, 1),
                          (8, 18, 0, 4, -2), (20, 0, 0, 0, 0)),
    "giant_assault_mech": ((1, 0, 0, 0, 0), (6, 0, 0, -3, 1),
                          (8, 0, 0, 8, -3), (12, 0, 0, -2, 1), (21, 0, 0, 0, 0)),
    "giant_twin_cannon": ((1, 0, 0, 0, 0), (9, 28, 28, -2, 0),
                          (11, 34, 34, 5, -2), (15, 28, 28, -1, 0), (24, 0, 0, 0, 0)),
    "corp37_robot_commander": ((1, 0, 0, 0, 0), (6, 49, 9, -3, 2), (8, 58, 10, 6, -4),
                               (13, 50, 8, -1, 1), (21, 0, 0, 0, 0)),
    "samurai_robot_commander": ((1, 0, 0, 0, 0), (7, 4, 45, -3, 2), (9, 4, 54, 5, -3),
                                (14, 2, 45, 0, 1), (22, 0, 0, 0, 0)),
    "samurai_robot_elite": ((1, 0, 0, 0, 0), (6, 3, 5, -6, 4), (8, 3, 5, 8, -5),
                            (12, 2, 3, 1, -1), (20, 0, 0, 0, 0)),
    "corp37_robot_grunt": ((1, 0, 0, 0, 0), (5, 15, 3, -2, 1), (7, 21, 4, 4, -2),
                           (10, 15, 3, 0, 1), (18, 0, 0, 0, 0)),
    "samurai_robot_grunt": ((1, 0, 0, 0, 0), (5, 14, 8, -3, 1), (7, 20, 8, 4, -2),
                            (11, 14, 8, 0, 1), (19, 0, 0, 0, 0)),
    "corp37_robot_heavy": ((1, 0, 0, 0, 0), (7, 29, 6, -2, 2), (9, 36, 6, 5, -3),
                           (14, 29, 6, 0, 1), (22, 0, 0, 0, 0)),
    "samurai_robot_heavy": ((1, 0, 0, 0, 0), (6, 12, 4, -3, 2), (8, 18, 5, 6, -3),
                            (12, 12, 4, -1, 1), (20, 0, 0, 0, 0)),
    "samurai_heavy": ((1, 0, 0, 0, 0), (7, 68, 17, -3, 3), (9, 77, 19, 6, -4),
                      (13, 68, 17, -1, 1), (23, 0, 0, 0, 0)),
    "corp37": ((1, 0, 0, 0, 0), (7, 26, 58, -4, 4), (10, 32, 69, 7, -6),
               (13, 26, 58, -3, 3), (22, 0, 0, 0, 0)),
    "power_armor": ((1, 0, 0, 0, 0), (6, 35, 18, -3, 3), (8, 43, 20, 4, -3),
                    (12, 36, 18, 0, 0), (20, 0, 0, 0, 0)),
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
    elif args.profile == "corp37_robot_heavy":
        bind_corp37_robot_rifle(rig)
    elif args.profile == "samurai_heavy":
        bind_samurai_right_arm(rig)
    elif args.profile in ("samurai_line_grunt", "samurai_line_elite"):
        bind_samurai_weapon(rig, args.profile)
    elif args.profile in ("corp37_armor_commander", "samurai_armor_commander"):
        bind_commander_weapon(rig, args.profile)
    elif args.profile in ("power_armor", "power_armor_heavy"):
        bind_playable_weapon(rig, args.profile)
    animation = rig.animation_data
    for track in animation.nla_tracks:
        track.mute = True
    animation.action = None
    # Evaluating a new action leaves unkeyed pose channels at their last value.
    # Start with planted feet rather than inheriting a gait or shutdown pose.
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    action = bpy.data.actions.new("Shoot")
    animation.action = action
    for bone in rig.pose.bones:
        bone.keyframe_insert("location", frame=1)
        bone.keyframe_insert("rotation_euler", frame=1)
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
