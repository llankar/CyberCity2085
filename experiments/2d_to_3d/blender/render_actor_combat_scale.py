"""Render representative NLA poses under a neutral isometric camera."""
import argparse
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    args.output.mkdir(parents=True, exist_ok=True)

    scene = bpy.context.scene
    rig = next(
        obj for obj in scene.objects
        if obj.type == "ARMATURE" and obj.animation_data
        and "Idle" in obj.animation_data.nla_tracks and "Walk" in obj.animation_data.nla_tracks
    )
    tracks = rig.animation_data.nla_tracks
    actions = tuple(action for action in (
        "Idle", "Walk", "Shoot", "Melee", "PsiCast", "MedicalAidPrototype", "Hit", "CoverStudy", "Death",
    ) if action in tracks)
    for track in tracks:
        track.mute = True

    bounds = [
        obj.matrix_world @ Vector(corner)
        for obj in rig.children_recursive if obj.type == "MESH"
        for corner in obj.bound_box
    ]
    low = Vector(tuple(min(point[i] for point in bounds) for i in range(3)))
    high = Vector(tuple(max(point[i] for point in bounds) for i in range(3)))
    target = (low + high) * 0.5
    bpy.ops.object.camera_add(location=(3, -4, 4.6))
    camera = bpy.context.object
    camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
    camera.data.type = "ORTHO"
    review_scale = max(2.4, max(high - low) * 1.4)
    has_melee_prop = any(obj.name.startswith("EquipmentMelee_") for obj in rig.children)
    scene.camera = camera

    for location, energy, size in (((2, -4, 5), 900, 4), ((-4, -1, 3), 600, 3), ((1, 3, 4), 800, 3)):
        bpy.ops.object.light_add(type="AREA", location=location)
        light = bpy.context.object
        light.data.energy = energy
        light.data.size = size
        light.rotation_euler = (target - light.location).to_track_quat("-Z", "Y").to_euler()

    scene.render.engine = "CYCLES"
    scene.cycles.samples = 12
    scene.cycles.use_denoising = True
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    for action in actions:
        camera.data.ortho_scale = review_scale * (1.3 if has_melee_prop and action == "Melee" else 1.0)
        for equipment in rig.children:
            if equipment.name.startswith("EquipmentDrawn_"):
                equipment.hide_render = action != "Shoot"
            elif equipment.name.startswith("EquipmentHolstered_"):
                equipment.hide_render = action == "Shoot"
            elif equipment.name.startswith("EquipmentMelee_"):
                equipment.hide_render = action != "Melee"
        track = tracks[action]
        strip = track.strips[0]
        # Evaluate the same action slot as the GLB exporter, even when the NLA
        # tracks are saved muted or have zero influence.
        # Sparse clips only address selected bones. Clear the previous pose
        # before assigning a clip so the last sampled stride cannot leak in.
        rig.animation_data.action = None
        for bone in rig.pose.bones:
            bone.matrix_basis.identity()
        rig.animation_data.action = strip.action
        rig.animation_data.action_slot = strip.action_slot
        start, end = strip.action_frame_start, strip.action_frame_end
        scene.frame_set(round((start + end) / 2))
        for resolution in (384, 96):
            scene.render.resolution_x = scene.render.resolution_y = resolution
            scene.render.resolution_percentage = 100
            scene.render.filepath = str(args.output / f"{action}-{resolution}.png")
            bpy.ops.render.render(write_still=True)
        if action in ("Walk", "PsiCast"):
            camera.location.x *= -1
            camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
            for percent in (25, 75):
                frame = start + (end - start) * percent / 100
                scene.frame_set(round(frame))
                scene.render.filepath = str(args.output / f"{action}-phase{percent}-96.png")
                bpy.ops.render.render(write_still=True)
            camera.location.x *= -1
            camera.rotation_euler = (target - camera.location).to_track_quat("-Z", "Y").to_euler()
        rig.animation_data.action = None


if __name__ == "__main__":
    main()
