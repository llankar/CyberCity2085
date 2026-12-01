"""Run Blender in background with the normalized taxi GLB's optimized.blend open."""

from pathlib import Path
import json
import math
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

input_file = Path(bpy.data.filepath).resolve()
if input_file.drive.upper() != "E:" or input_file.name != "optimized.blend":
    raise ValueError("Open the experimental taxi's optimized.blend on E:")
rotor_regions = [(-.283, .300, .096), (.283, .300, .096), (-.246, -.338, .088), (.245, -.338, .088)]
if "--" in sys.argv:
    args = sys.argv[sys.argv.index("--") + 1:]
    if len(args) != 1:
        raise ValueError("Pass one JSON file with [x, y, radius] or [x, y, radius, min_z, max_z] regions")
    rotor_regions = json.loads(Path(args[0]).read_text(encoding="utf-8"))
    if not rotor_regions or any(
        len(region) not in (3, 5) or not all(math.isfinite(value) for value in region)
        or region[2] <= 0 or (len(region) == 5 and region[3] >= region[4])
        for region in rotor_regions
    ):
        raise ValueError("Each rotor region needs a finite center and positive radius")
scene=bpy.context.scene
body=next(obj for obj in scene.objects if obj.type=="MESH")
body.data.transform(body.matrix_world)
body.parent=None
body.matrix_world=Matrix.Identity(4)
body.name="TaxiHull"
rotors=[]
cuts=set()
source=body.data
for i, region in enumerate(rotor_regions):
    x, y, radius = region[:3]
    low, high = region[3:] if len(region) == 5 else (-math.inf, math.inf)
    center=Vector((x,y,0))
    faces={face.index for face in source.polygons
           if low < face.center.z < high and (face.center.xy-center.xy).length < radius}
    if len(faces) <= 100 or cuts.intersection(faces):
        raise ValueError(f"Rotor region {i+1} is empty, too small or overlaps another")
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
print("Rotor mesh exports", [len(r.data.polygons) for r in rotors])
