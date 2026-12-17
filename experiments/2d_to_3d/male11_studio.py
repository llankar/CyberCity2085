"""Arcade 11, side curls, plated ochre shoulders and dark olive field armor."""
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

coat.yellow = material("Olive field straps", (.22,.23,.070))
coat.thread = material("Warm coat stitching", (.28,.16,.052))
coat.outfit(material("Deep olive reinforced coat", (.060,.080,.045)),
            1.27, .53, coat.edge, quilted=True)
# The wider masculine shoulder needs a longer fitted underarm facing in the speaking pose.
shell("Quilted underarm facing",
      lambda x,y,z: 1.63 < abs(x) < 3.25 and 3.80 < y < 5.70, coat.edge, .006)
gold = material("Ochre composite shells", (.66,.39,.042), .41,.66)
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
for index in range(68):
    group = index % 8
    drift = random.uniform(-.041,.041)
    x = -.64+.052*group
    v = random.uniform(-1,1)
    bend = .11*math.sin(group*1.72)
    coat.lock([scalp(.79*x,.13+.047*group,.015),
               (x-.17+bend+drift,8.15+.09*v,1.58-.18*x*x),
               (x-.24+bend+drift,7.41+.20*v,1.56-.18*x*x),
               (x+.025+drift,6.64+.47*v,1.34-.28*x*x)],
              random.uniform(.0018,.0057),dark,motion="Curl")
shade_locks()
export_actor(dark)
