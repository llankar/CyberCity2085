"""Arcade 08, graying quiff, lime regulator and olive jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Olive straps", (.129,.183,.043))
coat.thread = material("Lime jacket thread", (.28,.36,.078))
coat.outfit(material("Dark green field nylon", (.073,.109,.043)),
            1.22, .47, material("Dark olive facing", (.067,.078,.050)))
pocket = material("Olive pocket textile",(.114,.162,.062),.81)
welt = material("Green pocket welt",(.163,.237,.044),.75)
brass = material("Tarnished brass snap",(.27,.20,.095),.39,.60)
for side in (-1,1):
    rows = []
    for v in np.linspace(0,1,16):
        row = []
        for u in np.linspace(0,1,20):
            x = side*(.47+.60*u)
            y = 3.80+.57*v+.073*math.sin(math.pi*u)*(1-v)
            ease = .064*math.sin(math.pi*u)*math.sin(math.pi*v)
            row.append(coat.chest(x,y,.19+ease))
        rows.append(row)
    coat.panel("Field bellows pocket",rows,pocket,.007,"Chest",reverse=side>0)
    flap = [[coat.chest(side*(.46+.63*u),4.27+.16*v-.063*math.sin(math.pi*u)*(1-v),.235)
             for u in np.linspace(0,1,21)] for v in np.linspace(0,1,6)]
    coat.panel("Field pocket flap",flap,pocket,.007,"Chest",reverse=side>0)
    tube("Pocket flap welt",flap[0],.014,welt,"Chest")
    sphere("Stud pocket snap",coat.chest(side*.78,4.30,.26),(.039,.039,.023),brass,"Chest")

signal = material("Acid green radio lights",(.28,.65,.031),.32,.42)
black = material("Radio housing",(.046,.060,.044),.43,.55)
x,y,z=coat.chest(-1.05,5.22,.55)
sphere("Stud comms pack",(x,y,z),(.133,.252,.069),black,None)
for h in (-.088,.08):
    sphere("Stud radio display",(x,y+h,z+.067),(.067,.041,.016),signal,None)
tube("Comms antenna",[(x,y+.17,z),(x-.055,y+.46,z-.02),(x-.127,y+.70,z-.09)],
     .027,black,"Chest")

dark=[material("Pepper gray fibers",(.085*f,.080*f,.070*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.40-.26*u*u+.078*v+.063*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(10):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.45+.12*u,8.14+.06*v,1.49-.12*u),
               (.40+.11*u,7.69+.12*v,1.61-.08*u),
               (.26+.19*u,7.19+.23*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
