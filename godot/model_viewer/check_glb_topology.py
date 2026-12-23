"""Check reduced GLB topology in Blender after welding coincident UV vertices."""

import argparse
from pathlib import Path
import sys

import bmesh
import bpy


def check(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
    if not meshes:
        raise ValueError(f"No meshes in {path}")
    passed = True
    for obj in meshes:
        data = obj.data
        repaired = data.validate(clean_customdata=False)
        geometry = bmesh.new()
        try:
            geometry.from_mesh(data)
            bmesh.ops.remove_doubles(geometry, verts=list(geometry.verts), dist=1e-6)
            boundary = sum(edge.is_boundary for edge in geometry.edges)
            branches = sum(len(edge.link_faces) > 2 for edge in geometry.edges)
            wire = sum(edge.is_wire for edge in geometry.edges)
            degenerate = sum(face.calc_area() < 1e-12 for face in geometry.faces)
            print(f"{path.name} {obj.name} faces={len(geometry.faces)} repaired={repaired} "
                  f"boundary={boundary} branches={branches} wire={wire} degenerate={degenerate}")
            passed = passed and bool(geometry.faces) and not any(
                (repaired, boundary, branches, wire, degenerate))
        finally:
            geometry.free()
    return passed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("glb", type=Path, nargs="+")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    for path in args.glb:
        if not check(path.resolve()):
            raise RuntimeError(f"Open or invalid topology: {path}")
