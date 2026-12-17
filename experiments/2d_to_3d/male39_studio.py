"""Arcade 39, scarlet fringe, violet visor and graphite armor."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark field straps", (.068,.056,.055))
coat.thread = material("Crimson jacket seams", (.17,.043,.076))
coat.outfit(material("Charcoal layered armor", (.034,.042,.054)),
            1.44, .54, coat.edge)
frame = material("Dark titanium frames", (.061,.10,.10), .36,.66)
accent = material("Gunmetal visor hinges", (.096,.049,.16), .36,.52)
lens = material("Violet coated visor", (.30,.021,.49), .21)
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value=.40
for side in (-1,1):
    center = side*.414
    ring = [(center+.245*math.cos(a),7.064+.165*math.sin(a)+.062*side*math.cos(a),
             1.649-.23*abs(center+.245*math.cos(a))) for a in np.linspace(0,math.tau,7)]
    tube("Glasses rim",ring,.025,frame,"Head")
    sphere("Stud glasses tinted lens",(center,7.064,1.649-.23*abs(center)),
           (.236,.156,.014),lens,"Head")
    tube("Glasses hinged temple",[(side*.66,7.088,1.463),(side*.735,7.132,1.13),
                                   (side*.802,7.149,.60)],.014,accent,"Head")
tube("Glasses bridge",[(-.17,7.118,1.59),(0.,7.152,1.674),(.17,7.118,1.59)],
     .013,frame,"Head")

for side in (-1,1):
    x,y,z = coat.chest(side*.70,4.84,.43)
    tube("Angular harness trim",[(x+dx*side,y+dy,z+.032) for dx,dy in (
         (-.12,.10),(.08,.14),(.112,.04),(.09,-.13),
    )],.018,accent,"Chest")

dark=[material("Scarlet dyed fibers",(.37*f,.024*f,.048*f)) for f in (.35,.58,.82,1.10,1.53)]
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
for _ in range(102):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (-.53+.15*u,8.17+.08*v,1.48-.12*u),
               (-.61+.11*u,7.62+.13*v,1.61-.08*u),
               (-.63+.18*u,6.56+.38*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
