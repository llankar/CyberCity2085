"""Arcade 09, red asymmetric crop and violet-trimmed field gear."""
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

coat.yellow = material("Charcoal field straps", (.057,.045,.066))
coat.thread = material("Violet jacket seams", (.15,.047,.186))
coat.outfit(material("Violet ground oilskin", (.054,.035,.079)),
            1.25, .48, coat.edge)
signal = material("Violet chest inlays",(.56,.061,.46),.30,.53)
pad = material("Black ear radio",(.030,.042,.053),.41,.63)
sphere("Headset ear pad",(-.765,6.98,.52),(.095,.209,.162),pad,"Head")
tube("Headset violet ring",[(-.848,6.98+.151*math.sin(a),.52+.112*math.cos(a))
                           for a in np.linspace(0,math.tau,39)],.015,signal,"Head")
for sign in (-1,1):
    tube("Violet collar yoke",[coat.chest(sign*u,4.05+.76*u,.13)
                               for u in np.linspace(0,.70,29)],.019,signal,"Chest")

dark=[material("Scarlet fibers",(.61*f,.043*f,.024*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.45-.19*u*u+.084*v+.079*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.55*u-.43+.096*v,crest,1.67-.32*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(130):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.49+.17*u,8.31+.087*v,1.52-.12*u),
               (.68+.12*u,7.61+.15*v,1.59-.08*u),
               (.62+.16*u,6.51+.50*v,1.36-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
