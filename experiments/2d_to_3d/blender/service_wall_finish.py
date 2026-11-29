"""Project original map artwork onto the exposed modular wall caps."""
import bpy
from mathutils import Vector

from create_hardsurface_crate import make_material


def wall_cap_material(artwork_path, material_name):
    coping = make_material(material_name, (.08, .10, .12, 1), .35, .75)
    texture = coping.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(artwork_path))
    shader = coping.node_tree.nodes.get("Principled BSDF")
    coping.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    return coping


def project_service_wall_caps(objects, artwork_path, grid, material_name):
    coping = wall_cap_material(artwork_path, material_name)
    for wall in objects:
        if not wall.name.startswith("Wall269 framed panel") or wall.parent is None:
            continue
        if not wall.parent.name.startswith("Occludable_") or "wall" not in wall.parent.name.lower():
            continue
        # Separate coincident surfaces and resolve corners between wall runs.
        rise = .018 if any(side in wall.parent.name for side in ("north", "south")) else .009
        project_wall_cap(wall, coping, grid, rise=rise)


def project_wall_cap(wall, coping, grid, *, rise):
    gw, gh = grid
    if wall.data.users > 1:
        wall.data = wall.data.copy()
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
    lift = wall.matrix_world.to_3x3().inverted() @ Vector((0, 0, rise))
    for index in crown_vertices:
        mesh.vertices[index].co += lift
