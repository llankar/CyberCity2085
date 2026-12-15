"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, shell, sphere, tube
from studio_outerwear import chest, edge, lock, outfit

graphite = material("Satin graphite",(.032,.039,.049))
gold = material("Gold",(.89,.46,.095),.28,.75)
outfit(graphite,1.41,.4,edge,quilted=True)
for side in (-1,1):
    for i in range(2):
        r = .127-.042*i
        tube("Stud hoop",[(side*(.784+.042*i+r*math.cos(a)),6.40+r*1.35*math.sin(a),.48+.034*i)
                          for a in np.linspace(0,math.tau,50)],.014,gold,"Head")
    sphere("Stud clasp",(side*.784,6.56,.48),(.037,.045,.04),gold,"Head")
    chain = [chest(side*x,4.62+1.12*x**1.3,.033) for x in np.linspace(0,.76,42)]
    # Turn at the clavicle and follow the neck behind the lapel.
    x,y,z = chain[-1]
    chain.extend((side*(.76-.12*t),y+.23*t,z-(z+.11)*t) for t in np.linspace(.025,1,40))
    chain.extend((side*.64*(1-t),y+.23,-.11) for t in np.linspace(.05,1,20))
    tube("Stud necklace",chain,.012,gold,None)
sphere("Stud pendant",chest(0,4.56,.042),(.053,.081,.028),gold,None)
silver = [material("Platinum",(.61*f,.54*f,.44*f)) for f in (.28,.55,.88,1.13,1.51)]
shell("Undercut",lambda x,y,z:y>7.06+.70*max(0,min(1,z-.14)),silver[0],.004)
for i in range(260):
    u = random.uniform(-1,1)
    x = .47*u
    v = random.uniform(-.07,.07)
    lock([(x,7.3+v,1.24-.21*u*u),(x+.32,8.56+v-.20*u*u,1.64-.24*u*u),
          (x-.34,8.56+v-.31*u*u,.24),(x-.13,7.29,-.46)],random.uniform(.009,.022),silver)
# Parting travels from the shaved temple down the opposite side of the face.
for i in range(314):
    u = random.random()
    v = random.uniform(-.09,.09)
    front = 1.58-.42*u
    lock([(.30-.51*u,7.46+v+.22*u,1.12-.19*u),(.09-.73*u,8.90+v-.32*u,front+.23),
          (-.88+v,7.42+v-.56*u,front+.10),(-.74+v+.28*u,5.53+1.25*u+v,front-.045)],
         random.uniform(.005,.022),silver)
# Shorter strands trace the part and merge the side sweep into the crown.
for i in range(255):
    u = random.random()
    v = random.uniform(-.05,.05)
    lock([(.43-.32*u,7.41+v+.17*u,1.11-.16*u),
          (.39-.44*u,8.39+v,1.66-.11*u),
          (-.69-.19*u,8.29+v,1.53-.13*u),
          (-.63+v,6.06+1.25*u,1.27+.11*u)],random.uniform(.006,.019),silver)
# Fine cropped side pieces bridge the buzz cut into the longer top.
for i in range(168):
    u = random.random()
    v = random.uniform(-.048,.048)
    lock([(.14+.39*u,7.46-.11*u+v,1.21-.22*u),
          (.58+.18*u,7.88-.18*u+v,1.43-.39*u),
          (.50+.24*u,7.97-.31*u,.61),(.27+.35*u,7.75-.36*u,-.15)],
         random.uniform(.004,.012),silver)
export_actor(silver)
