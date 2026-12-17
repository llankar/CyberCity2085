"""Arcade 03, swept undercut, wire-frame eyewear and fuchsia field jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark field straps", (.061,.041,.058))
coat.thread = material("Fuchsia jacket seams", (.37,.037,.164))
coat.outfit(material("Fuchsia oilskin", (.23,.023,.129)),
            1.44, .54, coat.edge)
frame = material("Dark titanium frames", (.068,.055,.073), .36,.66)
accent = material("Rose frame trim", (.52,.065,.30), .36,.52)
lens = material("Tinted magenta lens", (.38,.09,.24), .21)
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value=.16
for side in (-1,1):
    center = side*.414
    ring = [(center+.245*math.cos(a),6.941+.146*math.sin(a)+.025*side*math.cos(a),
             1.609-.23*abs(center+.245*math.cos(a))) for a in np.linspace(0,math.tau,39)]
    tube("Glasses rim",ring,.011,frame,"Head")
    sphere("Stud glasses tinted lens",(center,6.941,1.609-.23*abs(center)),
           (.236,.137,.014),lens,"Head")
    tube("Glasses hinged temple",[(side*.66,6.965,1.463),(side*.735,7.025,1.13),
                                   (side*.802,7.096,.60)],.014,accent,"Head")
tube("Glasses bridge",[(-.17,6.995,1.59),(0.,7.032,1.674),(.17,6.995,1.59)],
     .013,frame,"Head")

dark=[material("Dark aubergine fibers",(.043*f,.026*f,.046*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.41-.19*u*u+.075*v+.047*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(10):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
