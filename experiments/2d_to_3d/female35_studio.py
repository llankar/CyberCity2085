"""Arcade 35, layered black bob, red field jacket trim and steel necklace."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace

coat.yellow = material("Red shoulder webbing", (.31,.040,.034))
coat.thread = material("Red jacket stitching", (.19,.055,.048))
coat.outfit(material("Carbon field hide", (.032,.031,.034)),
            1.28, .47, material("Red leather collar lining", (.083,.022,.021)), quilted=True)
steel = material("Necklace burnished steel", (.22,.23,.26), .34,.72)
necklace(coat.tree, steel, label="Stud steel necklace", height=4.86, width=.74,
         rise_amount=.59, clearance=.005, scale=.83, shoulder_gap=.002)
sphere("Stud necklace clasp", coat.chest(0,4.81,.067), (.049,.060,.028), steel, None)

hair = [material("Black brown hair", (.041*f,.032*f,.030*f))
        for f in (.30,.50,.66,.85,1.13)]
scalp = undercut(coat.tree,hair,feather=True)
for _ in range(510):
    u = random.random()
    v = random.uniform(-1,1)
    angle = -math.pi+2*math.pi*u
    side = math.sin(angle)
    depth = math.cos(angle)
    coat.lock([scalp(angle,.63+.24*u,.012),
               (.78*side,8.31+.092*v,.52+1.00*depth),
               (.94*side,7.65-.15*abs(side),.44+.94*depth+.09*v),
               (.80*side+.041*v,6.48+.38*depth+.13*v,.36+.65*depth)],
              random.uniform(.003,.012),hair[:4],motion="Curl")
for side in (-1,1):
    for _ in range(245):
        u = random.random()
        v = random.uniform(-1,1)
        coat.lock([scalp(side*(.10+.47*u),.17+.54*u,.012),
                   (side*(.29+.48*u),8.43-.12*u+.093*v,1.60-.44*u),
                   (side*(.59+.25*u),7.52-.47*u,1.70-.49*u+.03*v),
                   (side*(.55+.28*u+.054*v),6.37+.66*u+.13*v,1.32-.46*u)],
                  random.uniform(.0028,.0095),hair[1:],motion="Curl")
shade_locks()
export_actor(hair)
