"""Arcade 21, brushed brown quiff, gold buckles and angular shoulder plating."""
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

coat.yellow = material("Golden field straps", (.64,.32,.045))
coat.thread = material("Ochre topstitch", (.19,.12,.038))
coat.outfit(material("Graphite armoured twill", (.037,.042,.044)),
            1.47, .51, coat.edge, quilted=True)
# The wider masculine shoulder needs a longer fitted underarm facing in the speaking pose.
shell("Quilted underarm facing",
      lambda x,y,z: 1.63 < abs(x) < 3.25 and 3.80 < y < 5.70, coat.edge, .006)
gold = material("Black bronze composite shells", (.153,.116,.064), .41,.66)
black = material("Black enamel trim", (.032,.040,.048), .44,.47)
for item in bpy.context.scene.objects:
    if item.type=="MESH" and item.name.startswith(("Shoulder shell","Shoulder crest","Buckle")):
        item.data.materials[0]=gold
for side in (-1,1):
    tube("Amber collar quadrant", [(side*.68,5.30,1.11),(side*.92,5.50,1.055),
                                   (side*1.17,5.72,.92),(side*1.33,5.98,.65)],
         .035,gold,"Chest")
    x,y,z=coat.chest(side*.47,4.35,.17)
    sphere("Stud chest armor latch",(x,y,z),(.096,.19,.037),black,None)
    tube("Stud chest latch marker",[(x,y-.084,z+.045),(x,y+.074,z+.049)],
         .015,gold,"Chest")

dark=[material("Smoke-brown fibers",(.073*f,.053*f,.043*f)) for f in (.35,.58,.82,1.10,1.53)]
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
for index in range(54):
    drift = random.uniform(-.041,.041)
    x = -.42+.26*(index%12)/11
    v = random.uniform(-1,1)
    coat.lock([scalp(.79*x,.156,.015),
               (x-.101+drift,8.11+.10*v,1.43),
               (x-.16+drift,7.64+.10*v,1.50),
               (x-.06+drift,7.29+.17*v,1.37)],
              random.uniform(.0022,.0057),dark,motion="Curl")
shade_locks()
export_actor(dark)
