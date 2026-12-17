"""Arcade 01, dark swept quiff and amber ceramic armor."""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, shell, sphere, tube

coat.yellow = material("Ochre field straps", (.72,.33,.023))
coat.thread = material("Warm coat stitching", (.195,.095,.032))
coat.outfit(material("Carbon reinforced coat", (.034,.040,.048)),
            1.48, .55, coat.edge, quilted=True)
# The wider masculine shoulder needs a longer fitted underarm facing in the speaking pose.
shell("Quilted underarm facing",
      lambda x,y,z: 1.63 < abs(x) < 3.25 and 3.80 < y < 5.70, coat.edge, .006)
gold = material("Amber composite shells", (.61,.277,.021), .41,.66)
black = material("Black enamel trim", (.032,.040,.048), .44,.47)
for item in bpy.context.scene.objects:
    if item.type=="MESH" and item.name.startswith(("Shoulder shell","Shoulder crest")):
        item.data.materials[0]=gold
for side in (-1,1):
    tube("Amber collar quadrant", [(side*.68,5.30,1.11),(side*.92,5.50,1.055),
                                   (side*1.17,5.72,.92),(side*1.33,5.98,.65)],
         .035,gold,"Chest")
    x,y,z=coat.chest(side*.47,4.35,.17)
    sphere("Stud chest armor latch",(x,y,z),(.096,.19,.037),black,None)
    tube("Stud chest latch marker",[(x,y-.084,z+.045),(x,y+.074,z+.049)],
         .015,gold,"Chest")

dark=[material("Wet dark fibers",(.027*f,.029*f,.035*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.41-.19*u*u+.12*v+.075*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(43):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
