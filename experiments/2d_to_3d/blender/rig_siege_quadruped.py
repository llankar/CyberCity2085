"""Rig the original textured siege robot with four diagonal mechanical steps."""
import argparse
from math import cos, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def build_rig(body):
    armature = bpy.data.armatures.new("Siege rig")
    rig = bpy.data.objects.new("Siege rig", armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, head, tail, parent=None):
        joint = armature.edit_bones.new(name)
        joint.head, joint.tail = head, tail
        if parent:
            joint.parent = armature.edit_bones[parent]

    bone("Hull", (0, 0, 0), (0, 0, 0.3))
    bone("Turret", (0, 0, 0.53), (0, -0.22, 0.53), "Hull")
    legs = []
    for front, y in (("Front", -0.30), ("Rear", 0.29)):
        for side, sign in (("L", 1), ("R", -1)):
            name = f"{front}.{side}"
            hip = (sign * 0.25, y * 0.84, 0.39)
            knee = (sign * 0.32, y, 0.18)
            foot = (sign * 0.32, y * 1.08, 0.04)
            bone(name, hip, knee, "Hull")
            bone(f"Shin.{name}", knee, foot, name)
            legs.append(name)
    bpy.ops.object.mode_set(mode="OBJECT")

    groups = {joint.name: body.vertex_groups.new(name=joint.name) for joint in armature.bones}
    for vertex in body.data.vertices:
        x, y, z = vertex.co
        name = "Turret" if z > 0.54 else "Hull"
        if abs(x) > 0.20 and abs(y) > 0.12 and z < 0.42:
            name = ("Front" if y < 0 else "Rear") + (".L" if x > 0 else ".R")
            if z < 0.18:
                name = "Shin." + name
        groups[name].add([vertex.index], 1.0, "REPLACE")
    body.parent = rig
    body.modifiers.new("Siege joints", "ARMATURE").object = rig
    return rig, legs


def animate(rig, legs):
    rig.animation_data_create()
    for name, length in (("Idle", 60), ("Walk", 36), ("Shoot", 24),
                         ("Melee", 30), ("Hit", 20), ("Death", 40)):
        action = bpy.data.actions.new(name)
        rig.animation_data.action = action
        for frame in range(1, length + 2):
            phase = (frame - 1) / length
            pulse = sin(phase * tau / 2)
            for joint in rig.pose.bones:
                joint.rotation_mode = "XYZ"
                joint.rotation_euler = (0, 0, 0)
                joint.location = (0, 0, 0)
            hull, turret = rig.pose.bones["Hull"], rig.pose.bones["Turret"]
            if name == "Walk":
                for index, leg in enumerate(legs):
                    cycle = phase * tau + (tau / 2 if index in (1, 2) else 0)
                    rig.pose.bones[leg].rotation_euler.x = radians(10) * sin(cycle)
                    rig.pose.bones["Shin." + leg].rotation_euler.x = radians(13) * max(0, cos(cycle))
            elif name == "Shoot":
                turret.location.y = -0.07 * pulse ** 6
            elif name in ("Hit", "Melee", "Idle"):
                angle = {"Hit": 6, "Melee": -9, "Idle": 1.5}[name]
                turret.rotation_euler.x = radians(angle) * pulse
            else:
                hull.location.y = -0.12 * phase
                turret.rotation_euler.x = radians(20) * phase
                for leg in legs:
                    rig.pose.bones[leg].rotation_euler.x = radians(15) * phase
            for joint in rig.pose.bones:
                joint.keyframe_insert("rotation_euler", frame=frame)
                joint.keyframe_insert("location", frame=frame)
        rig.animation_data.action = None
        track = rig.animation_data.nla_tracks.new()
        track.name = name
        track.strips.new(name, 1, action)
        track.mute = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    body = next(obj for obj in bpy.context.scene.objects if obj.type == "MESH")
    body.data.transform(body.matrix_world)
    body.parent = None
    body.matrix_world = Matrix.Identity(4)
    vertices = [vertex.co for vertex in body.data.vertices]
    center = Vector(tuple((min(v[i] for v in vertices) + max(v[i] for v in vertices)) / 2 for i in range(3)))
    center.z = min(v.z for v in vertices)
    body.data.transform(Matrix.Translation(-center))
    rig, legs = build_rig(body)
    # This unit occupies one logical cell, including on narrow interior maps.
    # The silhouette can extend past that cell, but must leave adjacent units readable.
    rig.scale = (2.05,) * 3
    animate(rig, legs)
    for joint in rig.pose.bones:
        joint.matrix_basis.identity()
    bpy.context.scene.render.fps = 30
    bpy.context.scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "siege.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / "siege.glb"), export_format="GLB",
                              export_animation_mode="ACTIONS", export_force_sampling=True)


if __name__ == "__main__":
    main()
