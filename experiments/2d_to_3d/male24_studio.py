"""Arcade 24, copper fringe and armored green optics."""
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
coat.thread = material("Crimson jacket seams", (.25,.023,.048))
coat.outfit(material("Petrol oilskin", (.028,.073,.052)),
            1.44, .54, coat.edge)
frame = material("Dark titanium frames", (.061,.10,.10), .36,.66)
accent = material("Brushed teal temples", (.036,.235,.096), .36,.52)
lens = material("Green optics", (.028,.31,.062), .21)
lens.node_tree.nodes.get("Principled BSDF").inputs["Alpha"].default_value=.42
for side in (-1,1):
    center = side*.414
    ring = [(center+.245*math.cos(a),7.064+.165*math.sin(a)+.025*side*math.cos(a),
             1.609-.23*abs(center+.245*math.cos(a))) for a in np.linspace(0,math.tau,7)]
    tube("Glasses rim",ring,.025,frame,"Head")
    sphere("Stud glasses tinted lens",(center,7.064,1.609-.23*abs(center)),
           (.236,.156,.014),lens,"Head")
    tube("Glasses hinged temple",[(side*.66,7.088,1.463),(side*.735,7.132,1.13),
                                   (side*.802,7.149,.60)],.014,accent,"Head")
tube("Glasses bridge",[(-.17,7.118,1.59),(0.,7.152,1.674),(.17,7.118,1.59)],
     .013,frame,"Head")

socket = material("Dark ceramic cheek housing", (.021,.045,.042), .36,.56)
sphere("Stud cheek actuator",(-.73,6.83,1.00),(.115,.23,.09),socket,"Head")
tube("Cheek actuator harness",[(-.73,6.94,1.103),(-.78,6.75,1.041),
                              (-.74,6.57,.984),(-.67,6.44,1.048)],.018,accent,"Head")
sphere("Stud upper optical contact",(-.71,6.98,1.089),(.040,.034,.027),accent,"Head")

dark=[material("Copper red fibers",(.29*f,.073*f,.022*f)) for f in (.35,.58,.82,1.10,1.53)]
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
for _ in range(44):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,6.95+.34*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
