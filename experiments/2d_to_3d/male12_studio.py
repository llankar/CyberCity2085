"""Arcade 12, teal brushed undercut, hoops and layered black storm jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark petrol webbing", (.040,.074,.079))
coat.thread = material("Wet teal stitching", (.041,.18,.17))
coat.outfit(material("Black storm laminate", (.013,.039,.043)),
            1.68, .54, coat.edge)
aluminium = material("Dark titanium ear rings",(.135,.178,.182),.32,.68)
cyan = material("Petrol collar clips",(.035,.22,.23),.37,.54)
for side in (-1,1):
    tube("Ear hoop",[(side*(.775+.057*math.cos(a)),6.64+.096*math.sin(a),
                       .53+.04*math.cos(a)) for a in np.linspace(0,math.tau,39)],
         .016,aluminium,"Head")
    x,y,z=coat.chest(side*.89,4.92,.26)
    tube("Stud storm clip",[(x-.075,y-.055,z),(x-.075,y+.067,z),
                            (x+.075,y+.067,z),(x+.075,y-.055,z),(x-.075,y-.055,z)],
         .019,cyan,"Chest")

dark=[material("Dark teal fibers",(.021*f,.061*f,.061*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.37-.22*u*u+.07*v+.057*math.sin(13*u)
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
