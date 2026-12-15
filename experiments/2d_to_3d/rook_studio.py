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

from studio_tailoring import jacket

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
tube("Chain",trace([(-.69,5.44),(-.49,5.14),(0,4.88),(.49,5.14),(.69,5.44)],.025),.012,steel,None)
tube("Tag",trace([(-.093,4.90),(-.042,4.75),(.073,4.78),(.026,4.93),(-.093,4.90)],.034),.027,steel,None)
for line in [[(.32,5.6),(.45,5.79),(.53,5.58),(.46,5.45),(.52,5.30)],
             [(.32,5.52),(.42,5.63),(.44,5.55),(.39,5.48),(.43,5.37)]]:
    tube("Neck circuit",trace(line,.007),.015,ink,None)

# A shaved right temple and copper quiff flowing to the left.
shell("Undercut",lambda x,y,z:y>7.06+.69*smooth(.15,1.45,z),copper[0],.003)
for i in range(415):
    u = random.random()
    v = random.uniform(-1,1)
    loose = i<24
    x = .51-.59*u+.12*v
    depth = 1.51-.74*u+.05*v
    controls = np.array([
        (x,7.32+.14*u,1.33-.71*u),
        (x+.17,8.24+.12*v,depth+.13),
        (-.77+.11*v,8.11+.30*u,depth+.19),
        (-.61+.13*v,7.15+.18*v if loose else 7.38+.50*u,
         1.31 if loose else depth-.37)])
    path = [(1-t)**3*controls[0]+3*(1-t)**2*t*controls[1]+
            3*(1-t)*t*t*controls[2]+t**3*controls[3] for t in np.linspace(0,1,26)]
    tube("Lock",path,random.uniform(.003,.008) if loose else random.uniform(.009,.027),
         random.choice(copper),"Head",True)

export_actor(copper)
