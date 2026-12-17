"""Arcade 02, teal undercut, cheek implant and wet high-collar jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Olive field straps", (.29,.23,.053))
coat.thread = material("Teal jacket seams", (.041,.16,.17))
coat.outfit(material("Blue-green oilskin", (.029,.061,.063)),
            1.63, .51, coat.edge)
cyan = material("Cyan radio inlay", (.050,.46,.61), .33,.58)
graphite = material("Radio housing", (.030,.052,.059), .40,.62)
for side in (-1,1):
    sphere("Ear radio shell",(side*.789,6.67,.51),(.065,.106,.08),graphite,"Head")
    tube("Ear radio inlay",[(side*.845,6.61,.547),(side*.846,6.71,.553)],
         .014,cyan,"Head")
x,y,z=coat.chest(.66,4.90,.145)
sphere("Stud shoulder radio",(x,y,z),(.125,.152,.036),graphite,None)
tube("Stud radio diamond",[(x-.078,y,z+.035),(x,y+.090,z+.040),
                           (x+.078,y,z+.041),(x,y-.090,z+.040),(x-.078,y,z+.035)],
     .016,cyan,"Chest")

dark=[material("Deep teal fibers",(.022*f,.082*f,.084*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.46-.23*u*u+.09*v+.060*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(38):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
