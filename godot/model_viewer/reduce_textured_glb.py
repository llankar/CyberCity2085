"""Weld coincident vertices before reducing a textured Tripo mesh in Blender."""

import argparse
from pathlib import Path
import sys

import bmesh
import bpy


def triangle_count(mesh):
    mesh.calc_loop_triangles()
    return len(mesh.loop_triangles)


def reduce(source, output, target_triangles):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(meshes) != 1 or not meshes[0].data.uv_layers:
        raise ValueError("Expected one UV-mapped mesh")
    obj = meshes[0]
    original_triangles = triangle_count(obj.data)
    materials = tuple(obj.data.materials)
    if not any(material and material.use_nodes and
               any(node.type == "TEX_IMAGE" for node in material.node_tree.nodes)
               for material in materials):
        raise ValueError("Expected an image-textured material")

    geometry = bmesh.new()
    try:
        geometry.from_mesh(obj.data)
        original_vertices = len(geometry.verts)
        bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=1e-6)
        print(f"Welded {original_vertices - len(geometry.verts)} coincident vertices", flush=True)
        geometry.to_mesh(obj.data)
    finally:
        geometry.free()
    obj.data.validate(clean_customdata=False)
    welded_triangles = triangle_count(obj.data)
    if welded_triangles > target_triangles:
        bpy.context.view_layer.objects.active = obj
        modifier = obj.modifiers.new("Reduce welded mesh", "DECIMATE")
        modifier.ratio = target_triangles / welded_triangles
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.validate(clean_customdata=False)
    reduced_triangles = triangle_count(obj.data)
    if (not 0 < reduced_triangles <= target_triangles
            or not obj.data.uv_layers or tuple(obj.data.materials) != materials):
        raise RuntimeError("Reduction lost its triangle budget, UVs or materials")
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB")
    print(f"LOCAL_REDUCTION_OK triangles={original_triangles}->{reduced_triangles}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--triangles", type=int, default=24000)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.source.resolve() == args.output.resolve() or args.triangles < 1:
        parser.error("Use a distinct output and a positive triangle target")
    reduce(args.source.resolve(), args.output.resolve(), args.triangles)
