"""Arcade 44. Copper side part, emerald shirt and ink leather shell."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

hide = material("Ink calfskin", (.012,.026,.031),.34)
lining = material("Petrol lining",(.009,.051,.056),.47)
shirt = material("Emerald poplin",(.009,.185,.054),.6)
thread = material("Green topstitch",(.033,.27,.11))


def storm_flap(side, shell, saddle, fold):
    rows = [[shell(u*.117,t,.084+.054*u) for u in np.linspace(0,1,16)]
            for t in np.linspace(.59,.95,35)]
    coat.panel("Lapel blade",rows,hide,.008,reverse=side<0)
    tube("Felled seam",[r[-2] for r in rows],.009,coat.thread,coat.torso)
    sphere("Stud lapel",rows[27][11],(.037,.037,.026),coat.steel,coat.torso)
    tube("Collar lip",[fold(u,1,.04) for u in np.linspace(0,.66,44)],.023,hide,coat.torso)


coat.outfit(hide,1.53,.145,lining,lapels=storm_flap)
for side in (-1,1):
    rows = []
    for t in np.linspace(0,1,25):
        row = []
        for u in np.linspace(0,1,18):
            x = .09+.42*t+(.30+.09*t)*u
            y = 4.77+.59*t-.35*u*(1-t)
            row.append(coat.chest(side*x,y,.17+.068*math.sin(math.pi*u)+.07*(1-t)))
        rows.append(row)
    coat.panel("Shirt point",rows,shirt,.006,reverse=side<0)
    tube("Felled seam",rows[1],.008,thread,coat.torso)
    tube("Felled seam",[r[-2] for r in rows],.007,thread,coat.torso)
tube("Shirt placket",[coat.chest(.045,y,.146) for y in np.linspace(2,4.78,44)],.018,shirt,coat.torso)
for y in (3.15,3.83,4.51):
    sphere("Stud button",coat.chest(0,y,.178),(.048,.048,.021),coat.steel,coat.torso)
copper = [material("Cinnamon fibers",(.29*f,.063*f,.012*f)) for f in (.35,.58,.82,1.1,1.53)]
scalp = undercut(coat.tree,copper,feather=True,close_sides=True)
for _ in range(1100):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.19-.24*u*u+.084*v+.10*u+.046*math.sin(13*u+v)
    coat.lock([scalp(.92*u,.008+.17*abs(v),.008),
               (.68*u-.44+.08*v,crest-.13,1.64-.46*u*u),
               (.72*u+.15,crest+.18,1.21-.24*u*u),
               scalp(math.pi-.97*u-.42,.48+.16*v,.056)],
              random.uniform(.003,.011),copper,motion="Sweep")
shade_locks()
export_actor(copper)
