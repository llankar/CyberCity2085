"""Arcade 19, red side sweep, blue temple circuit and violet shoulder lights."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_necklace import necklace
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Charcoal field straps", (.068,.050,.077))
coat.thread = material("Violet stitched seams", (.16,.045,.18))
coat.outfit(material("Black plum coated textile", (.045,.031,.066)),
            1.29, .55, coat.edge)
signal = material("Violet shoulder markers",(.46,.064,.58),.34,.53)
graphite = material("Brushed grey collar fastener",(.141,.143,.152),.38,.68)
necklace(coat.tree,graphite,label="Stud necklace",height=4.83,width=.78,
         rise_amount=.62,clearance=.006,scale=.82,shoulder_gap=.002)
for step in range(5):
    x,y,z = coat.chest(-.92-step*.083,4.78+step*.126,.34)
    sphere("Stud violet marker",(x,y,z),(.040,.044,.020),signal,None)
x,y,z=coat.chest(.66,4.76,.14)
tube("Stud silver chest ring",[(x+.099*math.cos(t),y+.096*math.sin(t),z+.033)
                               for t in np.linspace(0,math.tau,45)],
     .014,graphite,"Chest")

dark=[material("Vermilion fibers",(.51*f,.057*f,.025*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.39-.21*u*u+.078*v+.064*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.55*u-.25+.085*v,crest,1.63-.29*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(26):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
