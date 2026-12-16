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


def leg_finish(actor, material):
    # Continue the palette of the Arcade jacket below the portrait crop.
    drill, facing, trim = {
        "Longshot": ((.046,.043,.063),(.079,.029,.064),(.26,.11,.08)),
        "Rook": ((.022,.038,.041),(.014,.069,.049),(.25,.148,.055)),
        "Oracle": ((.076,.071,.047),(.038,.042,.024),(.46,.238,.035)),
        "Null": ((.014,.018,.031),(.047,.063,.091),(.57,.306,.036)),
    }[actor]
    return (material("Trouser drill", drill), material("Leg facing", facing),
            material("Contrast braid", trim))


def boot_front(actor, sign, side, grid, tube, apply, facing, trim, leather):
    # Keep the entire front above the ankle flex zone. Rook has riding spats.
    shin = "Shin"+side
    width, rise, rake = {"Oracle": (.49,1.63,.18), "Null": (.33,1.37,-.10),
                         "Longshot": (.39,1.08,.055)}[actor]

    def panel(u, v, lift=0):
        y = -6.94+rise*v+.124*u*u*(1-2*v)+rake*u*v
        x = sign*(2.18-.175*(y+6.94)+u*width*(.79+.21*v))
        z = .675+.132*min(1,(y+6.94))-.081*u**4+.059*(1-u*u)+lift
        return x,y,z

    span = np.linspace(-1,1,21)
    rows = [[panel(sign*u,v) for u in span] for v in np.linspace(0,1,24)]
    label = {"Oracle":"Shin plate","Null":"Boot gaiter","Longshot":"Boot tongue"}[actor]
    shell = grid(label+side,rows,leather if actor=="Longshot" else facing,shin)
    apply(shell,"SOLIDIFY",thickness=.009,offset=-1)
    for u in (-.87,.87):
        tube("Boot piping",[panel(u,v,.013) for v in np.linspace(.035,.96,22)],.021,leather,shin)
    if actor == "Longshot":
        for i in range(5):
            for direction in (-1,1):
                tube("Lacing",[panel(.75*u*direction,.15+.165*i+.08*u,.039+.018*direction)
                               for u in span],.021,facing,shin)
    elif actor == "Null":
        tube("Gaiter zip",[panel(.34-.56*v,v,.018) for v in np.linspace(.06,.97,22)],.023,trim,shin)
    else:
        for v in (.73,.82):
            tube("Rank braid",[panel(.79*u,v+.075*abs(u),.015) for u in span],.031,trim,shin)


def front_tailoring(front, sign, actor, grid, tube, apply, canvas, cord, facing, trim):
    """Bias-cut pocket and articulated dart fitted to the dressed leg."""
    slope, rise, lip = {"Longshot": (.39,.13,.115), "Rook": (.56,.10,.095),
                        "Oracle": (.32,.21,.15), "Null": (.65,.16,.085)}[actor]

    def pocket(u,v):
        x = .58 + u*1.04
        y = -.29 - slope*u - .095*math.sin(math.pi*u) + lip*v
        return front(x,y,.036+.031*abs(v)**.6)

    # Stop inside the coloured thigh panel. The braid on Oracle and Null
    # must stay clear of both the dart and the bottom pocket tack.
    stop = {"Rook":1.51, "Longshot":1.42, "Oracle":1.14, "Null":1.31}[actor]
    def dart(u,v):
        x = .825+(stop-.825)*u
        y = -2.27-.24*u+rise*v*(.48+.52*u)
        return front(x,y,.034+.043*math.sin(math.pi*(v+1)*.5))

    for label, fn in [("Slant welt",pocket), ("Flex dart",dart)]:
        rows = [[fn(u,v) for u in np.linspace(0,1,33)[::sign]]
                for v in np.linspace(-1,1,11)]
        panel = grid(label,rows,canvas)
        apply(panel,"SOLIDIFY",thickness=.004,offset=-1)
        for i in (1,-2):
            tube("Welt stitching",rows[i],.011,cord,None)
    for v in (-.39,.39):
        tube("Pocket binding",[pocket(u,v) for u in np.linspace(0,1,32)],.019,facing,None)
    for u in (.04,.96):
        tube("Welt tack",[pocket(u,v) for v in np.linspace(-.88,.88,13)],.016,trim,None)


