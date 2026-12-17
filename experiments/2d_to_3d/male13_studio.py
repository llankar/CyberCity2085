"""Arcade 13, aubergine quiff and magenta chest emblems."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark violet webbing", (.061,.039,.079))
coat.thread = material("Magenta topstitch", (.34,.047,.175))
coat.outfit(material("Aubergine rainproof laminate", (.050,.025,.060)),
            1.49, .49, coat.edge)
violet = material("Magenta chest piping",(.62,.060,.34),.30,.53)
dark = material("Anodized emblem base",(.051,.031,.061),.46,.63)
for side in (-1,1):
    cx = side*.94
    center = coat.chest(cx,5.14,.47)
    sphere("Stud triangular emblem base",center,(.184,.174,.039),dark,None)
    points = [coat.chest(cx+dx,5.14+dy,.520)
              for dx,dy in ((-.132,-.094),(.009,.128),(.137,-.094),(-.132,-.094))]
    tube("Stud magenta crest piping",points,.016,violet,"Chest")
    tube("Stud upper shoulder accent",[(side*1.10,5.30,1.31),(side*1.26,5.41,1.23)],
         .021,violet,"Chest")

dark=[material("Dark aubergine fibers",(.054*f,.029*f,.060*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.48-.23*u*u+.09*v+.063*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(21):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
