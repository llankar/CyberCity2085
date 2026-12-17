"""Arcade 37, ash sidecut, matte storm shell and dark ear hoop."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Soot gray webbing", (.049,.054,.060))
coat.thread = material("Slate topstitch", (.089,.143,.170))
coat.outfit(material("Dark storm shell", (.027,.047,.061),.44),
            1.56, .55, material("Dark slate collar facing",(.051,.090,.115),.45))
metal = material("Dark gunmetal earring",(.037,.067,.077),.29,.72)
accent = material("Cold gunmetal hardware",(.037,.067,.093),.29,.52)
for side in (-1,1):
    tube("Matte collar bead",[(side*.66,5.25,1.10),(side*.87,5.47,1.09),
                            (side*1.10,5.72,.95),(side*1.39,5.99,.64)],
         .022,accent,"Chest")
ring = [(.756,6.51+.105*math.cos(t),.581+.075*math.sin(t))
        for t in np.linspace(0,math.tau,33)]
tube("Gunmetal ear hoop",ring,.019,metal,"Head")
sphere("Gunmetal ear stud",(.791,6.57,.607),(.025,.034,.031),accent,"Head")
tube("Ear hoop drop",[(.759,6.46,.586),(.744,6.38,.575),(.752,6.34,.581)],
     .013,metal,"Head")

for side in (-1,1):
    x,y,z = coat.chest(side*.92,5.25,.46)
    tube("Angular upper strap inset",[(x+dx*side,y+dy,z+.027) for dx,dy in (
        (-.11,-.10),(-.10,.10),(.091,.10),(.121,.014),(.078,-.098),(-.11,-.10),
    )],.014,accent,"Chest")

dark=[material("Ash quiff fibers",(.056*f,.048*f,.033*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.55-.19*u*u+.076*v+.067*math.sin(13*u)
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
