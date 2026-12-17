"""Arcade 27, short black textured crop and cyan trimmed charcoal armor."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Blue graphite webbing", (.033,.050,.057))
coat.thread = material("Storm blue stitching", (.030,.168,.201))
coat.outfit(material("Dark blue storm laminate", (.027,.043,.051)),
            1.52, .48, coat.edge)
ceramic = material("Graphite shoulder scales",(.052,.073,.086),.42,.58)
trim = material("Cold cyan fastener inlay",(.030,.177,.212),.34,.58)
for side in (-1,1):
    for y in (4.72,4.99,5.26):
        x,y,z = coat.chest(side*.90,y,.42)
        sphere("Stud webbing toggle",(x,y,z),(.080,.044,.035),ceramic,None)
        tube("Toggle chamfer",[(x-.051,y+.020,z+.032),(x+.051,y+.020,z+.032)],
             .012,trim,"Chest")
dark=[material("Smoky slate fibers",(.038*f,.064*f,.078*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.27-.18*u*u+.076*v+.067*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(16):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,7.99+.07*v,1.48-.12*u),
               (.51+.11*u,7.80+.05*v,1.61-.08*u),
               (.34+.21*u,7.67+.12*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
