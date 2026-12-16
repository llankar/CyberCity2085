"""Rest-pose garment detailing. Store short-range occlusion on the clothing."""
import math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


def trouser_grain(obj):
    """Unroll each leg around the bind-pose centreline, cutting at the inseam."""
    data = obj.data
    layer = data.uv_layers.active.data
    for face in data.polygons:
        sign = 1 if face.center.x > 0 else -1
        angles = []
        for i in face.loop_indices:
            x, depth, h = data.vertices[data.loops[i].vertex_index].co
            # The knee is forward of the ankle and hip in the relaxed stance.
            centre = .158 - .164*(h-.44776)
            forward = .032*max(0., 1-abs(h-.44776)/.40)
            a = math.atan2(-depth-forward, sign*x-centre)
            angles.append((i, a, h))
        # Unwrap the handful of triangles spanning the angular discontinuity.
        origin = angles[0][1]
        for i, a, h in angles:
            angle = origin + math.remainder(a-origin, math.tau)
            layer[i].uv = (.083*angle + .21*sign, h)


def thigh_pocket(tree, grid, tube, apply, material, position, actor):
    """Fit the field pocket to the outer right thigh, clear of the hip bend."""
    flap_color = {"Rook": (.012,.054,.041), "Longshot": (.052,.026,.067),
                  "Null": (.023,.028,.043), "Oracle": (.071,.071,.036)}
    fabric = material("Pocket drill", (.024,.03,.044))
    trim = material("Pocket facing", flap_color[actor])
    thread = material("Saddle thread", (.13,.128,.116))

    def surface(u, v, lift=0):
        y = -2.72 + 1.53*v + .11*u**4*(1-2*v) - .08*u
        z = .17 - .11*v + .56*u
        hit = tree.ray_cast(position(-4,y,z), Vector((1,0,0)))[0]
        if hit is None or hit.x > -.12:
            raise ValueError(f"Unfitted pocket at {y},{z}")
        belly = (1-u**4)*math.sin(math.pi*v)
        fold = .023*math.sin(11*v+3*u+.8*math.sin(6*u))
        return hit.x*10 - .038 - belly*(.094+fold) - lift, y, z

    def flap(u, v, lift=0):
        return surface(u, .7 + .32*v + .088*u*u*(1-v), .058+lift+.025*(1-v))

    for label, fn, dye in [("Field pocket",surface,fabric), ("Pocket flap",flap,trim)]:
        rows = [[fn(u,v) for u in np.linspace(-1,1,25)] for v in np.linspace(0,1,21)]
        panel = grid(label,rows,dye)
        layer = panel.data.uv_layers.active.data
        for loop in panel.data.loops:
            p = panel.data.vertices[loop.vertex_index].co
            layer[loop.index].uv = (-p.y,p.z)
        apply(panel,"SOLIDIFY",thickness=.005,offset=-1)
        for u in (-.91,.91):
            tube("Field welt",[fn(u,v,.009) for v in np.linspace(.055,.945,25)],.012,thread,None)
        tube("Field welt",[fn(u,.07,.009) for u in np.linspace(-.92,.92,32)],.012,thread,None)
    tab = grid("Pocket tab",[[flap(u,v,.036) for u in np.linspace(-.16,.16,7)]
                             for v in np.linspace(-.29,.87,17)],fabric)
    apply(tab,"SOLIDIFY",thickness=.004,offset=-1)
    for v in (.54,.69):
        tube("Pocket tack",[flap(u,v,.043) for u in np.linspace(-.14,.14,9)],.012,thread,None)


def reinforce(obj, grid, tube, apply, material, position, actor):
    # Trace the actual outer trousers. Both patches and their stitching
    # inherit the same thigh / shin interpolation as the underlying cloth.
    tree = BVHTree.FromPolygons([v.co for v in obj.data.vertices],
                                [p.vertices[:] for p in obj.data.polygons])
    thigh_pocket(tree,grid,tube,apply,material,position,actor)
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
