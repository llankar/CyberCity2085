"""Fit the crew neck and sleeves to the actor's own skinned surface."""
import math

import bmesh
import bpy


def fit_base_layer(body, actor, material, smooth):
    source = body.data
    source.update()
    full = actor == "Longshot"

    def covered(p):
        x, depth, h = p
        x = abs(x)
        if h > 1.445:
            return False
        if full and x > .225:
            # End inside the projecting wrist binding, before the glove.
            return .506*(x-.412)-.455*(h-1.07676)+.731*(-depth-.156) < -.022
        return h > 1.143 and (full or x < .215)

    keep = {v.index for v in source.vertices if covered(v.co)}
    faces = [tuple(f.vertices) for f in source.polygons if keep.issuperset(f.vertices)]
    ids = sorted({i for face in faces for i in face})
    remap = {i:j for j,i in enumerate(ids)}
    data = bpy.data.meshes.new("Base layer")
    obj = bpy.data.objects.new(data.name,data)
    bpy.context.collection.objects.link(obj)
    obj.parent = body.parent
    obj.modifiers.new("Skin","ARMATURE").object = body.parent
    data.materials.append(material)
    data.from_pydata([source.vertices[i].co[:] for i in ids],[],
                     [[remap[i] for i in face] for face in faces])
    groups = [obj.vertex_groups.new(name=g.name) for g in body.vertex_groups]
    for j,i in enumerate(ids):
        for g in source.vertices[i].groups:
            groups[g.group].add([j],g.weight,'REPLACE')

    # Cut a shallow scoop in front, above the clavicle. Interpolate the
    # skin weights at the cut and turn the edge up into a ribbed binding.
    def neckline(x, depth):
        return 1.377+.052*smooth(.0,.109,abs(x))-.021*smooth(.01,.078,-depth)

    bm = bmesh.new()
    bm.from_mesh(data)
    for v in bm.verts:
        v.co.z -= neckline(v.co.x,v.co.y)
    bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),
                           plane_co=(0,0,0),plane_no=(0,0,1),clear_outer=True,dist=1e-6)
    for v in bm.verts:
        v.co.z += neckline(v.co.x,v.co.y)
    bm.normal_update()
    uv = bm.loops.layers.uv.new("Tailoring")
    extra = bm.loops.layers.uv.new("Depth and neck")
    offsets = []
    for v in bm.verts:
        x,d,h = v.co
        drop = neckline(x,d)-h
        # A few millimetres of ease over the shoulder, then folds on
        # either side of the bent elbow. Leave room inside the cuff.
        arm = smooth(.16,.27,abs(x)) if full else 0
        along = .59*(abs(x)-.313)-.69*(h-1.16576)+.41*(-d-.013)
        stress = math.exp(-((along+.004)/.054)**2)
        fold = stress*(.0028*math.sin(239*along+44*d)+.0013*math.sin(126*along-37*d))
        lift = .0024+arm*(.0033+fold)*smooth(.132,.076,along)
        lift += .0022*math.exp(-((drop-.004)/.005)**2)
        offsets.append((v,v.normal.copy()*lift))
        for loop in v.link_loops:
            loop[uv].uv = (x,h)
            loop[extra].uv = (-d,1-drop)
    for v,offset in offsets:
        v.co += offset
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(data)
    bm.free()
    data.update()
    return obj
