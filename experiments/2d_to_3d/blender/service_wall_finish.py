"""Project original map artwork onto the exposed modular wall caps."""
import bpy
from mathutils import Matrix, Vector

from create_hardsurface_crate import make_material


def fit_wall_footprint(module, center, size):
    """Fit a modular wall in plan while keeping its existing height."""
    center = Vector(center)
    corners = [module.matrix_world @ Vector(point) for point in module.bound_box]
    extents = [max(point[axis] for point in corners) - min(point[axis] for point in corners)
               for axis in (0, 1)]
    stretch = Matrix.Diagonal((size[0]/extents[0], size[1]/extents[1], 1, 1))
    module.matrix_world = Matrix.Translation(center) @ stretch @ Matrix.Translation(-center) @ module.matrix_world


def wall_cap_material(artwork_path, material_name):
    coping = make_material(material_name, (.08, .10, .12, 1), .35, .75)
    texture = coping.node_tree.nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(artwork_path))
    shader = coping.node_tree.nodes.get("Principled BSDF")
    coping.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
    return coping


def project_service_wall_caps(objects, artwork_path, grid, material_name, *, stagger=True):
    coping = wall_cap_material(artwork_path, material_name)
    for wall in objects:
        if not wall.name.startswith("Wall269 framed panel") or wall.parent is None:
            continue
        if not wall.parent.name.startswith("Occludable_") or "wall" not in wall.parent.name.lower():
            continue
        # Separate coincident surfaces and resolve corners between wall runs.
        transverse = any(side in wall.parent.name for side in ("north", "south"))
        rise = .018 if stagger and transverse else .009
        project_wall_cap(wall, coping, grid, rise=rise)


def project_wall_cap(wall, coping, grid, *, rise, strip_uv=None):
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
            uv.data[index].uv = strip_uv(point) if strip_uv else (point.x / gw + .5, point.y / gh + .5)
    lift = wall.matrix_world.to_3x3().inverted() @ Vector((0, 0, rise))
    for index in crown_vertices:
        mesh.vertices[index].co += lift


def build_survey_barrier(identifier, points, width, frame, artwork, grid, *, bottom=0, top=.48, closed=False):
    centers = [Vector(point) for point in points]
    ends = centers[1:] + centers[:1] if closed else centers[1:]
    directions = [(end-start).normalized() for start, end in zip(centers, ends)]
    normals = [Vector((-edge.y, edge.x)) for edge in directions]
    vertices, faces, tops = [], [], []
    for index, center in enumerate(centers):
        before = normals[index-1] if closed else normals[max(0, index-1)]
        after = normals[min(index, len(normals)-1)]
        miter = (before+after).normalized()
        offset = miter*(width/2/max(.45, miter.dot(after)))
        left, right = center+offset, center-offset
        if closed:
            # A counterclockwise roof outline supplies the outside edge.
            left, right = center+2*offset, center
        vertices.extend(((*left, bottom), (*right, bottom), (*left, top), (*right, top)))
    for a in range(0, len(vertices) if closed else len(vertices)-4, 4):
        b = (a+4) % len(vertices)
        faces.extend(((a,b,b+2,a+2), (a+1,a+3,b+3,b+1), (a,a+1,b+1,b)))
        tops.append(len(faces))
        faces.append((a+2,b+2,b+3,a+3))
    if not closed:
        end = len(vertices)-4
        faces.extend(((0,2,3,1), (end,end+1,end+3,end+2)))
    mesh = bpy.data.meshes.new(identifier)
    mesh.from_pydata(vertices, [], [face[::-1] for face in faces])
    mesh.materials.append(frame)
    mesh.materials.append(artwork)
    uv = mesh.uv_layers.new()
    gw, gh = grid
    mesh.update()
    for face in mesh.polygons:
        if face.index in tops:
            continue
        axis = 0 if abs(face.normal.y) >= abs(face.normal.x) else 1
        for loop in face.loop_indices:
            point = vertices[mesh.loops[loop].vertex_index]
            uv.data[loop].uv = (point[axis]/2, point[2]/2)
    for index in tops:
        face = mesh.polygons[index]
        face.material_index = 1
        for loop in face.loop_indices:
            x, y, _ = vertices[mesh.loops[loop].vertex_index]
            uv.data[loop].uv = (x/gw+.5, y/gh+.5)
    barrier = bpy.data.objects.new(identifier, mesh)
    bpy.context.collection.objects.link(barrier)
    return barrier