def reinforce(obj, grid, tube, apply, material, position, actor, facing, trim):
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
        front_tailoring(front,sign,actor,grid,tube,apply,canvas,cord,facing,trim)
        # A shaped outer thigh inset, cut short of the knee flexion zone.
        width, rake = {"Longshot":(.18,.17), "Null":(.25,-.21),
                       "Rook":(.12,.06), "Oracle":(.36,.22)}[actor]
        def thigh(u,v):
            y = -2.91+1.98*v+rake*u+.09*u*u*(1-2*v)
            x = 1.55-.145*(y+3.6)+.35-width*(1-u)*(.68+.32*v)
            return front(x,y,.046+.027*(1-u*u))
        rows = [[thigh(sign*u,v) for u in np.linspace(-1,1,13)] for v in np.linspace(0,1,37)]
        panel = grid("Thigh inset",rows,facing)
        apply(panel,"SOLIDIFY",thickness=.004,offset=-1)
        tube("Inset welt",[row[1 if sign>0 else -2] for row in rows],.013,cord,None)
        if actor in ("Null","Oracle"):
            for row in rows[5:10:4]:
                tube("Inset braid",row[1:-1],.017,trim,None)
        # A cropped quilted pad, an oval patch, a squared apron or a
        # tapered dart. Keep both windings facing out after mirroring.
        height, edge, curve, rake, pleats = {
            "Longshot": (1.22,.39,.09,.07,(5,10,24,29)),
            "Rook": (1.49,.32,.19,0,(9,14,19,24)),
            "Oracle": (1.84,.439,.052,0,(4,8,26,30)),
            "Null": (1.56,.31,.095,-.16,(6,9,12,15)),
        }[actor]
        def inset(u,v):
            y = -3.86+height*(v-.5)+curve*u*u*(1-2*v)+rake*u
            width = edge+(.48-edge)*math.sin(math.pi*v)
            if actor == "Null":
                width *= .72+.28*v
            x = 1.57-.16*(y+3.69)+u*width
            z = .075+(.165 if actor == "Oracle" else .095)*(1-u*u)*math.sin(math.pi*v)
            return front(x,y,z)
        rows = [[inset(sign*u,v) for u in np.linspace(-1,1,22)] for v in np.linspace(0,1,35)]
        pad = grid("Knee reinforcement",rows,facing if actor in ("Rook","Oracle") else canvas)
        apply(pad,"SOLIDIFY",thickness=.005,offset=0)
        for i in [1,-2]:
            tube("Knee seam",[r[i] for r in rows],.014,cord,None)
            tube("Knee seam",rows[i],.014,cord,None)
        for i in pleats:
            tube("Knee pleat",rows[i],.026 if actor == "Null" else .036,
                 facing if actor in ("Null","Longshot") else canvas,None)
        for j in [0,.046]:
            path = []
            for y in np.linspace(-3.17,-.63,43):
                x = 1.55-.145*(y+3.6)+.40+j
                path.append(front(x,y,.056))
            tube("Leg seam",path,.014,cord,None)


def cover_fold(scene):
    """Gather the coat above the raised thighs without lifting the back."""
    pieces = {"Jacket", "Jacket wrap", "Hem", "Lapel", "Welt", "Zip tooth", "Storm zip tape",
              "Jacket quilting", "Wind flap", "Ribbing hem", "Pocket welt",
              "Waist tab", "Tab seam",
              "Rain pocket", "Rain flap pocket", "Rain pocket seam", "Rain pocket lip", "Stud rain pocket",
              "Pocket facing", "Pocket topstitch", "Pocket slider", "Pocket pull", "Pocket tab stitch",
              "Pocket edge", "Side seam", "Yoke", "Armhole binding", "Harness band"}
    for obj in scene.objects:
        if obj.type != "MESH" or obj.name.split(".")[0] not in pieces:
            continue
        offsets = []
        for vertex in obj.data.vertices:
            x, depth, h = vertex.co
            # "Jacket" is also used for sleeves on the long coats.
            if h >= 1.10 or depth >= .045 or abs(x) > .27:
                continue
            # Use the same continuous displacement for the facing, the
            # stitches and the shell. Keep some slack near the centre zip.
            front = min(1., (.045-depth)/.158)
            front *= front*(3-2*front)
            lift = front*(.72+.28*math.sin(min(abs(x)/.12,1.)*math.pi/2)**2)
            t = min(1., (1.10-h)/.30)
            lift *= t*t*(3-2*t)
            roll = .024+.012*math.sin(48*(h-.82)+12*abs(x))
            offsets.append((vertex.index, Vector((0,-roll,.116))*lift))
        if offsets:
            obj.shape_key_add(name="Basis")
            fold = obj.shape_key_add(name="CoverFold")
            for index, offset in offsets:
                fold.data[index].co += offset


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
