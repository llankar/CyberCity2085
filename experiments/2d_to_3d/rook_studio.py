"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import (apply, body, cloth, export_actor, grid, material, position,
                          shell, smooth, sphere, steel, tube)

from studio_tailoring import fabric_uv, jacket

green = material("Bottle green", (.009,.078,.042))
lapel = material("Dark nylon", (.012,.048,.045))
amber = material("Woven orange", (.93,.21,.023))
ink = material("Ink", (.006,.021,.022))
copper = [material("Copper", (.32*f,.069*f,.008*f)) for f in (.35,.62,.86,1.1,1.5)]

# Open jacket with a ribbed tank top following the actor's chest.
shell("Undersuit",lambda x,y,z: y < 4.17+.41*smooth(.0,1.0,abs(x)) or z<.1 and y<5.4,cloth,.004)
shell("Jacket",lambda x,y,z: abs(x)>1.59 and y>1.3 and y<5.68,green,.018)
shell("Trousers",lambda x,y,z: y<.7,cloth,.009)
for side in [-1,1]:
    jacket(side, green, lapel, ink, amber)
    def folded(t,h):
        a = .65 + 2.50*t
        width = 1.14+.32*h+.14*math.sin(math.pi*h)
        return (side*width*math.sin(a),4.72+1.29*h+.33*t-.52*h*math.exp(-t*9),
                .24+(1.22+.26*h)*math.cos(a)+.53*math.exp(-t*8))
    rows = [[folded(t,h) for t in np.linspace(0,1,55)] for h in np.linspace(0,1,18)]
    collar = grid("Storm collar",rows,lapel,"Chest")
    fabric_uv(collar,rows)
    apply(collar,"SOLIDIFY",thickness=.009)
    tube("Piping",rows[-1],.032,green)
    tube("Facing",[r[0] for r in rows],.029,green)

# Trace the pendant and angular neck implant directly on the sculpt.
tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                            [p.vertices[:] for p in body.data.polygons])


def trace(points, lift):
    path = []
    for a,b in zip(points,points[1:]):
        for t in np.linspace(0,.99,10):
            x,y = np.array(a)*(1-t)+np.array(b)*t
            hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
            if hit is None:
                raise ValueError((x,y))
            path.append((x,y,-hit.y*10+lift))
    return path


# A continuous neckline bridges the coarse boundaries of the underlying shell.
rows = []
for t in np.linspace(0,1,18):
    row = []
    for x in np.linspace(-1.16,1.16,65):
        y = 4.41+.51*x*x-t*.73
        hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
        row.append((x,y,-hit.y*10+.08))
    rows.append(row)
shirt = grid("Crew neck",rows,cloth)
apply(shirt,"SOLIDIFY",thickness=.004)
tube("Ribbing",rows[0],.024,cloth,None)
chain = trace([(x,4.88+.78*abs(x)**1.4) for x in np.linspace(-.75,.75,25)],.026)
# Continue behind the collar, keeping the visible ends under tension.
for side in [-1,1]:
    a = Vector(chain[0 if side < 0 else -1])
    b = Vector((side*.83,5.55,.54))
    c = Vector((side*.65,5.68,-.08))
    back = [tuple(a*(1-t)**2+b*(2*t*(1-t))+c*t*t) for t in np.linspace(.01,1,80)]
    chain = back[::-1]+chain if side < 0 else chain+back
chain += [(x,5.68,-.08) for x in np.linspace(.65,-.65,120)]
tube("Chain",chain,.009,steel,None)
# Alternating links follow the hollow above the sternum.
for i in range(3,len(chain)-4,4):
    p = Vector(chain[i])
    along = (Vector(chain[i+2])-Vector(chain[i-2])).normalized()
    across = along.cross(Vector((0,0,1))).normalized()
    if i%8 == 3:
        across = (across*.42+Vector((0,0,.91))).normalized()
    link = [tuple(p+.024*math.cos(a)*along+.013*math.sin(a)*across)
            for a in np.linspace(0,math.tau,13)]
    tube("Chain link",link,.0055,steel,None)
tube("Tag",trace([(-.093,4.90),(-.042,4.75),(.073,4.78),(.026,4.93),(-.093,4.90)],.034),.027,steel,None)
for line in [[(.32,5.6),(.45,5.79),(.53,5.58),(.46,5.45),(.52,5.30)],
             [(.32,5.52),(.42,5.63),(.44,5.55),(.39,5.48),(.43,5.37)]]:
    tube("Neck circuit",trace(line,.007),.015,ink,None)

# Follow the sculpt around the temples and occiput. A varying boundary
# avoids selecting whole polygons along the hairline.
def scalp(a, t, lift):
    front = math.cos(a)
    bottom = -.13+.57*smooth(.28,.92,front)-.46*smooth(.08,-.83,front)
    bottom += .034*math.sin(5*a)+.014*math.cos(19*a)
    h = bottom+(1.569-bottom)*t
    direction = Vector((math.sin(a)*math.cos(h),-front*math.cos(h),math.sin(h)))
    hit = tree.ray_cast(position(0,7.27,.55)+direction*.18,-direction)[0]
    p = hit+direction*lift*.1
    return (p.x*10,p.z*10-8.1676,-p.y*10)


angles = np.arange(144)*math.tau/144
crop = grid("Undercut fade",[[scalp(a,t,.008+.055*t) for a in angles]
                 for t in np.linspace(0,1,25)],copper[0],"Head",True)
for loop in crop.data.loops:
    row, col = divmod(loop.vertex_index, len(angles))
    crop.data.uv_layers[0].data[loop.index].uv = (col/len(angles),row/24)
for i in range(316):
    a = i*math.tau/316
    start = random.uniform(-.013,.09)
    length = random.uniform(.16,.39)
    path = [scalp(a+.38*math.sin(a)*t,start+t*length,.012+.023*t)
            for t in np.linspace(0,1,9)]
    tube("Lock",path,random.uniform(.003,.008),random.choice(copper[:2]),"Head",True)


# Offset families of arcs across the part, from the front curl to the crown.
for i in range(398):
    group = i%29
    u = group/28
    v = random.uniform(-1,1)
    loose = group < 2
    fly = i < 32
    x = .46-.24*u+.095*v
    depth = 1.39-1.48*u+.035*v
    crest = 8.31+.22*math.sin(math.pi*u)+.096*v+.045*math.sin(group*4)
    if fly:
        crest += random.uniform(.05,.17)
    tip = 7.18+.16*v if loose else 7.47+.40*u+.15*v+.1*math.sin(group)
    controls = np.array([
        (x-.26,7.48+.21*u,depth+.025),
        (x+.28,crest-.11,depth+.24),
        (-1.31+.13*v+.43*u**3,crest+.14,depth+.10),
        (-.43+.105*v-.22*u+.32*u**3,tip-.29*u**3,1.33 if loose else depth-.24+.42*u**3)])
    path = [(1-t)**3*controls[0]+3*(1-t)**2*t*controls[1]+
            3*(1-t)*t*t*controls[2]+t**3*controls[3] for t in np.linspace(0,1,23)]
    width = random.uniform(.003,.007) if loose or fly else random.uniform(.009,.025)
    tube("Lock",path,width,random.choice(copper),"Head",True)

export_actor(copper)
