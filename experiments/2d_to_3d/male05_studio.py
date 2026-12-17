"""Arcade 05, black crop and olive field jacket with red collar lights."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Olive straps", (.17,.19,.080))
coat.thread = material("Russet jacket stitching", (.195,.056,.037))
coat.outfit(material("Olive creased field nylon", (.070,.086,.049)),
            1.49, .53, material("Red collar facing", (.18,.032,.026)))
red = material("Red collar light",(.67,.061,.043),.32,.42)
black = material("Black anodized trim",(.032,.040,.048),.44,.47)
for side in (-1,1):
    tube("Red collar mount",[(side*.75,5.40,1.12),(side*.99,5.57,1.05),
                              (side*1.21,5.81,.87),(side*1.38,6.04,.63)],
         .040,black,"Chest")
    tube("Red collar inlay",[(side*.75,5.43,1.15),(side*.99,5.60,1.08),
                              (side*1.21,5.84,.90),(side*1.38,6.07,.66)],
         .020,red,"Chest")
x,y,z=coat.chest(-.63,4.35,.17)
sphere("Stud chest latch",(x,y,z),(.096,.19,.037),black,None)
tube("Stud red latch",[(x-.065,y+.07,z+.036),(x+.065,y+.07,z+.036)],
     .016,red,"Chest")

dark=[material("Wet dark fibers",(.027*f,.029*f,.035*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.34-.18*u*u+.11*v+.064*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(43):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.45+.12*u,8.14+.06*v,1.49-.12*u),
               (.40+.11*u,7.69+.12*v,1.61-.08*u),
               (.26+.19*u,7.19+.23*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
