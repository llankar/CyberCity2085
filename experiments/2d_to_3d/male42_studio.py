"""Arcade 42, smoked aviators, ear cuff and teal armored raincoat."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Teal storm webbing", (.030,.068,.064))
coat.thread = material("Petrol jacket seams", (.030,.153,.151))
coat.outfit(material("Petrol oilskin", (.033,.087,.078)),
            1.57, .56, coat.edge)
frame = material("Dark titanium frames", (.061,.10,.10), .36,.66)
accent = material("Brushed teal temples", (.052,.185,.165), .36,.52)
lens = material("Smoked aviator lens", (.031,.063,.071), .21)
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value=.38
for side in (-1,1):
    center = side*.414
    ring = [(center+.245*math.cos(a),7.064+.176*math.sin(a)*(1-.18*math.cos(a))+.025*side*math.cos(a),
             1.609-.23*abs(center+.245*math.cos(a))) for a in np.linspace(0,math.tau,39)]
    tube("Glasses rim",ring,.011,frame,"Head")
    sphere("Stud glasses tinted lens",(center,7.064,1.609-.23*abs(center)),
           (.236,.156,.014),lens,"Head")
    tube("Glasses hinged temple",[(side*.66,7.088,1.463),(side*.735,7.132,1.13),
                                   (side*.802,7.149,.60)],.014,accent,"Head")
tube("Glasses bridge",[(-.17,7.118,1.59),(0.,7.152,1.674),(.17,7.118,1.59)],
     .013,frame,"Head")

ring = [(-.765,6.52+.104*math.cos(t),.58+.070*math.sin(t))
        for t in np.linspace(0,math.tau,33)]
tube("Dark ear cuff",ring,.015,frame,"Head")
for side in (-1,1):
    x,y,z = coat.chest(side*.92,5.25,.46)
    tube("Angular teal shoulder inlay",[(x+dx*side,y+dy,z+.027) for dx,dy in (
        (-.11,-.10),(-.10,.10),(.091,.10),(.121,.014),(.078,-.098),(-.11,-.10),
    )],.014,accent,"Chest")

dark=[material("Blue-black fibers",(.023*f,.034*f,.036*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.46-.18*u*u+.075*v+.047*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(9):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
