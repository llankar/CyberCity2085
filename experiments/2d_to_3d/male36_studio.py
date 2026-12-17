"""Arcade 36, wet side fringe, olive storm fabric and ochre stitching."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Worn charcoal webbing", (.073,.073,.053))
coat.thread = material("Coat amber stitching", (.21,.17,.073))
coat.outfit(material("Olive field laminate", (.074,.093,.058)),
            1.62, .55, material("Washed olive collar facing",(.121,.15,.082),.52))
ochre = material("Ochre harness stitches",(.47,.246,.035),.45,.31)
rim = material("Weathered toggle polymer",(.070,.073,.056),.43,.57)
for side in (-1,1):
    for step in range(2):
        x,y,z = coat.chest(side*(.91+.062*step),4.87+.196*step,.45)
        sphere("Stud webbing latch",(x,y,z),(.105,.066,.029),rim,None)
        tube("Webbing ochre seam",[(x-.068,y+.026,z+.024),(x+.067,y+.026,z+.024)],
             .012,ochre,"Chest")
    tube("Storm collar piping",[(side*.66,5.25,1.10),(side*.87,5.47,1.09),
                                (side*1.10,5.72,.95),(side*1.39,5.99,.64)],
         .017,ochre,"Chest")

dark=[material("Warm black fibers",(.043*f,.043*f,.042*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.55-.22*u*u+.063*v+.056*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(55):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (-.47+.15*u,8.17+.08*v,1.48-.12*u),
               (-.56+.11*u,7.62+.13*v,1.61-.08*u),
               (-.46+.21*u,7.02+.32*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
