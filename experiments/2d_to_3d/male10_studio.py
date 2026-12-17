"""Arcade 10, wet black curls and storm-blue oilskin."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark brass shoulder straps", (.19,.14,.064))
coat.thread = material("Petrol seams", (.064,.15,.15))
coat.outfit(material("Wet oilskin", (.022,.046,.048)),
            1.45, .55, coat.edge)
trim = material("Dark bronze coat trim",(.140,.117,.069),.34,.63)
for sign in (-1,1):
    tube("Storm lapel short seam",[(sign*.69,5.25,1.12),(sign*.92,5.43,1.059),
                                   (sign*1.12,5.69,.851),(sign*1.21,5.87,.67)],
         .026,trim,"Chest")
    x,y,z=coat.chest(sign*.73,4.59,.16)
    sphere("Stud latch",(x,y,z),(.078,.094,.035),trim,None)

dark=[material("Wet black fibers",(.030*f,.032*f,.037*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.33-.19*u*u+.10*v+.091*math.sin(11*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for index in range(160):
    tuft = index % 8
    drift = random.uniform(-.041,.041)
    x = -.49+.14*tuft
    v = random.uniform(-1,1)
    bend = .11*math.sin(tuft*1.56)
    coat.lock([scalp(.67*x,.11+.045*tuft,.016),
               (x+.18+bend+drift,8.01+.10*v,1.58-.11*x*x),
               (x-.07+bend+drift,7.52+.16*v,1.66-.16*x*x),
               (x-.12+drift,7.19+.23*v,1.45-.28*x*x)],
              random.uniform(.0022,.0081),dark,motion="Curl")
shade_locks()
export_actor(dark)
