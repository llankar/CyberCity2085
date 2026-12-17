"""Arcade 18, dark swept quiff, coiled amber radio cable and storm jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark olive webbing", (.088,.101,.054))
coat.thread = material("Coat amber stitching", (.21,.117,.038))
coat.outfit(material("Petrol armoured laminate", (.022,.044,.058)),
            1.58, .54, coat.edge)
frame = material("Radio polymer housing",(.057,.061,.071),.46,.57)
amber = material("Amber radio lead",(.66,.32,.034),.38,.52)
blue = material("Radio blue status light",(.047,.26,.45),.33,.48)
sphere("Headset ear module",(.783,6.88,.528),(.073,.11,.08),frame,"Head")
tube("Ear module contact",[(.834,6.82,.542),(.837,6.94,.548)],.018,blue,"Head")
x,y,z=coat.chest(1.05,5.25,.57)
sphere("Stud shoulder radio",(x,y,z),(.124,.228,.070),frame,None)
for dx in (-.06,.049):
    sphere("Stud radio power indicator",(x+dx,y+.078,z+.060),(.034,.033,.015),blue,None)
coil = []
for t in np.linspace(0,1,93):
    angle = t*math.tau*9
    coil.append((x+.10*t+.055*math.cos(angle),y-.18-.62*t,z-.026*t+.047*math.sin(angle)))
tube("Shoulder radio coil",coil,.020,amber,"Chest")

dark=[material("Warm black fibers",(.044*f,.034*f,.029*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.39-.22*u*u+.063*v+.056*math.sin(13*u)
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
