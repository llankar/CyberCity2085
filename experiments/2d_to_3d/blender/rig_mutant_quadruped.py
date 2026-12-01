"""Fit the authored quadruped gait to grounded, textured mutant animal meshes."""
import argparse
from math import cos, radians, sin, tau
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


# Coordinates in the centered, unit-length Blender mesh, with -Y forward.
FITS = {
    "mutant_crawler": {
        "front": ((.23, -.13, .72), (.37, -.27, .53), (.47, -.35, .29)),
        "rear": ((.23, .34, .43), (.28, -.16, .32), (.27, .35, .04)),
        "head": ((0, -.24, .72), (0, -.43, .69)),
        "head_boundary": -.27,
        "head_floor": .55,
        "leg_boundary": -.18,
        "leg_span": .54,
    },
    "crawler": {
        "front": ((.25, -.18, .75), (.34, -.17, .45), (.35, -.30, .04)),
        "rear": ((.22, .29, .48), (.18, -.03, .22), (.20, .37, .04)),
        "head": ((0, -.23, .79), (0, -.43, .73)),
        "head_boundary": -.25,
        "head_floor": .61,
        "leg_boundary": -.12,
        "leg_span": .43,
    },
    "boar": {
        "front": ((.137, -.19, .40), (.147, -.21, .22), (.153, -.23, .045)),
        "rear": ((.142, .25, .42), (.156, .29, .20), (.152, .30, .045)),
        "head": ((0, -.21, .43), (0, -.43, .28)),
    },
    "hyena": {
        "front": ((.138, -.16, .43), (.152, -.20, .22), (.160, -.25, .04)),
        "rear": ((.151, .22, .39), (.173, .16, .22), (.181, .29, .04)),
        "head": ((0, -.22, .45), (0, -.43, .34)),
    },
    "hound": {
        "front": ((.107, -.20, .36), (.126, -.20, .16), (.137, -.24, .04)),
        "rear": ((.115, .20, .35), (.126, .18, .16), (.130, .30, .04)),
        "head": ((.085, -.22, .45), (.113, -.44, .45)),
        "twin_heads": True,
    },
    "panther": {
        "front": ((.12, -.22, .37), (.14, -.25, .17), (.15, -.31, .035)),
        "rear": ((.13, .15, .41), (.15, .14, .19), (.16, .23, .04)),
        "head": ((0, -.26, .38), (0, -.44, .25)),
        "tail": ((0, .24, .40), (-.12, .43, .52)),
    },
    "stag": {
        "front": ((.105, -.17, .41), (.113, -.23, .21), (.117, -.28, .04)),
        "rear": ((.105, .22, .40), (.108, .22, .18), (.11, .33, .045)),
        "head": ((0, -.24, .45), (0, -.42, .51)),
        "head_boundary": -.25,
    },
    "elk": {
        "front": ((.15, -.17, .40), (.15, -.17, .20), (.15, -.17, .05)),
        "rear": ((.16, .26, .40), (.16, .28, .19), (.16, .30, .05)),
        "head": ((0, -.21, .42), (0, -.42, .35)),
        "head_boundary": -.23,
    },
    "cougar": {
        "front": ((.14, -.18, .35), (.15, -.23, .16), (.16, -.32, .04)),
        "rear": ((.14, .21, .34), (.16, .17, .17), (.17, .27, .04)),
        "head": ((0, -.25, .35), (0, -.43, .28)),
        "tail": ((0, .23, .35), (-.12, .43, .48)),
    },
    "horse": {
        "front": ((.15, -.20, .45), (.15, -.23, .22), (.16, -.24, .05)),
        "rear": ((.15, .20, .42), (.16, .19, .20), (.17, .24, .05)),
        "head": ((0, -.23, .48), (0, -.42, .56)),
        "head_boundary": -.25,
    },
    "crocodile": {
        "front": ((.16, -.12, .17), (.19, -.12, .08), (.21, -.18, .025)),
        "rear": ((.16, .15, .16), (.19, .16, .08), (.20, .20, .025)),
        "head": ((0, -.16, .20), (0, -.43, .14)),
        "head_boundary": -.20,
        "head_floor": .05,
        "tail": ((0, .23, .15), (0, .44, .09)),
        "tail_floor": .05,
    },
    "mole": {
        "front": ((.17, -.12, .42), (.18, -.19, .24), (.19, -.25, .035)),
        "rear": ((.16, .25, .36), (.16, .26, .17), (.17, .27, .04)),
        "head": ((0, -.20, .40), (0, -.44, .30)),
    },
    "bear": {
        "front": ((.17, -.15, .44), (.17, -.18, .23), (.17, -.23, .04)),
        "rear": ((.17, .28, .40), (.17, .28, .18), (.17, .32, .04)),
        "head": ((0, -.21, .46), (0, -.44, .39)),
        "head_boundary": -.25,
    },
    "lizard": {
        "front": ((.16, -.17, .27), (.18, -.18, .13), (.19, -.23, .03)),
        "rear": ((.16, .15, .28), (.18, .16, .14), (.20, .20, .035)),
        "head": ((0, -.22, .29), (0, -.44, .22)),
        "tail": ((0, .24, .20), (0, .44, .14)),
        "tail_floor": .08,
    },
    "scarab": {
        "front": ((.15, -.17, .34), (.16, -.19, .17), (.17, -.23, .035)),
        "rear": ((.15, .20, .31), (.16, .20, .16), (.17, .25, .035)),
        "head": ((0, -.23, .34), (0, -.43, .29)),
        "tail": ((0, .24, .36), (0, .44, .43)),
        "tail_floor": .25,
    },
    "quillback": {
        "front": ((.16, -.13, .33), (.18, -.13, .17), (.19, -.17, .03)),
        "rear": ((.16, .23, .29), (.17, .23, .15), (.19, .25, .03)),
        "head": ((0, -.22, .32), (0, -.43, .21)),
    },
    "turtle": {
        "front": ((.17, -.18, .18), (.18, -.19, .10), (.18, -.23, .035)),
        "rear": ((.17, .22, .18), (.18, .23, .10), (.18, .25, .035)),
        "head": ((0, -.23, .22), (0, -.44, .19)),
        "head_floor": .08,
    },
    "rat": {
        "front": ((.14, -.18, .32), (.15, -.20, .16), (.16, -.26, .04)),
        "rear": ((.13, .20, .29), (.15, .20, .15), (.16, .24, .04)),
        "head": ((0, -.22, .39), (0, -.43, .30)),
    },
    "wolf": {
        "front": ((.12, -.18, .34), (.15, -.20, .17), (.16, -.24, .04)),
        "middle": ((.13, .02, .32), (.15, .01, .16), (.16, .02, .04)),
        "rear": ((.12, .18, .31), (.15, .20, .16), (.16, .26, .04)),
        "head": ((0, -.24, .34), (0, -.43, .23)),
        "tail": ((0, .23, .36), (0, .45, .34)),
        "tail_floor": .24,
    },
    "raptor": {
        "rear": ((.12, .035, .29), (.14, .01, .14), (.14, -.05, .035)),
        "head": ((0, -.17, .50), (0, -.43, .51)),
        "head_boundary": -.20,
    },
    "gorilla": {
        "front": ((.22, -.19, .53), (.27, -.25, .26), (.28, -.32, .04)),
        "rear": ((.19, .18, .40), (.20, .22, .20), (.22, .24, .04)),
        "head": ((0, -.22, .58), (0, -.43, .49)),
    },
    "wingdog": {
        "front": ((.13, -.20, .33), (.16, -.20, .16), (.16, -.26, .04)),
        "rear": ((.14, .18, .31), (.15, .18, .17), (.16, .26, .04)),
        "head": ((0, -.22, .34), (0, -.43, .29)),
        "wing": ((.09, -.04, .42), (.27, .12, .55)),
    },
}


