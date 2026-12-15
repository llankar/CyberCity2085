"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, position, sphere, tube
from mathutils import Vector
from studio_groom import shade_locks, undercut
from studio_outerwear import chest, edge, lock, outfit, tree

graphite = material("Satin graphite",(.032,.039,.049))
gold = material("Gold",(.89,.46,.095),.28,.75)
outfit(graphite,1.41,.4,edge,quilted=True)
for side in (-1,1):
    for i in range(2):
        r = .097-.04*i
        tube("Stud hoop",[(side*(.785+.03*i+r*math.cos(a)*(1-.32*math.sin(a))),
                           6.38+.17*math.sin(a),.48+.034*i)
                          for a in np.linspace(0,math.tau,48)],.013,gold,"Head")
    sphere("Stud clasp",(side*.784,6.56,.48),(.037,.045,.04),gold,"Head")
    # Turn over the clavicle and around the nape, staying clear of
    # the shirt. The rear arc shares the same skin weights as the neck.
    chain = [chest(side*x,4.62+1.23*x**1.31,.048) for x in np.linspace(0,.70,45)]
    x,y,z = chain[-1]
    # Cast down onto the shoulder at each step from front to back.
    for depth in np.linspace(z-.018,-.22,54):
        hit = tree.ray_cast(position(x,6.16,depth),Vector((0,0,-1)))[0]
        if hit is None:
            raise ValueError((x,depth))
        chain.append((x,hit.z*10-8.1676+.032,depth))
    chain.extend((x*(1-t),chain[-1][1],-.22-.19*math.sin(1.57*t))
                 for t in np.linspace(.05,1,20))
    tube("Stud necklace",chain,.012,gold,None)
    tube("Stud bail",[chest(side*.044*math.sin(a),4.61+.054*math.cos(a),.062)
                      for a in np.linspace(0,math.pi,18)],.012,gold,None)
sphere("Stud pendant",chest(0,4.51,.062),(.064,.091,.031),gold,None)
sphere("Pendant stone",chest(0,4.51,.087),(.041,.068,.017),edge,None)

silver = [material("Platinum",(.74*f,.68*f,.57*f)) for f in (.19,.48,.89,1.24,1.35)]
scalp = undercut(tree,silver)
# Side part rooted in the crown. Each lock returns to the scalp above
# the far ear. Use shorter lengths on the exposed temple.
for i in range(442):
    u = random.random()
    v = random.uniform(-1,1)
    side = 1 if i%3 == 0 else -1
    root = .34-.25*u+.023*v
    path = []
    for t in np.linspace(0,1,22):
        arch = math.sin(math.pi*t)
        a = side*(.15+2.85*u+.56*t*(1-u))
        h = .95-(.86-.35*u)*t
        x,y,z = scalp(a,h,.037+(.076+.052*v)*arch)
        path.append((x+root*(1-t)**3,y+.049*arch,z))
    tube("Lock",path,random.uniform(.006,.017),random.choice(silver),"Head",True)

# Framing locks taper past the cheek. Vary tips and highlights by
# bundle, keeping the near eye visible even at the low opening angle.
for i in range(355):
    u = (i%24)/23
    v = random.uniform(-1,1)
    depth = 1.42-.44*u+.052*v
    root = .35-.11*u+.047*v
    end = 5.62+1.04*u+.24*v+.14*math.sin(i%24)
    wave = .065*math.sin(19*u)+.057*v
    lock([scalp(.23+.62*u,.02+.45*u+.035*v,.004),
          (root-.11,8.84+.095*v,depth+.18),
          (-.93+wave,8.06-.51*u,depth+.27),
          (-.59-.23*u-.83*wave,end,depth-.22+.12*v)],random.uniform(.004,.016),silver)
for i in range(154):
    u = random.random()
    v = random.uniform(-1,1)
    lock([(.33-.24*u,7.66+.11*u,1.17-.22*u),
          (.06-.31*u,8.61+.083*v,1.58-.18*u),
          (-.74+.08*v,8.37-.15*u,1.12-.40*u),
          (-.63+.069*v,7.24+.32*u,.62-.15*u)],random.uniform(.005,.016),silver)
for i in range(196):
    u = random.random()
    v = random.uniform(-1,1)
    lock([(.33-.24*u,7.57+.16*u,1.23-.08*u),
          (.061-.59*u,8.63+.095*v,1.66-.041*u),
          (-.78+.069*v,7.86-.19*u,1.57-.067*u),
          (-.62-.08*u+.041*v,6.52+.57*u,1.12-.13*u)],
         random.uniform(.004,.016),silver)
for i in range(164):
    u = random.uniform(0,1)
    v = random.uniform(-1,1)
    a = .28+1.04*u+.045*v
    lock([scalp(a,.01+.033*v,.004),
          scalp(a+.24,.18+.07*v,.162),
          scalp(a+.67,.36+.17*u,.18+.05*v),
          scalp(a+.98,.65+.067*v,.025)],
         random.uniform(.004,.013),silver)
for i in range(138):
    a = random.uniform(-.54,.26)
    v = random.uniform(-1,1)
    x,y,z = scalp(a,.01+.036*v,.006)
    lock([(x,y,z),(x+.11,y+.30,z+.16),
          (-.31+.092*v,8.24+.13*v,1.57),(-.67+.04*v,7.41+.24*v,1.37)],
         random.uniform(.004,.013),silver[:4])
# Looser outer strands catch the backlight above the part.
for i in range(42):
    a = random.uniform(.11,.40)
    v = random.uniform(-1,1)
    lock([scalp(a,.09,.007),(.36+.07*v,8.72+.16*v,1.46),
          (-.88+.06*v,8.48+.12*v,1.66),(-.73+.06*v,6.96+.34*v,1.26)],
         random.uniform(.002,.006),silver[2:])
shade_locks()
export_actor(silver)
