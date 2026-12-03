"""Batch rigid map details while keeping their individual cutaway bounds."""

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def main(source: Path, destination: Path, *, multi_material: bool = False,
         static_groups: frozenset[str] = frozenset()) -> None:
    if source.resolve() == destination.resolve():
        raise ValueError("The candidate must use a different path from the source")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    groups = defaultdict(list)
    for obj in bpy.context.scene.objects:
        parent = obj.parent
        if obj.type != "MESH" or parent is None:
            continue
        if not parent.name.startswith("Occludable_") and parent.name not in static_groups:
            continue
        if obj.children or len(obj.data.polygons) > 1024 or not obj.material_slots:
            continue
        if multi_material:
            materials = tuple(slot.material for slot in obj.material_slots)
            if any(material is None or material.surface_render_method == "BLENDED" for material in materials):
                continue
            groups[parent, None].append(obj)
        elif len(obj.material_slots) == 1 and obj.material_slots[0].material is not None:
            groups[parent, obj.material_slots[0].material].append(obj)

    removed = 0
    polygons_before = sum(len(obj.data.polygons) for obj in bpy.context.scene.objects if obj.type == "MESH")
    for (parent, material), objects in groups.items():
        if len(objects) < 2:
            continue
        bpy.ops.object.select_all(action="DESELECT")
        for obj in objects:
            obj.select_set(True)
        active = objects[0]
        original_bounds = []
        for obj in objects if parent.name.startswith("Occludable_") else ():
            corners = [Vector(corner) for corner in obj.bound_box]
            low = Vector(min(c[i] for c in corners) for i in range(3))
            high = Vector(max(c[i] for c in corners) for i in range(3))
            size = high - low
            box = Matrix.Translation((low + high) / 2) @ Matrix.Diagonal((*size, 1.0))
            original_bounds.append(obj.matrix_world @ box)
        # Repeated assemblies can share this mesh across occlusion groups.
        if active.data.users > 1:
            active.data = active.data.copy()
        bpy.context.view_layer.objects.active = active
        bpy.ops.object.join()
        active.name = f"Batch_{parent.name}" if material is None else f"Batch_{parent.name}_{material.name}"
        for bounds in original_bounds:
            marker = bpy.data.objects.new("CutawayBounds_Piece", None)
            bpy.context.collection.objects.link(marker)
            marker.parent = active
            marker.matrix_world = bounds
        removed += len(objects) - 1
    if not removed:
        raise ValueError("No compatible factory details were found")
    polygons_after = sum(len(obj.data.polygons) for obj in bpy.context.scene.objects if obj.type == "MESH")
    if polygons_after != polygons_before:
        raise ValueError(f"Batching changed the polygon count: {polygons_before} -> {polygons_after}")
    destination.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=str(destination), export_format="GLB", export_lights=True)
    print(f"FACTORY_BATCH removed_mesh_nodes={removed}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--multi-material", action="store_true")
    parser.add_argument("--static-group", action="append", default=[], metavar="NAME",
                        help="Also batch direct meshes under this exact non-occluding parent name")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    main(args.source, args.destination, multi_material=args.multi_material,
         static_groups=frozenset(args.static_group))