def build_rig(body, fit):
    armature = bpy.data.armatures.new("Mutant quadruped")
    rig = bpy.data.objects.new("Mutant quadruped", armature)
    bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, head, tail, parent=None):
        joint = armature.edit_bones.new(name)
        joint.head, joint.tail = head, tail
        if parent:
            joint.parent = armature.edit_bones[parent]

    bone("Body", (0, 0, .39), (0, 0, .67))
    head, snout = fit["head"]
    if fit.get("twin_heads"):
        bone("Head.l", head, snout, "Body")
        bone("Head.r", (-head[0], *head[1:]), (-snout[0], *snout[1:]), "Body")
    else:
        bone("Head", head, snout, "Body")
    if "tail" in fit:
        bone("Tail", *fit["tail"], "Body")
    if "wing" in fit:
        root, tip = fit["wing"]
        for side, sign in (("l", 1), ("r", -1)):
            bone(f"Wing.{side}", (root[0] * sign, *root[1:]), (tip[0] * sign, *tip[1:]), "Body")
    legs = []
    pairs = [pair for pair in ("front", "middle", "rear") if pair in fit]
    for pair in pairs:
        for side, sign in (("l", 1), ("r", -1)):
            name = f"{pair}.{side}"
            hip, knee, paw = ((x * sign, y, z) for x, y, z in fit[pair])
            bone(name, hip, knee, "Body")
            bone(f"shin.{name}", knee, paw, name)
            legs.append(name)
    bpy.ops.object.mode_set(mode="OBJECT")

    groups = {joint.name: body.vertex_groups.new(name=joint.name) for joint in armature.bones}
    head_boundary = fit.get("head_boundary", -.31)
    head_floor = fit.get("head_floor", .18)
    tail_floor = fit.get("tail_floor", .38)
    for vertex in body.data.vertices:
        x, y, z = vertex.co
        if "middle" in fit:
            pair = min(pairs, key=lambda pair: abs(y - fit[pair][1][1]))
        else:
            pair = "front" if y < fit.get("leg_boundary", 0) and "front" in fit else "rear"
        hip, knee, _ = fit[pair]
        weights = {"Body": 1.0}
        if y < head_boundary and z > head_floor:
            head = min(1.0, (head_boundary - y) / .12)
            head_name = ("Head.l" if x > 0 else "Head.r") if fit.get("twin_heads") else "Head"
            weights = {"Body": 1.0 - head, head_name: head}
        elif "tail" in fit and y > .26 and z > tail_floor:
            tail = min(1.0, (y - .26) / .12, (z - tail_floor) / .09)
            weights = {"Body": 1.0 - tail, "Tail": tail}
        elif "wing" in fit and abs(x) > .09 and z > .42:
            wing = min(1.0, (abs(x) - .09) / .12, (z - .42) / .07)
            weights = {"Body": 1.0 - wing, "Wing.l" if x > 0 else "Wing.r": wing}
        elif abs(x) > .035 and abs(y - knee[1]) < fit.get("leg_span", .2) and z < hip[2]:
            side = "l" if x > 0 else "r"
            name = f"{pair}.{side}"
            limb = min(1.0, (hip[2] - z) / .12)
            shin = min(1.0, max(0.0, (knee[2] + .07 - z) / .14))
            weights = {"Body": 1.0 - limb, name: limb * (1.0 - shin), f"shin.{name}": limb * shin}
        for name, weight in weights.items():
            if weight > 0:
                groups[name].add([vertex.index], weight, "REPLACE")
    body.parent = rig
    body.modifiers.new("Quadruped skin", "ARMATURE").object = rig
    return rig, legs


