"""Transfer an existing rig to a closed, UV-matched replacement body."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("active", type=Path)
    parser.add_argument("body", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--height", type=float, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.height <= 0 or args.output.drive.upper() != "E:":
        parser.error("Use a positive bind height and an output directory on E:")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.active))
    old = bpy.context.scene.objects["geometry_0"]
    rig = old.find_armature()
    existing = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=str(args.body))
    imported = set(bpy.context.scene.objects) - existing
    body, = [obj for obj in imported if obj.type == "MESH"]
    points = [body.matrix_world @ vertex.co for vertex in body.data.vertices]
    low = Vector(map(min, zip(*points)))
    high = Vector(map(max, zip(*points)))
    center = Vector(((low.x + high.x) / 2, (low.y + high.y) / 2, low.z))
    scale = args.height / (high.z - low.z)
    for vertex, point in zip(body.data.vertices, points):
        vertex.co = (point - center) * scale

    body.parent = old.parent
    body.matrix_parent_inverse = old.matrix_parent_inverse.copy()
    body.matrix_basis = old.matrix_basis.copy()
    for group in old.vertex_groups:
        body.vertex_groups.new(name=group.name)
    bpy.context.view_layer.objects.active = body
    body.select_set(True)
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    transfer = body.modifiers.new("Rest-space skin weights", "DATA_TRANSFER")
    transfer.object = old
    transfer.use_vert_data = True
    transfer.data_types_verts = {"VGROUP_WEIGHTS"}
    transfer.vert_mapping = "POLYINTERP_NEAREST"
    bpy.ops.object.modifier_apply(modifier=transfer.name)
    if any(sum(group.weight for group in vertex.groups) < .95 for vertex in body.data.vertices):
        raise ValueError("Replacement contains vertices without sufficient skin weights")

    rig.data.pose_position = "POSE"
    body.modifiers.new("Current skeleton", "ARMATURE").object = rig
    body.data.materials.clear()
    body.data.materials.append(old.data.materials[0])
    bpy.data.objects.remove(old, do_unlink=True)
    body.name = "geometry_0"
    for obj in imported - {body}:
        bpy.data.objects.remove(obj, do_unlink=True)
    args.output.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(args.output / "continuous-rig.blend"))
    bpy.ops.export_scene.gltf(filepath=str(args.output / "transfer.glb"), export_format="GLB",
                              export_animation_mode="NLA_TRACKS", export_force_sampling=True)
    print("CONNECTED_BODY_SKINNED", len(body.data.polygons))


if __name__ == "__main__":
    main()
