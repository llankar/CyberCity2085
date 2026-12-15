"""Rest-pose garment detailing. Store short-range occlusion on the clothing."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def reinforce(obj, grid, tube, apply, material, position):
    # Trace the actual outer trousers. Both patches and their stitching
    # inherit the same thigh / shin interpolation as the underlying cloth.
    tree = BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])
    canvas = material("Waxed canvas", (.016,.023,.032))
    cord = material("Gunmetal thread", (.086,.094,.102))
    for sign in (-1,1):
        def front(x,y,lift):
            hit = tree.ray_cast(position(sign*x,y,3),Vector((0,1,0)))[0]
            if hit is None:
                raise ValueError(f"Unfitted leg at {x},{y}")
            return sign*x,y,-hit.y*10+lift
        def inset(u,v):
            y = -4.58+1.58*v+.105*u*u*(1-2*v)
            x = 1.57-.16*(y+3.69)+u*(.42+.062*math.sin(math.pi*v))
            z = .076+.108*(1-u*u)*math.sin(math.pi*v)
            return front(x,y,z)
        rows = [[inset(u,v) for u in np.linspace(-1,1,22)] for v in np.linspace(0,1,35)]
        pad = grid("Knee reinforcement",rows,canvas)
        apply(pad,"SOLIDIFY",thickness=.005,offset=0)
        for i in [1,-2]:
            tube("Knee seam",[r[i] for r in rows],.014,cord,None)
            tube("Knee seam",rows[i],.014,cord,None)
        for i in [8,13,18,23]:
            tube("Knee pleat",rows[i],.032,canvas,None)
        for j in [0,.046]:
            path = []
            for y in np.linspace(-3.17,-.63,43):
                x = 1.55-.145*(y+3.6)+.40+j
                path.append(front(x,y,.056))
            tube("Leg seam",path,.014,cord,None)


def shade_clothing(scene):
    # A short hemisphere visibility bake in metres. Only outer layers
    # receive the data. A low maximum ray distance avoids lighting changes
    # from the arm crossing the body during an animation.
    pieces = [o for o in scene.objects if o.type == "MESH" and
              not o.name.startswith(("Globe","Pupil","Iris","Lock","Incisors","Mouth","Undercut"))
              and not o.name.endswith("Body")]
    points, faces = [], []
    for obj in pieces:
        offset = len(points)
        points.extend(v.co.copy() for v in obj.data.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in obj.data.polygons)
    tree = BVHTree.FromPolygons(points,faces)
    rays = []
    for i in range(12):
        h = math.sqrt((i+.5)/12)
        r = math.sqrt(1-h*h)
        rays.append((r*math.cos(2.4*i),r*math.sin(2.4*i),h))
    for obj in pieces:
        mesh = obj.data
        mesh.update()
        attr = mesh.color_attributes.new(name="Contact",type="FLOAT_COLOR",domain="POINT")
        mesh.color_attributes.active_color = attr
        values = []
        for v in mesh.vertices:
            normal = v.normal
            tangent = normal.orthogonal().normalized()
            cross = normal.cross(tangent)
            origin = v.co+normal*.0012
            shade = 0
            for x,y,z in rays:
                d = tree.ray_cast(origin,tangent*x+cross*y+normal*z,.041)[3]
                if d is not None:
                    shade += (1-d/.041)**.65
            occlusion = 1-.72*shade/len(rays)
            values.extend((occlusion,occlusion,occlusion,1.0))
        attr.data.foreach_set("color",values)