def animate(rig, legs):
    rig.animation_data_create()
    heads = [joint for joint in rig.pose.bones if joint.name.startswith("Head")]
    tail = rig.pose.bones.get("Tail")
    wings = [joint for joint in rig.pose.bones if joint.name.startswith("Wing.")]
    for label, length in (("Idle", 56), ("Walk", 30), ("Melee", 23), ("Hit", 16), ("Death", 33)):
        action = bpy.data.actions.new(label)
        rig.animation_data.action = action
        for frame in range(1, length + 2):
            phase = (frame - 1) / length
            pulse = sin(phase * tau / 2)
            for joint in rig.pose.bones:
                joint.matrix_basis.identity()
                joint.rotation_mode = "XYZ"
            body = rig.pose.bones["Body"]
            head_angle = 0.0
            if tail and label in ("Idle", "Walk"):
                tail.rotation_euler.z = radians(10) * sin(phase * tau)
            for index, wing in enumerate(wings):
                wing.rotation_euler.y = radians(13) * pulse * (1 if index == 0 else -1)
            if label == "Walk":
                body.location.y = .022 * (1 - cos(phase * tau * 2))
                head_angle = radians(4) * sin(phase * tau * 2)
                for index, name in enumerate(legs):
                    reverse = (index // 2 + index % 2) % 2
                    cycle = phase * tau + reverse * tau / 2
                    rig.pose.bones[name].rotation_euler.x = radians(17) * sin(cycle)
                    rig.pose.bones[f"shin.{name}"].rotation_euler.x = radians(17) * max(0, cos(cycle))
            elif label == "Death":
                fall = phase * phase * (3 - 2 * phase)
                body.location.y = -.21 * fall
                body.rotation_euler.z = radians(74) * fall
                head_angle = radians(18) * fall
            else:
                head_angle = radians({"Idle": 3, "Hit": 17, "Melee": -23}[label]) * pulse
                body.location.z = -.13 * pulse ** 4 if label == "Melee" else 0.0
            for index, head in enumerate(heads):
                head.rotation_euler.x = head_angle * (1.0 - index * .22)
            for joint in rig.pose.bones:
                joint.keyframe_insert("rotation_euler", frame=frame)
                joint.keyframe_insert("location", frame=frame)
        rig.animation_data.action = None
        track = rig.animation_data.nla_tracks.new()
        track.name = label
        track.strips.new(label, 1, action)
        track.mute = True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--fit", choices=FITS, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    body = next(obj for obj in bpy.context.scene.objects if obj.type == "MESH")
    body.data.transform(body.matrix_world)
    body.parent = None
    body.matrix_world = Matrix.Identity(4)
    low, high = (Vector(tuple(bound(v.co[i] for v in body.data.vertices) for i in range(3)))
                 for bound in (min, max))
    center = (low + high) / 2
    center.z = low.z
    body.data.transform(Matrix.Translation(-center))
    for material in body.data.materials:
        for node in material.node_tree.nodes:
            if node.type == "BSDF_PRINCIPLED":
                node.inputs["Metallic"].default_value = .10
    rig, legs = build_rig(body, FITS[args.fit])
    # Keep the low body legible at combat zoom. Only the rendered mesh grows.
    rig.scale = (1.3,) * 3
    assert all(abs(sum(group.weight for group in vertex.groups) - 1) < 1e-5 for vertex in body.data.vertices)
    animate(rig, legs)
    for joint in rig.pose.bones:
        joint.matrix_basis.identity()
    bpy.context.scene.render.fps = 30
    bpy.context.scene.frame_set(1)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj in (body, rig))
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "animal.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / "animal.glb"), export_format="GLB",
                              use_selection=True, export_animation_mode="NLA_TRACKS",
                              export_force_sampling=True, export_frame_range=False)


if __name__ == "__main__":
    main()
