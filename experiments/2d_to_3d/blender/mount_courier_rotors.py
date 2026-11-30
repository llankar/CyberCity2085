"""Bridge the four fixed ducts to the courier quadcopter fuselage."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    material = bpy.data.materials.new("Courier duct support")
    material.diffuse_color = (0.48, 0.27, 0.035, 1)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = material.diffuse_color
    shader.inputs["Metallic"].default_value = 0.65
    shader.inputs["Roughness"].default_value = 0.48

    rotors = sorted(
        (obj for obj in bpy.context.scene.objects if obj.name.startswith("TaxiRotor_")),
        key=lambda obj: obj.name,
    )
    if len(rotors) != 4:
        raise ValueError("Expected four separated courier rotors")
    supports = []
    for index, rotor in enumerate(rotors, start=1):
        side = 1 if rotor.location.y > 0 else -1
        anchor = Vector((rotor.location.x * 0.78, 0.105 * side, -0.015))
        center = Vector((rotor.location.x, rotor.location.y, -0.015))
        edge = center - (center - anchor).normalized() * 0.112
        beam = edge - anchor
        bpy.ops.mesh.primitive_cube_add(size=1, location=(anchor + edge) / 2)
        support = bpy.context.object
        support.name = f"CourierDuctSupport_{index}"
        support.dimensions = (beam.length, 0.047, 0.035)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        support.rotation_euler = beam.to_track_quat("X", "Z").to_euler()
        support.data.materials.append(material)
        bevel = support.modifiers.new("Rounded mount edges", "BEVEL")
        bevel.width = 0.007
        bevel.segments = 2
        supports.append(support)

    hull = bpy.data.objects["TaxiHull"]
    for obj in bpy.context.scene.objects:
        obj.select_set(obj == hull or obj in rotors or obj in supports)
    bpy.context.scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "quadcopter.blend"))
    bpy.ops.export_scene.gltf(
        filepath=str(args.output / "quadcopter.glb"), export_format="GLB",
        use_selection=True, export_apply=True, export_animation_mode="NLA_TRACKS",
        export_force_sampling=True,
    )


if __name__ == "__main__":
    main()
