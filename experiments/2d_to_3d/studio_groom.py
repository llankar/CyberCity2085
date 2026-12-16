"""Short undercut following the evaluated head surface in the rest pose."""
import math
import random

import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from studio_human import grid, position, smooth, tube


def fringe_motion(obj):
    # A small pendulum arc around the temple, only below the hairline.
    # The displacement tapers to zero before the roots and shaved sides.
    obj.shape_key_add(name="Basis")
    key = obj.shape_key_add(name="Sway")
    if obj["motion"] == "Sweep":
        # Both ends of the swept locks lie inside the groom. Flex the
        # exposed arch, keeping the roots and tucked tips still.
        uv = obj.data.uv_layers[0].data
        for loop in obj.data.loops:
            i = loop.vertex_index
            x, z, y = obj.data.vertices[i].co
            t = uv[loop.index].uv.y
            arch = smooth(.08,.43,t)*smooth(.92,.43,t)
            travel = arch*(.0042+.0008*math.sin(82*x+18*z))
            key.data[i].co = (x-travel, z-.32*travel, y+.22*travel)
        return
    if obj["motion"] == "Curl":
        # V is the distance along each lock before glTF flips the axis.
        # Pin the roots and rotate the loose ends about a point above the brow.
        uv = obj.data.uv_layers[0].data
        for loop in obj.data.loops:
            i = loop.vertex_index
            x, z, y = obj.data.vertices[i].co
            angle = .152*smooth(.37,1.,uv[loop.index].uv.y)
            drop = max(0.,1.61-y)
            key.data[i].co.x = x-drop*math.sin(angle)
            key.data[i].co.z = y+drop*(1.-math.cos(angle))
        return
    # The shorter inner fringe clears the cheek on the first beat,
    # followed by the longer, heavier veil on its delayed curve.
    swing = .149 if obj["motion"] == "Fringe" else .127
    for v in key.data:
        x, z, y = v.co*10
        y -= 8.1676
        weight = smooth(7.51,6.16,y)*smooth(.81,1.11,-z)*smooth(-.36,-.59,x)
        if weight:
            length = 7.51-y
            angle = weight*(swing+.024*math.cos(15*z))
            v.co.x -= length*math.sin(angle)*.1
            v.co.z += length*(1-math.cos(angle))*.1
            v.co.y += length*angle*.036


def shade_locks():
    """Measure how much of each lock is sheltered by neighbouring fibres."""
    locks = [o for o in bpy.context.scene.objects if o.name.startswith("Lock")]
    vertices, faces = [], []
    for obj in locks:
        offset = len(vertices)
        vertices.extend(v.co.copy() for v in obj.data.vertices)
        faces.extend(tuple(offset+i for i in p.vertices) for p in obj.data.polygons)
    tree = BVHTree.FromPolygons(vertices,faces)
    for obj in locks:
        mesh = obj.data
        shade = mesh.color_attributes.new(name="Depth",type="FLOAT_COLOR",domain="POINT")
        mesh.color_attributes.active_color = shade
        values = []
        # Cast outwards from opposite pairs of vertices around each strand,
        # then share the average around the ring to avoid specular banding.
        sides = obj["ring_size"]
        for i in range(0,len(mesh.vertices),sides):
            ring = [mesh.vertices[i+j].co for j in range(sides)]
            center = sum(ring,Vector())/sides
            cover = 0
            for p in ring:
                direction = (p-center).normalized()
                distance = tree.ray_cast(p+.00008*direction,direction,.019)[3]
                if distance is not None:
                    cover += 1-distance/.019
            brightness = (1-.76*cover/sides)*(.53+.47*smooth(0,.27,i/len(mesh.vertices)))
            values.extend((brightness,brightness,brightness,1.)*sides)
        shade.data.foreach_set("color",values)


def undercut(tree, palette, *, feather=False, close_sides=False):
    # Follow the sculpt around the temples and occiput. A varying boundary
    # avoids selecting whole polygons along the hairline.
    def scalp(a, t, lift):
        front = math.cos(a)
        bottom = -.13+.57*smooth(.28,.92,front)-.46*smooth(.08,-.83,front)
        bottom += .034*math.sin(5*a)+.014*math.cos(19*a)
        if feather:
            bottom += .019*math.sin(11*a+.6)+.007*math.sin(37*a)+.004*math.cos(69*a)
        h = bottom+(1.569-bottom)*t
        direction = Vector((math.sin(a)*math.cos(h),-front*math.cos(h),math.sin(h)))
        hit = tree.ray_cast(position(0,7.27,.55)+direction*.18,-direction)[0]
        p = hit+direction*lift*.1
        return (p.x*10,p.z*10-8.1676,-p.y*10)


    angles = np.arange(144)*math.tau/144
    crop = grid("Undercut fade",[[scalp(a,t,.008+.055*t) for a in angles]
                     for t in np.linspace(0,1,25)],palette[0],"Head",True)
    for loop in crop.data.loops:
        row, col = divmod(loop.vertex_index, len(angles))
        crop.data.uv_layers[0].data[loop.index].uv = (col/len(angles),row/24)
    for i in range(316):
        a = i*math.tau/316
        start = random.uniform(-.013,.09)
        length = random.uniform(.16,.39)
        # Leave space for the shaved roots above both ears. Preserve the
        # hairline at the forehead and the length of the swept crown.
        blend = smooth(.82,.19,math.cos(a)) if close_sides else 0.
        start += .074*blend
        length *= 1.-.26*blend
        path = [scalp(a+.38*math.sin(a)*t,start+t*length,.012+.023*t)
                for t in np.linspace(0,1,9)]
        tube("Lock",path,random.uniform(.003,.008)*(1.-.56*blend),random.choice(palette[:2]),"Head",True)
    if feather:
        rng = random.Random(603)
        for _ in range(236):
            a = rng.uniform(-.62,1.58)
            start = rng.uniform(-.031,.009)
            if close_sides:
                start += .085*smooth(.82,.19,math.cos(a))
            sweep = rng.uniform(.045,.19)*math.tanh(5*(a-.13))
            height = rng.uniform(.06,.19)
            path = [scalp(a+sweep*t, start+height*t, .006+.019*math.sin(math.pi*t))
                    for t in np.linspace(0,1,9)]
            tube("Lock",path,rng.uniform(.0013,.0032),rng.choice(palette[:3]),"Head",True)
    return scalp
