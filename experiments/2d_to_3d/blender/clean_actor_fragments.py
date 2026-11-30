"""Remove measured small disconnected artifacts from a prepaint actor copy."""
import argparse
from pathlib import Path
import sys
import bpy
import bmesh

parser = argparse.ArgumentParser()
parser.add_argument("--max-fragment-vertices", type=int, required=True)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
source = Path(bpy.data.filepath).resolve()
if source.drive.upper() != "E:" or source.parent.name != "prepaint":
    parser.error("Open a prepaint Blender source on E:")
if args.max_fragment_vertices < 1:
    parser.error("The fragment threshold must be positive")
scene=bpy.context.scene
meshes = [obj for obj in scene.objects if obj.type == "MESH"]
if len(meshes) != 1:
    raise ValueError("This cleanup expects one generated mesh")
obj = meshes[0]
bm=bmesh.new()
bm.from_mesh(obj.data)
bmesh.ops.remove_doubles(bm, verts=list(bm.verts), dist=0.000001)
unseen=set(bm.verts)
fragments=[]
while unseen:
    first=unseen.pop()
    component=[first]
    for vertex in component:
        for edge in vertex.link_edges:
            neighbor=edge.other_vert(vertex)
            if neighbor in unseen:
                unseen.remove(neighbor)
                component.append(neighbor)
    fragments.append(component)
sizes=sorted(map(len,fragments),reverse=True)
print("Connected component sizes",sizes[:15])
if not sizes or sizes[0] <= args.max_fragment_vertices:
    raise ValueError("The threshold would remove the main shell")
removed=[v for component in fragments if len(component)<=args.max_fragment_vertices for v in component]
print("Removed vertices",len(removed))
if not removed:
    raise ValueError("No disconnected fragments meet the threshold")
bmesh.ops.delete(bm,geom=removed,context="VERTS")
bm.to_mesh(obj.data)
bm.free()
output=source.parent/"cleanup_review"
output.mkdir(exist_ok=True)
for other in scene.objects:
    other.select_set(other==obj or other==obj.parent)
bpy.ops.wm.save_as_mainfile(filepath=str(output/"clean.blend"))
bpy.ops.export_scene.gltf(filepath=str(output/"clean.glb"),export_format="GLB",use_selection=True)
