"""Detail the existing platform furniture without changing its footprint."""
from pathlib import Path
import json
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from create_hardsurface_crate import box, make_material

phase = Path("E:/CyberCity2085-3d-lab/generated/phase2")
output = phase / "metro293"
output.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(phase / "metro282/environment.blend"))
bpy.context.preferences.filepaths.save_version = 0
trim = make_material("Platform brushed handrail", (.23, .28, .32, 1), .75, .36)
rubber = make_material("Platform rubber", (.016, .022, .027, 1), .05, .82)
amber = make_material("Platform amber label", (.62, .28, .028, 1), .25, .42)

maps = Path(__file__).resolve().parents[3] / "assets/maps"
station = maps / "city_transit_subway_platform"
gw, gh = json.loads(station.with_suffix(".walls.json").read_text())["grid"]
coping = make_material("Original subway wall top artwork", (.08, .10, .12, 1), .35, .75)
texture = coping.node_tree.nodes.new("ShaderNodeTexImage")
texture.image = bpy.data.images.load(str(station.with_suffix(".png")))
shader = coping.node_tree.nodes.get("Principled BSDF")
coping.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])

for wall in bpy.context.scene.objects:
    if not wall.name.startswith("Wall269 framed panel") or wall.parent is None:
        continue
    if not wall.parent.name.startswith("Occludable_") or not wall.parent.name.endswith("_wall"):
        continue
    mesh = wall.data
    top = max((wall.matrix_world @ vertex.co).z for vertex in mesh.vertices)
    uv = mesh.uv_layers.active
    mesh.materials.append(coping)
    crown_vertices = set()
    for face in mesh.polygons:
        points = [wall.matrix_world @ mesh.vertices[mesh.loops[i].vertex_index].co
                  for i in face.loop_indices]
        if face.normal.z < .99 or any(abs(point.z - top) > .001 for point in points):
            continue
        face.material_index = len(mesh.materials) - 1
        crown_vertices.update(face.vertices)
        for index, point in zip(face.loop_indices, points):
            uv.data[index].uv = (point.x / gw + .5, point.y / gh + .5)
    # Keep the cap above coincident inherited surfaces and resolve the
    # intersections between the long walls and the shorter end walls.
    rise = .018 if wall.parent.name in {"Occludable_north_wall", "Occludable_south_wall"} else .009
    lift = wall.matrix_world.to_3x3().inverted() @ Vector((0, 0, rise))
    for index in crown_vertices:
        mesh.vertices[index].co += lift

counts = {"seat": 0, "bin": 0, "column": 0, "terminal": 0}
for obj in list(bpy.data.objects):
    if obj.type != "MESH" or obj.parent is None:
        continue
    x, y, z = obj.location
    w, d, h = obj.dimensions / 2
    def detail(name, position, size, material):
        part = box(name, position, size, material, .009)
        part.parent = obj.parent

    name = obj.name.split(".")[0]
    if name.endswith(" seat") and name.startswith("bench"):
        counts["seat"] += 1
        detail("Seat cushion", (x, y, z+h+.018), (w*.88, d*.83, .022), rubber)
        detail("Seat armrest support", (x+w*.83, y+d*.26, z+h+.12),
               (.023, .025, .12), trim)
        detail("Seat armrest", (x+w*.83, y, z+h+.23), (.036, d*.59, .023), trim)
    elif name.endswith(" structural core") and name.startswith("column"):
        counts["column"] += 1
        for face in (-1, 1):
            front = y + face * (d + .018)
            detail("Column access cover", (x, front, z-.48), (w*.80, .018, .34), trim)
            for index in range(4):
                detail("Column access grille", (x, front+face*.021, z-.61+index*.075),
                       (w*.59, .008, .014), rubber)
            detail("Column service tag", (x, front+face*.02, z+.77),
                   (w*.55, .010, .045), amber)
    elif name.endswith(" plinth") and name.startswith("ticket"):
        counts["terminal"] += 1
        detail("Ticket slot trim", (x, y-d-.052, .71), (w*.64, .022, .052), trim)
        detail("Ticket slot", (x, y-d-.077, .71), (w*.51, .008, .012), rubber)
        detail("Contactless reader", (x+w*.32, y-d-.057, .83), (w*.21, .021, .054), amber)
    elif name.endswith(" service bin"):
        counts["bin"] += 1
        detail("Bin lid", (x, y, z+h+.028), (w*.97, d*.97, .033), trim)
        detail("Bin opening", (x, y, z+h+.064), (w*.59, d*.32, .008), rubber)
        detail("Waste sorting label", (x, y-d-.007, z+h*.48), (w*.31, .009, .063), amber)

assert counts["seat"] == 8 and counts["bin"] == 4 and all(counts.values()), counts
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=str(output / "environment.blend"))
for obj in bpy.context.scene.objects:
    obj.select_set(obj.type == "MESH" or obj.type == "LIGHT" and obj.data.type == "POINT"
                   or obj.name.startswith("Occludable_") or obj.name == "Track263VisualOnly")
bpy.ops.export_scene.gltf(filepath=str(output / "environment.glb"), export_format="GLB",
                          use_selection=True, export_apply=True, export_lights=True)
print("METRO293_EXPORTED", counts)
