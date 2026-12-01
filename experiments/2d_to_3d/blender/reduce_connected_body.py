import bpy,bmesh,sys
from pathlib import Path
src,out=map(Path,sys.argv[sys.argv.index("--")+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(src))
body=next(o for o in bpy.context.scene.objects if o.type=="MESH")
mesh=bmesh.new()
mesh.from_mesh(body.data)
seam_vertices = {}
duplicates = {}
for vertex in mesh.verts:
    first = seam_vertices.setdefault(tuple(vertex.co), vertex)
    if first != vertex:
        duplicates[vertex] = first
bmesh.ops.weld_verts(mesh, targetmap=duplicates)
boundary = [edge for edge in mesh.edges if edge.is_boundary]
boundary_faces = {edge.link_faces[0] for edge in boundary}
specks = [face for face in boundary_faces if len(face.edges) == 3 and
          all(edge.is_boundary and edge.calc_length() < 0.005 for edge in face.edges)]
if specks:
    # Remove tiny triangles already disconnected along every edge.
    bmesh.ops.delete(mesh, geom=specks, context="FACES")
    boundary = [edge for edge in mesh.edges if edge.is_boundary]
if len(boundary) == 3 and all(edge.calc_length() < 0.0005 for edge in boundary):
    vertices = {vertex for edge in boundary for vertex in edge.verts}
    if len(vertices) == 3:
        # Collapse an isolated microscopic triangular defect without welding nearby surfaces.
        bmesh.ops.remove_doubles(mesh, verts=list(vertices), dist=0.0005)
assert not any(e.is_boundary for e in mesh.edges)
mesh.to_mesh(body.data)
mesh.free()
bpy.context.view_layer.objects.active=body
body.select_set(True)
decimate=body.modifiers.new("Connected surface reduction","DECIMATE")
decimate.ratio=20000/len(body.data.polygons)
bpy.ops.object.modifier_apply(modifier=decimate.name)
mesh=bmesh.new()
mesh.from_mesh(body.data)
assert all(e.is_manifold for e in mesh.edges)
print("CONTINUOUS_TEXTURED_BODY",len(mesh.faces),len(body.data.uv_layers))
mesh.free()
bpy.ops.file.pack_all()
bpy.ops.export_scene.gltf(filepath=str(out/"rook-continuous-body.glb"),export_format="GLB",export_animations=False)
bpy.ops.wm.save_as_mainfile(filepath=str(out/"rook-continuous-body.blend"))
