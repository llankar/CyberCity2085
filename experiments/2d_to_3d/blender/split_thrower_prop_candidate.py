"""Split a candidate projectile region from the welded Explosive Thrower mesh."""

import json
import sys
from array import array
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector


def keep_faces(obj, selected, keep_selected):
    edit = bmesh.new()
    edit.from_mesh(obj.data)
    edit.faces.index_update()
    bmesh.ops.delete(edit, geom=[
        face for face in edit.faces if (face.index in selected) != keep_selected
    ], context="FACES")
    bmesh.ops.delete(edit, geom=[vert for vert in edit.verts if not vert.link_faces], context="VERTS")
    edit.to_mesh(obj.data)
    # Measure topological openings after removing import seams, without welding the asset.
    bmesh.ops.remove_doubles(edit, verts=list(edit.verts), dist=0.00001)
    boundary_edges = sum(edge.is_boundary for edge in edit.edges)
    edit.free()
    obj.data.update()
    return boundary_edges


def main(source, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    body = bpy.data.objects["geometry_0"]
    if body.type != "MESH" or not any(mod.type == "ARMATURE" for mod in body.modifiers):
        raise ValueError("Expected the skinned Explosive Thrower body")
    image = next(node.image for node in body.active_material.node_tree.nodes
                 if node.type == "TEX_IMAGE" and node.image.colorspace_settings.name == "sRGB")
    width, height = image.size
    pixels = array("f", [0.0]) * len(image.pixels)
    image.pixels.foreach_get(pixels)
    uvs = body.data.uv_layers.active.data
    selected = set()
    for face in body.data.polygons:
        # Source-specific window located from the bright green texture samples.
        center = body.matrix_world @ face.center
        if not (center.x < -0.27 and center.y < -0.10 and center.z > 1.10):
            continue
        uv = sum((uvs[index].uv for index in face.loop_indices), Vector((0, 0))) / len(face.loop_indices)
        pixel = 4 * ((int(uv.y * height) % height) * width + int(uv.x * width) % width)
        red, green, blue = pixels[pixel:pixel + 3]
        green_texture = green > 0.22 and green > red * 1.35 and green > blue * 1.45
        if center.z > 1.247 or green_texture:
            selected.add(face.index)
    total = len(body.data.polygons)
    if not 100 < len(selected) < total // 10:
        raise ValueError(f"Unexpected projectile selection: {len(selected)} / {total}")
    prop = body.copy()
    prop.data = body.data.copy()
    bpy.context.collection.objects.link(prop)
    prop.name = "EquipmentThrown_Bottle"
    body_boundary = keep_faces(body, selected, False)
    prop_boundary = keep_faces(prop, selected, True)
    assert len(body.data.polygons) + len(prop.data.polygons) == total
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "separated.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output / "separated.glb"), export_format="GLB",
                             export_animation_mode="NLA_TRACKS")
    (output / "mesh-split.json").write_text(json.dumps({
        "total_faces": total, "projectile_candidate_faces": len(selected),
        "body_boundary_edges": body_boundary, "prop_boundary_edges": prop_boundary,
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    source_arg, output_arg = sys.argv[sys.argv.index("--") + 1:]
    main(Path(source_arg), Path(output_arg))
