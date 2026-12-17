"""Non-destructive portrait shaping on the neutral rig, in Blender."""
import math
import sys
from pathlib import Path

import bpy


def ramp(low, high, value):
    u = min(1., max(0., (value-low)/(high-low)))
    return u*u*(3.-2.*u)


def apply_portrait(name):
    if name != "Male43":
        return
    for obj in bpy.context.scene.objects:
        if not (obj.name == name+"Body" or obj.name.startswith(
                ("Globe", "Iris", "Pupil", "Mouth", "Incisors"))):
            continue
        if not obj.data.shape_keys:
            obj.shape_key_add(name="Basis")
        key = obj.shape_key_add(name="PortraitSculpt", from_mix=False)
        for vertex in key.data:
            x, back, up = vertex.co*10
            y, z = up-7.8776, -back
            if y < 5.85 or z < .4:
                continue
            front = ramp(.40,1.08,z)
            lower = ramp(5.85,6.17,y)*ramp(7.18,6.68,y)
            # Match the width across both mandibular angles without
            # stretching the corners of the mouth or the ear roots.
            jaw = ramp(.22,.53,abs(x))*lower
            orbit = ramp(7.01,7.18,y)*ramp(7.70,7.40,y)*ramp(.68,.46,abs(x))
            nose = math.exp(-((y-6.98)/.146)**2)*ramp(1.47,1.64,z)
            vertex.co.x += .1*x*front*(.081*jaw-.057*orbit+.108*nose)
            vertex.co.z += .1*front*(.073*(y-7.284)*ramp(7.28,7.08,y)*ramp(5.85,6.16,y)
                                     -.057*nose)
            vertex.co.y -= .1*front*(.052*nose+.034*jaw)
        key.value = 1.


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--")+1])
    apply_portrait("Male43")
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/"Male43.blend"))
    bpy.ops.export_scene.gltf(filepath=str(folder/"male43_studio.glb"), export_animations=False,
                              export_vertex_color="ACTIVE",export_morph=True,export_skins=True,export_yup=True)
