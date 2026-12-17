"""Arcade 34, two-tone long sweep and green-tinted wire frames."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark field straps", (.027,.051,.056))
coat.thread = material("Green topstitch", (.11,.18,.035))
coat.outfit(material("Petrol oilskin", (.033,.064,.043)),
            1.44, .54, coat.edge)
frame = material("Dark titanium frames", (.050,.11,.064), .36,.66)
accent = material("Brushed teal temples", (.036,.235,.096), .36,.52)
lens = material("Green optics", (.028,.31,.062), .21)
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value=.29
for side in (-1,1):
    center = side*.414
    ring = [(center+.245*math.cos(a),7.064+.165*math.sin(a)+.025*side*math.cos(a),
             1.609-.23*abs(center+.245*math.cos(a))) for a in np.linspace(0,math.tau,39)]
    tube("Glasses rim",ring,.013,frame,"Head")
    sphere("Stud glasses tinted lens",(center,7.064,1.609-.23*abs(center)),
           (.236,.156,.014),lens,"Head")
    tube("Glasses hinged temple",[(side*.66,7.088,1.463),(side*.735,7.132,1.13),
                                   (side*.802,7.149,.60)],.014,accent,"Head")
tube("Glasses bridge",[(-.17,7.118,1.59),(0.,7.152,1.674),(.17,7.118,1.59)],
     .013,frame,"Head")

lime = material("Acid green shoulder accents",(.29,.50,.040),.37,.52)
x,y,z = coat.chest(-.95,5.25,.48)
tube("Diamond webbing badge",[(x+dx,y+dy,z+.032) for dx,dy in (
     (0,-.12),(-.12,0),(0,.12),(.12,0),(0,-.12),
)],.016,lime,"Chest")
pink = [material("Magenta dyed fringe",(.31*f,.033*f,.092*f))
        for f in (.35,.58,.82,1.10,1.53)]

dark=[material("Copper red fibers",(.45*f,.108*f,.025*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.58-.19*u*u+.075*v+.047*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(112):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.66+.165*u,8.13+.08*v,1.48-.12*u),
               (.78+.14*u,7.14+.24*v,1.61-.08*u),
               (.66+.17*u,6.45+.49*v,1.47-.21*u)],
              random.uniform(.0018,.0055),pink,motion="Curl")
shade_locks()
export_actor(dark)
