"""Arcade 17, short smoky sweep, wired radio and blue covered storm jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Blue graphite webbing", (.054,.087,.11))
coat.thread = material("Storm blue stitching", (.047,.135,.20))
coat.outfit(material("Dark blue storm laminate", (.022,.041,.067)),
            1.45, .55, coat.edge)
shell = material("Earpiece graphite shell",(.035,.058,.081),.35,.61)
inlay = material("Blue radio inlay",(.042,.23,.49),.30,.53)
sphere("Headset ear body",(.773,6.99,.538),(.079,.142,.094),shell,"Head")
tube("Headset ear spur",[(.829,7.10,.54),(.839,7.02,.601),(.815,6.91,.612)],
     .017,inlay,"Head")
tube("Earpiece neck cable",[(.812,6.91,.60),(.833,6.74,.56),(.83,6.42,.51),
                            (.743,6.06,.486),(.623,5.84,.566)],
     .018,shell,"Head")
x,y,z=coat.chest(.88,4.76,.21)
sphere("Stud receiver mount",(x,y,z),(.11,.17,.047),shell,None)
tube("Stud receiver LED",[(x-.065,y+.045,z+.046),(x+.065,y+.045,z+.046)],
     .014,inlay,"Chest")

dark=[material("Smoky slate fibers",(.038*f,.064*f,.078*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.48-.23*u*u+.076*v+.067*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(40):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
