"""Fitted garment layers and hair curves shared by Oracle and Null."""
import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import body, position, apply, cloth, grid, material, shell, sphere, steel, tube

yellow = material("Ochre", (.84,.46,.023))
edge = material("Waxed trim", (.012,.017,.023))


def outfit(fabric, height, width, lining):
    shell("Undersuit",lambda x,y,z: y<4.45+.35*min(abs(x),1),cloth,.007)
    shell("Jacket",lambda x,y,z: .16<y<5.53 and (abs(x)>.88 or z<.12),fabric,.013)
    shell("Trousers",lambda x,y,z: y<.7,cloth,.007)
    # Rolled neckline above the undersuit follows the base of the neck.
    tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                                [p.vertices[:] for p in body.data.polygons])
    neck = []
    for t in np.linspace(0,1,36):
        row = []
        for x in np.linspace(-1.39,1.39,70):
            y = 5.13+.34*x*x-2.56*t
            hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
            z = -hit.y*10 if hit else .25
            row.append((x,y,z+.082))
        neck.append(row)
    panel = grid("Neck knit",neck,cloth)
    apply(panel,"SOLIDIFY",thickness=.004)
    tube("Roll",neck[0],.023,edge,None)
    for side in (-1,1):
        collar = []
        for f in np.linspace(0,1,25):
            row = []
            for t in np.linspace(0,1,58):
                a = .60+2.55*t
                crease = .041*math.sin(21*t+5*f)*f
                r = 1.1 + width*f + crease
                row.append((side*r*math.sin(a),4.52+height*f+.46*t-.35*f*math.exp(-13*t)+crease,
                            .22+r*math.cos(a)+.52*(1-.5*f)*math.exp(-6*t)))
            collar.append(row)
        panel = grid("Raised collar",collar,lining,"Chest")
        apply(panel,"SOLIDIFY",thickness=.009)
        tube("Binding",collar[-1],.031,fabric)
        tube("Seam",collar[-3],.008,steel)
        tube("Closure",[r[0] for r in collar],.025,edge)
        # A continuous padded shoulder rolls over the upper arm.
        shoulder = []
        for h in np.linspace(-.75,1.56,26):
            shoulder.append([(side*(1.79+.90*math.cos(h)*math.sin(a)),
                              5.10+.71*math.sin(h)-.26*math.sin(a)*math.cos(h),
                              .17+1.00*math.cos(a)*math.cos(h)) for a in np.arange(64)*math.tau/64])
        panel = grid("Shoulder",shoulder,fabric,"Chest",True)
        weave = panel.data.uv_layers[0]
        for loop in panel.data.loops:
            r,c = divmod(loop.vertex_index,64)
            if c == 0 and (loop.index // 4) % 64 == 63:
                c = 64
            weave.data[loop.index].uv = (.56*c/64,.22*r/25)
        apply(panel,"SOLIDIFY",thickness=.006)
        tube("Sleeve welt",shoulder[4]+[shoulder[4][0]],.02,edge)
        for i in range(2):
            rows = []
            for t in np.linspace(0,1,41):
                y = 2.43+3.25*t
                rows.append([(side*(.43+.64*t+.56*i+f*(.65-.22*i)),
                              y-.18*f,1.91-.65*t**3-.28*f-.24*i+.047*math.sin(12*t+i))
                             for f in np.linspace(0,1,14)])
            panel = grid("Webbing" if i else "Lapel",rows,edge if i else fabric,"Chest")
            apply(panel,"SOLIDIFY",thickness=.006)
            tube("Welt",[r[0] for r in rows],.023,lining)
            tube("Welt",[r[-1] for r in rows],.023,lining)
            if not i:
                for r in rows[9:38:8]:
                    x,y,z = r[3]
                    sphere("Stud",(x,y,z+.04),(.042,.042,.03),steel,"Chest")
            else:
                for j in (20,24,33,36):
                    tube("Buckle",[(x,y,z+.04) for x,y,z in rows[j]],.032,steel if j<30 else yellow)


def lock(points, radius, colors):
    a,b,c,d = np.asarray(points)
    curve = [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
             for t in np.linspace(0,1,24)]
    tube("Lock",curve,radius,random.choice(colors),"Head",True)
