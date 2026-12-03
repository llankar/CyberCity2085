"""Render transparent unit art from the six production Novatek models."""

import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def aim(obj, target):
    obj.rotation_euler = (target - obj.location).to_track_quat("-Z", "Y").to_euler()


def render(source, output):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    scene = bpy.context.scene
    for rig in [obj for obj in scene.objects if obj.type == "ARMATURE" and obj.animation_data]:
        for track in rig.animation_data.nla_tracks:
            track.mute = track.name != "Idle"
    scene.frame_set(1)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    meshes = [obj.evaluated_get(depsgraph) for obj in scene.objects if obj.type == "MESH"]
    points = []
    for obj in meshes:
        posed_mesh = obj.to_mesh()
        points.extend(obj.matrix_world @ vertex.co for vertex in posed_mesh.vertices)
        obj.to_mesh_clear()
    low = Vector(min(point[i] for point in points) for i in range(3))
    high = Vector(max(point[i] for point in points) for i in range(3))
    target = (low + high) / 2
    bpy.ops.object.camera_add(location=target + Vector((2.8, -5, 2.4)))
    camera = bpy.context.object
    aim(camera, target)
    camera.data.type = "ORTHO"
    bpy.context.view_layer.update()
    inverse = camera.matrix_world.inverted()
    projected = [inverse @ point for point in points]
    bottom, top = min(p.y for p in projected), max(p.y for p in projected)
    height, center_y = top - bottom, (bottom + top) / 2
    camera.data.ortho_scale = max(2.4, max(high - low) * 1.4)
    scene.camera = camera
    for offset, energy, size in [
        ((2, -3, 4), 390, 4), ((-3, -2, 2), 230, 3), ((1, 3, 3), 480, 3),
    ]:
        bpy.ops.object.light_add(type="AREA", location=target + Vector(offset))
        light = bpy.context.object
        light.data.energy = energy
        light.data.size = size
        aim(light, target)
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.resolution_x = 768
    scene.render.resolution_y = 1024
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.filepath = str(output)
    bpy.ops.render.render(write_still=True)
    shoulders = [p for p in projected if p.y > top - height * .30]
    head_x = (min(p.x for p in shoulders) + max(p.x for p in shoulders)) / 2
    camera.location += camera.matrix_world.to_3x3() @ Vector((head_x, center_y + height * .36, 0))
    camera.data.ortho_scale = height * .36
    scene.render.resolution_x = scene.render.resolution_y = 256
    scene.render.filepath = str(output.with_name(source.stem + "_portrait.png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Render to E:")
    args.output.mkdir(parents=True, exist_ok=True)
    for source in sorted(args.models.glob("enemy_novatek_hybrid_*.glb")):
        render(source, args.output / f"{source.stem}_512.png")
