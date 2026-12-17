"""Arcade 38, pink fringe, teal pendant and an olive armored jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace
from studio_groom import shade_locks, undercut

coat.yellow = material("Muted olive webbing",(.25,.30,.049))
coat.thread = material("Olive thread",(.094,.14,.09))
coat.outfit(material("Slate armored textile",(.043,.057,.061)),1.24,.47,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),material("Pendant cyan glass",(.044,.52,.67),.29,.35),None)
pink = [material("Hot pink dye",(.77*f,.015*f,.184*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([-.31,8.36,-.37])
for i in range(480):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63-.11,8.34+.16*v,.21+.58*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
for i in range(335):
    a = (i%37)*2.4 + random.uniform(-.14,.14)
    x,z = math.cos(a),math.sin(a)
    v = math.sin(3*a)*.76 + random.uniform(-.24,.24)
    coat.lock([tie+.089*np.array([x,z,v]),
               (-1.04+.38*x,8.60+.27*z,-.38+.34*v),
               (-.97+.39*x+.16*v,7.15+.48*v,-.60+.31*z),
               (-.85+.22*z,6.42+.45*v,-.39+.32*x)],
              random.uniform(.005,.021),pink,motion="Curl")
# A diagonal part leaves the iris clear while crossing the outer brow.
for i in range(175):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([scalp(.28+.56*u,.05+.39*u,.006),
               (.21-.42*u,8.49+.14*v,1.63-.28*u),
               (-.61-.36*u,7.91-.33*u,1.73-.62*u+.078*v),
               (-.64-.15*u+.105*v,6.54+.81*u+.21*v,1.22-.38*u)],
              random.uniform(.003,.015),pink[1:],motion="Veil")
# Two curtain layers break the silhouette beside each cheek.
for side in (-1,1):
    for index in range(132):
        row = index % 17 / 16
        spread = random.uniform(-.041,.041)
        arch = .07*math.sin(12*row)
        coat.lock([scalp(side*(.15+.62*row),.23+.36*row,.012),
                   (side*(.35+.44*row),8.83-.38*row,1.58+spread),
                   (side*(.61+.22*row+arch),7.15+.19*row,1.51+spread),
                   (side*(.46+.33*row+2*spread),6.12+.55*row,1.27+.14*row)],
                  random.uniform(.003,.012),pink[1:],motion="Curl")
shade_locks()
export_actor(pink)
