"""Fit the existing katana prop to the reconstructed Samurai's attack pose."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from retarget_holo_cast import add_pistol_muzzle


def add_pistol(rig, source):
    with bpy.data.libraries.load(str(source), link=False) as (available, loaded):
        loaded.objects = [name for name in available.objects
                          if name == "HoloHackerRigTrial" or name.startswith("EquipmentDrawn_")]
    source_rig = next(obj for obj in loaded.objects if obj.type == "ARMATURE")
    target_hand = rig.data.bones["hand_r"].matrix_local
    source_hand = source_rig.data.bones["hand_r"].matrix_local
    for prop in loaded.objects:
        if prop.type != "MESH":
            continue
        bpy.context.collection.objects.link(prop)
        prop.data = prop.data.copy()
        prop.data.transform(target_hand @ source_hand.inverted())
        prop.parent = rig
        prop.matrix_parent_inverse.identity()
        prop.matrix_basis.identity()
        for modifier in prop.modifiers:
            if modifier.type == "ARMATURE":
                modifier.object = rig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--asset", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--pistol-source", type=Path, help="Reuse the fitted Holo Hacker pistol mesh")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    rig = bpy.data.objects["UnarmedRook175"]
    images_before = set(bpy.data.images)
    bpy.ops.import_scene.fbx(filepath=str(args.asset / "Meshes/SM_Katana.fbx"))
    for image in set(bpy.data.images) - images_before:
        bpy.data.images.remove(image)
    sword = next(obj for obj in bpy.context.selected_objects if obj.type == "MESH")
    sword.name = "EquipmentMelee_Katana"
    sword.data.transform(sword.matrix_world)
    track = rig.animation_data.nla_tracks["Melee"]
    track.mute = False
    scene = bpy.context.scene
    scene.frame_set(round(sum(track.strips[0].action.frame_range) / 2))
    hand = rig.pose.bones["hand_r"]
    grip = hand.head.lerp(rig.pose.bones["middle_01_r"].head, 0.4)
    forward = Vector((-0.45, -1.0, 0.12)).normalized()
    aim = Vector((0, 0, 1)).rotation_difference(forward)
    rest_from_pose = hand.bone.matrix_local @ hand.matrix.inverted()
    for vertex in sword.data.vertices:
        vertex.co = rest_from_pose @ (grip + aim @ ((vertex.co - Vector((0, 0, -0.07))) * 0.78))
    sword.parent = rig
    sword.matrix_world.identity()
    group = sword.vertex_groups.new(name="hand_r")
    group.add(list(range(len(sword.data.vertices))), 1.0, "REPLACE")
    sword.modifiers.new("Follow sword hand", "ARMATURE").object = rig

    material = bpy.data.materials.new("Katana finish")
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Metallic"].default_value = 0.48
    shader.inputs["Roughness"].default_value = 0.42
    texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(args.asset / "Textures/T_Katana_BC.png"), check_existing=True)
    material.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    sword.data.materials.clear()
    sword.data.materials.append(material)
    if args.pistol_source:
        add_pistol(rig, args.pistol_source)

    track.mute = True
    if args.pistol_source:
        add_pistol_muzzle(rig)
    for bone in rig.pose.bones:
        bone.matrix_basis.identity()
    scene.frame_set(0)
    for obj in scene.objects:
        obj.select_set(obj == rig or obj in rig.children_recursive)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "samurai.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "samurai.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
