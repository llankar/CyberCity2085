"""Close compact holes on the skinned body while retaining broad garment seams."""

import argparse
from collections import defaultdict
from pathlib import Path
import sys

import bmesh
import bpy


def boundary_components(geometry):
    adjacency = defaultdict(set)
    for edge in geometry.edges:
        if edge.is_boundary:
            left, right = edge.verts
            adjacency[left].add(right)
            adjacency[right].add(left)
    unseen = set(adjacency)
    while unseen:
        vertices = [unseen.pop()]
        for vertex in vertices:
            neighbors = adjacency[vertex] & unseen
            unseen.difference_update(neighbors)
            vertices.extend(neighbors)
        if all(len(adjacency[vertex]) == 2 for vertex in vertices):
            yield vertices


def close_compact_boundaries(source, output, max_extent):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes = [obj for obj in bpy.context.scene.objects
              if obj.type == "MESH" and any(modifier.type == "ARMATURE" for modifier in obj.modifiers)]
    if not meshes:
        raise ValueError(f"No skinned mesh in {source}")
    body = max(meshes, key=lambda obj: len(obj.data.polygons))
    geometry = bmesh.new()
    try:
        geometry.from_mesh(body.data)
        bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=1e-6)
        original = sum(edge.is_boundary for edge in geometry.edges)
        selected = set()
        for loop in boundary_components(geometry):
            extent = max(max(vertex.co[axis] for vertex in loop) -
                         min(vertex.co[axis] for vertex in loop) for axis in range(3))
            if extent <= max_extent:
                selected.update(loop)
        edges = [edge for edge in geometry.edges
                 if edge.is_boundary and all(vertex in selected for vertex in edge.verts)]
        if not edges:
            raise ValueError(f"No compact closed boundaries in {source}")
        result = bmesh.ops.holes_fill(geometry, edges=edges, sides=0)
        bmesh.ops.face_attribute_fill(geometry, faces=result["faces"], use_normals=True, use_data=True)
        bmesh.ops.triangulate(geometry, faces=[face for face in geometry.faces if len(face.verts) > 3])
        remaining = sum(edge.is_boundary for edge in geometry.edges)
        if remaining >= original:
            raise ValueError(f"Compact closure did not reduce open edges in {source}")
        geometry.to_mesh(body.data)
    finally:
        geometry.free()
    if not body.data.uv_layers or not body.vertex_groups:
        raise ValueError("Body UVs or skin weights are missing")
    bpy.ops.export_scene.gltf(filepath=str(output), export_format="GLB")
    print(f"COMPACT_BOUNDARY_REPAIR {source.name}: {original} -> {remaining} open edges")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--max-extent", type=float, default=.014)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if args.source.resolve() == args.output.resolve() or not 0 < args.max_extent < float("inf"):
        parser.error("Use a distinct output and a positive finite extent")
    close_compact_boundaries(args.source.resolve(), args.output.resolve(), args.max_extent)


if __name__ == "__main__":
    main()
