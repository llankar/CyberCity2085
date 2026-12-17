"""Arcade 04, copper sweep, freckled markings and green rain jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_necklace import necklace
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark moss field straps", (.090,.15,.043))
coat.thread = material("Green jacket seams", (.036,.17,.083))
coat.outfit(material("Emerald oilskin", (.026,.088,.055)),
            1.49, .49, coat.edge)
signal = material("Acid green radio inlay", (.24,.60,.075), .34,.53)
graphite = material("Dark gunmetal", (.060,.080,.073), .40,.68)
necklace(coat.tree,graphite,label="Stud necklace",height=4.83,width=.78,
         rise_amount=.62,clearance=.006,scale=.82,shoulder_gap=.002)
x,y,z=coat.chest(.66,4.76,.14)
sphere("Stud chest badge",(x,y,z),(.125,.155,.040),graphite,None)
tube("Stud chevron badge",[(x-.068,y-.055,z+.038),(x,y+.096,z+.049),
                            (x+.068,y-.055,z+.038),(x-.068,y-.055,z+.038)],
     .016,signal,"Chest")

dark=[material("Copper fibers",(.44*f,.103*f,.028*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.45-.19*u*u+.084*v+.079*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.55*u-.43+.096*v,crest,1.67-.32*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(57):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
