"""Fit the existing FireWarden equipment mesh to the Bike Scout's front fairing."""

import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector


def remove_reconstruction_fragment(body):
    edit = bmesh.new()
    edit.from_mesh(body.data)
    # The detached patch sits beyond the outer edge of the rider and bodywork.
    fragment = [vertex for vertex in edit.verts if (body.matrix_world @ vertex.co).x > 0.32]
    fragment_set = set(fragment)
    if not fragment or any(
        vert not in fragment_set
        for vertex in fragment for face in vertex.link_faces for vert in face.verts
    ):
        edit.free()
        raise ValueError("The outlying Bike Scout geometry is not a separate fragment")
    before = len(edit.faces)
    bmesh.ops.delete(edit, geom=fragment, context="VERTS")
    removed = before - len(edit.faces)
    if not 0 < removed < 200:
        edit.free()
        raise ValueError(f"Unexpected number of Bike Scout fragment faces: {removed}")
    edit.to_mesh(body.data)
    edit.free()
    body.data.update()
    print(f"BIKE_SCOUT_FRAGMENT removed_faces={removed}")


def main(bike, donor, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(bike))
    body = bpy.data.objects["BikeScoutMounted"]
    remove_reconstruction_fragment(body)
    with bpy.data.libraries.load(str(donor)) as (_, loaded):
        loaded.objects = ["Pistol", "barrel", "slide", "night sights"]
    bpy.ops.object.select_all(action="DESELECT")
    for obj in loaded.objects:
        bpy.context.collection.objects.link(obj)
        obj.select_set(True)
    bpy.context.view_layer.update()
    weapon, barrel, *_ = loaded.objects
    corners = [barrel.matrix_world @ Vector(corner) for corner in barrel.bound_box]
    muzzle = sum(corners, Vector()) / len(corners)
    muzzle.y = min(corner.y for corner in corners)
    bpy.context.view_layer.objects.active = weapon
    bpy.ops.object.join()
    model_transform = weapon.matrix_world.copy()
    # The donor points along -Y, the same forward direction as the front wheel.
    placement = Matrix.Translation(Vector((0.13, -0.19, 0.42))) @ Matrix.Scale(1.7, 4)
    weapon.data.transform(placement @ model_transform)
    atlas_path = donor.parent.parent / "Texture" / "PaletteAtlas.png"
    atlas = bpy.data.images.load(str(atlas_path), check_existing=True)
    atlas.pack()
    for material in weapon.data.materials:
        tree = material.node_tree
        texture = next(node for node in tree.nodes if node.type == "TEX_IMAGE")
        surface = next(node for node in tree.nodes if node.type == "OUTPUT_MATERIAL")
        shader = tree.nodes.new("ShaderNodeBsdfPrincipled")
        shader.inputs["Roughness"].default_value = 0.62
        texture.image = atlas
        tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
        tree.links.new(shader.outputs["BSDF"], surface.inputs["Surface"])
    weapon.name = "BikeScoutFairingWeapon"
    weapon.parent = body
    weapon.matrix_parent_inverse = body.matrix_world.inverted()
    weapon.matrix_basis = Matrix.Identity(4)
    socket = bpy.data.objects.new("WeaponMuzzle", None)
    bpy.context.collection.objects.link(socket)
    socket.parent = weapon
    socket.location = placement @ muzzle

    output.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output / "bike-armed.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output / "bike-armed.glb"), export_format="GLB",
                             export_animation_mode="NLA_TRACKS")


if __name__ == "__main__":
    bike_arg, donor_arg, output_arg = sys.argv[sys.argv.index("--") + 1:]
    main(Path(bike_arg), Path(donor_arg), Path(output_arg))
