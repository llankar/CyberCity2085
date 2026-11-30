"""Lift jacket shadow detail and recolour existing blue trim on the Holo Hacker."""
import argparse
from pathlib import Path
import sys

import bpy
import numpy as np


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    material = bpy.data.objects["geometry_0"].data.materials[0]
    principled = next(node for node in material.node_tree.nodes if node.type == "BSDF_PRINCIPLED")
    texture = principled.inputs["Base Color"].links[0].from_node
    source = texture.image
    pixels = np.empty(len(source.pixels), dtype=np.float32)
    source.pixels.foreach_get(pixels)
    rgba = pixels.reshape(-1, 4)
    rgb = rgba[:, :3]
    red, green, blue = rgb.T.copy()
    brightest = rgb.max(axis=1)
    dark_fabric = np.clip((0.48 - brightest) / 0.43, 0, 1)
    dark_fabric *= 1 - np.clip((brightest - rgb.min(axis=1)) / 0.25, 0, 1)
    rgb += dark_fabric[:, None] * (0.105, 0.125, 0.15)

    blue_trim = np.clip((blue - np.maximum(red, green) - 0.045) / 0.12, 0, 1)
    blue_trim *= np.clip((blue - 0.15) / 0.27, 0, 1)
    cyan = np.asarray((0.12, 0.71, 0.90))
    rgb[:] = np.clip(rgb * (1 - blue_trim[:, None]) + cyan * blue_trim[:, None], 0, 1)

    albedo = bpy.data.images.new("Holo Hacker combat albedo", *source.size, alpha=True)
    albedo.colorspace_settings.name = source.colorspace_settings.name
    albedo.pixels.foreach_set(pixels)
    albedo.update()
    albedo.filepath_raw = str(args.output / "combat-albedo.png")
    albedo.file_format = "PNG"
    albedo.save()
    albedo.pack()
    texture.image = albedo

    # Confine the glow to the existing blue collar and garment details.
    emission_pixels = np.ones_like(rgba)
    emission_pixels[:, :3] = cyan * blue_trim[:, None]
    emission = bpy.data.images.new("Holo Hacker emissive trim", *source.size)
    emission.pixels.foreach_set(emission_pixels.ravel())
    emission.update()
    emission.filepath_raw = str(args.output / "emissive-trim.png")
    emission.file_format = "PNG"
    emission.save()
    emission.pack()
    emissive_texture = material.node_tree.nodes.new("ShaderNodeTexImage")
    emissive_texture.image = emission
    material.node_tree.links.new(emissive_texture.outputs["Color"], principled.inputs["Emission Color"])
    principled.inputs["Emission Strength"].default_value = 1.5

    rig = bpy.data.objects["HoloHackerRigTrial"]
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == rig or obj in rig.children_recursive)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "human.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "human.glb"), export_format="GLB",
        use_selection=True, export_animations=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True, export_frame_range=False,
    )


if __name__ == "__main__":
    main()
