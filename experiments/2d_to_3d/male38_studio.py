"""Arcade 38, swept pompadour, gold buckle and black ear plug."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Soot gray webbing", (.049,.054,.060))
coat.thread = material("Violet topstitch", (.19,.109,.232))
coat.outfit(material("Dark storm shell", (.039,.051,.056),.44),
            1.56, .55, material("Dark slate collar facing",(.073,.092,.098),.45))
metal = material("Black ceramic ear plug",(.037,.067,.077),.29,.72)
accent = material("Dark violet seam trim",(.11,.055,.16),.29,.52)
for side in (-1,1):
    tube("Matte collar bead",[(side*.66,5.25,1.10),(side*.87,5.47,1.09),
                            (side*1.10,5.72,.95),(side*1.39,5.99,.64)],
         .022,accent,"Chest")
sphere("Ceramic ear plug",(.775,6.53,.592),(.049,.073,.064),metal,"Head")
gold = material("Satin gold buckle",(.60,.34,.031),.34,.62)
for side in (-1,1):
    x,y,z = coat.chest(side*.94,5.24,.49)
    points = [(x+dx,y+dy,z+.027) for dx,dy in (
        (-.11,-.10),(-.11,.10),(.11,.10),(.11,-.10),(-.11,-.10),
    )]
    tube("Gold webbing buckle",points,.019,gold,"Chest")
    for dx in (-.052,0,.052):
        tube("Buckle rib",[(x+dx,y-.067,z+.031),(x+dx,y+.069,z+.031)],
             .012,gold,"Chest")

dark=[material("Ash quiff fibers",(.086*f,.072*f,.054*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.57-.16*u*u+.076*v+.067*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(16):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.73+.11*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
