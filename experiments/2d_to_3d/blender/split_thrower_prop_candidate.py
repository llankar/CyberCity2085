"""Split a candidate projectile region from the welded Explosive Thrower mesh."""

import json
import sys
from array import array
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector


RELEASE_SECONDS = 0.39


def fit_release_socket(rig, projectile):
    scene = bpy.context.scene
    tracks = rig.animation_data.nla_tracks
    shoot = tracks["Shoot"]
    mutes = [track.mute for track in tracks]
    original_frame = scene.frame_current + scene.frame_subframe
    for track in tracks:
        track.mute = track != shoot
    frame = shoot.strips[0].frame_start + RELEASE_SECONDS * scene.render.fps / scene.render.fps_base
    scene.frame_set(int(frame), subframe=frame % 1)

    evaluated = projectile.evaluated_get(bpy.context.evaluated_depsgraph_get())
    corners = [Vector(corner) for corner in evaluated.bound_box]
    center_local = sum(corners, Vector()) / len(corners)
    center = rig.matrix_world.inverted() @ (evaluated.matrix_world @ center_local)
    hand = rig.pose.bones["hand_r"]
    rest_point = hand.bone.matrix_local @ (hand.matrix.inverted() @ center)
    old_error = (rig.pose.bones["WeaponMuzzle"].head - center).length

    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    socket = rig.data.edit_bones.new("ThrowReleaseSocket")
    socket.head = rest_point
    socket.tail = rest_point + Vector((0, 0, 0.02))
    socket.parent = rig.data.edit_bones["hand_r"]
    socket.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    scene.frame_set(int(frame), subframe=frame % 1)
    error = (rig.pose.bones["ThrowReleaseSocket"].head - center).length
    if error > 0.001:
        raise ValueError(f"Release socket misses the posed projectile by {error:.6f}")
    for track, mute in zip(tracks, mutes):
        track.mute = mute
    scene.frame_set(int(original_frame), subframe=original_frame % 1)
    return old_error, error


def near_grip(point):
    return point.x < -0.27 and point.y < -0.10 and point.z > 1.10


def keep_faces(obj, selected, keep_selected, cap_material):
    edit = bmesh.new()
    edit.from_mesh(obj.data)
    edit.faces.index_update()
    bmesh.ops.delete(edit, geom=[
        face for face in edit.faces if (face.index in selected) != keep_selected
    ], context="FACES")
    bmesh.ops.delete(edit, geom=[vert for vert in edit.verts if not vert.link_faces], context="VERTS")
    # Work on a temporary welded mesh to recover the edge loops without altering UV seams.
    preserved = edit.copy()
    bmesh.ops.remove_doubles(edit, verts=list(edit.verts), dist=0.00001)
    def at_seam(vert):
        point = obj.matrix_world @ vert.co
        return point.x < -0.22 and point.y < -0.05 and point.z > 1.02

    boundary_edges = [edge for edge in edit.edges if edge.is_boundary and
                      all(at_seam(vert) for vert in edge.verts)]
    caps = bmesh.ops.holes_fill(edit, edges=boundary_edges, sides=0)["faces"]
    source_weights = edit.verts.layers.deform.active
    cap_weights = preserved.verts.layers.deform.verify()
    copied = {}
    for face in caps:
        for vert in face.verts:
            if vert not in copied:
                copied[vert] = preserved.verts.new(vert.co)
                for group, weight in vert[source_weights].items():
                    copied[vert][cap_weights][group] = weight
        cap = preserved.faces.new([copied[vert] for vert in face.verts])
        cap.material_index = cap_material
    preserved.normal_update()
    preserved.to_mesh(obj.data)
    preserved.free()
    edit.free()
    obj.data.update()
    return len(caps)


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
        if not near_grip(center):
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
    glove = bpy.data.materials.new("Thrower glove interior")
    glove.diffuse_color = (0.024, 0.020, 0.013, 1)
    bottle = bpy.data.materials.new("Thrower bottle base")
    bottle.diffuse_color = (0.13, 0.19, 0.015, 1)
    body.data.materials.append(glove)
    prop.data.materials.append(bottle)
    body_caps = keep_faces(body, selected, False, len(body.data.materials) - 1)
    prop_caps = keep_faces(prop, selected, True, len(prop.data.materials) - 1)
    assert len(body.data.polygons) + len(prop.data.polygons) == total + body_caps + prop_caps
    rig = next(mod.object for mod in body.modifiers if mod.type == "ARMATURE")
    original_error, release_error = fit_release_socket(rig, prop)
    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "separated.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output / "separated.glb"), export_format="GLB",
                             export_animation_mode="NLA_TRACKS")
    (output / "mesh-split.json").write_text(json.dumps({
        "total_faces": total, "projectile_candidate_faces": len(selected),
        "body_cap_faces": body_caps, "prop_cap_faces": prop_caps,
        "old_socket_error": original_error, "release_socket_error": release_error,
    }, indent=2), encoding="utf-8")


if __name__ == "__main__":
    source_arg, output_arg = sys.argv[sys.argv.index("--") + 1:]
    main(Path(source_arg), Path(output_arg))
