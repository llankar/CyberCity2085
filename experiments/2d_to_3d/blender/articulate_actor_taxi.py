"""Run Blender in background with the normalized taxi GLB's optimized.blend open."""

from pathlib import Path
import math
import bpy
import bmesh
from mathutils import Matrix, Vector

input_file = Path(bpy.data.filepath).resolve()
if input_file.drive.upper() != "E:" or input_file.name != "optimized.blend":
    raise ValueError("Open the experimental taxi's optimized.blend on E:")
scene=bpy.context.scene
body=next(obj for obj in scene.objects if obj.type=="MESH")
body.data.transform(body.matrix_world)
body.parent=None
body.matrix_world=Matrix.Identity(4)
body.name="TaxiHull"
rotors=[]
cuts=set()
source=body.data
for i,(x,y,radius) in enumerate([(-.283,.300,.096),(.283,.300,.096),(-.246,-.338,.088),(.245,-.338,.088)]):
    center=Vector((x,y,0))
    faces={face.index for face in source.polygons if (face.center.xy-center.xy).length<radius}
    assert len(faces)>100
    cuts.update(faces)
    mesh=source.copy()
    edit=bmesh.new()
    edit.from_mesh(mesh)
    bmesh.ops.delete(edit, geom=[face for face in edit.faces if face.index not in faces],context="FACES")
    edit.to_mesh(mesh)
    edit.free()
    mesh.transform(Matrix.Translation(-center))
    rotor=bpy.data.objects.new(f"TaxiRotor_{i+1}",mesh)
    bpy.context.collection.objects.link(rotor)
    rotor.location=center
    for frame,angle in [(1,0),(16,math.tau)]:
        rotor.rotation_euler.z=angle*(-1 if i%2 else 1)
        rotor.keyframe_insert(data_path="rotation_euler",frame=frame)
    action=rotor.animation_data.action
    for curve in action.fcurves:
        for point in curve.keyframe_points:
            point.interpolation="LINEAR"
    track=rotor.animation_data.nla_tracks.new()
    track.name='Rotor_Spin'
    track.strips.new('Rotor_Spin',1,action)
    rotor.animation_data.action=None
    rotors.append(rotor)
edit=bmesh.new()
edit.from_mesh(source)
bmesh.ops.delete(edit, geom=[face for face in edit.faces if face.index in cuts],context="FACES")
edit.to_mesh(source)
edit.free()
scene.render.fps=30
scene.frame_start=1
scene.frame_end=16
scene.frame_set(1)
out=Path(bpy.data.filepath).parent/"articulated"
out.mkdir(exist_ok=True)
for obj in scene.objects:
    obj.select_set(obj==body or obj in rotors)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(out/"taxi.blend"))
bpy.ops.export_scene.gltf(filepath=str(out/"taxi.glb"),export_format="GLB",use_selection=True,export_animations=True,export_animation_mode="NLA_TRACKS",export_force_sampling=True)
print("Four rotor mesh exports", [len(r.data.polygons) for r in rotors])
