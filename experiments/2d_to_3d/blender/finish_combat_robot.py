"""Finish painted robot armour while retaining its existing mesh, rig and clips."""

import argparse
from pathlib import Path
import sys

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from robot_cannon_recoil import add_cannon_recoil


def finish_material(material, output_dir):
    if not material.use_nodes:
        return False
    nodes = material.node_tree.nodes
    shader = next((node for node in nodes if node.type == "BSDF_PRINCIPLED"), None)
    if shader is None or not shader.inputs["Base Color"].is_linked:
        return False
    source = shader.inputs["Base Color"].links[0].from_node
    if source.type != "TEX_IMAGE" or source.image is None:
        return False

    image = source.image
    pixels = np.empty(len(image.pixels), dtype=np.float32)
    image.pixels.foreach_get(pixels)
    rgba = pixels.reshape(-1, 4)
    red, green, blue = rgba[:, :3].T
    # Extract the existing warm sensor markings, keeping painted plates dark.
    mask = np.clip((red - 0.18) * 5, 0, 1)
    mask *= np.clip((red - 1.8 * np.maximum(green, blue)) * 6, 0, 1)
    emission = rgba.copy()
    emission[:, :3] *= mask[:, None]
    emission[:, 3] = 1
    texture = bpy.data.images.new(f"{material.name} sensor mask", *image.size, alpha=True)
    texture.pixels.foreach_set(emission.ravel())
    texture.filepath_raw = str(output_dir / f"{texture.name}.png")
    texture.file_format = "PNG"
    texture.save()
    texture.pack()
    node = nodes.new("ShaderNodeTexImage")
    node.image = texture
    material.node_tree.links.new(node.outputs["Color"], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 1.55
    # Painted armour needs diffuse response in shadow. The joint housings keep
    # their separate metal material.
    shader.inputs["Metallic"].default_value = 0.36
    shader.inputs["Roughness"].default_value = 0.57
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)
    rig = next(obj for obj in bpy.context.scene.objects if obj.type == "ARMATURE")
    materials = {material for obj in rig.children_recursive if obj.type == "MESH"
                 for material in obj.data.materials if material is not None}
    if not sum(finish_material(material, args.output) for material in materials):
        raise ValueError("No painted armour material found")
    add_cannon_recoil(rig)
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == rig or obj in rig.children_recursive)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "robot_combat.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "robot_combat.glb"), export_format="GLB",
        use_selection=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
