"""Repair short non-manifold edges on a reduced single-mesh character GLB."""

import argparse
from pathlib import Path
import sys

import bmesh
import bpy


def repair(source, output, max_length):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if len(meshes) != 1 or meshes[0].parent is not None:
        raise ValueError("Expected one static, unparented mesh")
    mesh = meshes[0].data
    geometry = bmesh.new()
    try:
        geometry.from_mesh(mesh)
        bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=1e-6)
        branches = [edge for edge in geometry.edges if len(edge.link_faces) > 2]
        if not branches or any(edge.calc_length() > max_length for edge in branches):
            raise ValueError("No matching set of short non-manifold edges")
        bmesh.ops.collapse(geometry, edges=branches, uvs=False)
        wire_edges = [edge for edge in geometry.edges if edge.is_wire]
        bmesh.ops.delete(geometry, geom=wire_edges, context="EDGES")
        isolated = [vertex for vertex in geometry.verts if not vertex.link_edges]
        bmesh.ops.delete(geometry, geom=isolated, context="VERTS")
        if (any(len(edge.link_faces) != 2 for edge in geometry.edges)
                or any(face.calc_area() < 1e-12 for face in geometry.faces)
                or not geometry.faces):
            raise ValueError("Short-edge collapse did not produce a closed, non-degenerate mesh")
        geometry.to_mesh(mesh)
    finally:
        geometry.free()
    if mesh.validate(clean_customdata=False) or not mesh.uv_layers:
        raise ValueError("Repaired mesh failed validation or lost its UVs")
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB")
    print(f"SHORT_EDGE_REPAIR_OK faces={len(mesh.polygons)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-length", type=float, default=.0005, help="Length in mesh units")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.source.resolve() == args.output.resolve() or not 0 < args.max_length < float("inf"):
        parser.error("Use a distinct output and a positive, finite edge length")
    repair(args.source.resolve(), args.output.resolve(), args.max_length)
