"""Arcade 30, damp black curls and folded oilskin."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Graphite rain webbing", (.034,.059,.067))
coat.thread = material("Oilskin teal stitching", (.025,.107,.116))
coat.outfit(material("Creased black oilskin", (.022,.043,.046), .33),
            1.56, .57, coat.edge)
edge = material("Waxed shoulder binding",(.043,.097,.100),.36,.40)
for side in (-1,1):
    tube("Storm collar folded bead",[(side*.64,5.25,1.10),(side*.84,5.46,1.09),
                                      (side*1.10,5.73,.95),(side*1.37,5.96,.64)],
         .026,edge,"Chest")
    x,y,z = coat.chest(side*.92,5.15,.42)
    tube("Diagonal storm strap stitch",[(x-side*.12,y-.15,z+.035),(x,y,z+.055),
                                         (x+side*.095,y+.13,z+.029)],.012,edge,"Chest")

dark=[material("Wet charcoal fibers",(.024*f,.038*f,.041*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.36-.18*u*u+.076*v+.067*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(66):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.59+.14*v,1.61-.08*u),
               (.34+.21*u,7.15+.23*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
