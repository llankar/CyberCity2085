"""Arcade 09, long violet braids, cyan collar lights and armored jacket."""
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

coat.yellow = material("Turquoise tape",(.23,.044,.43))
coat.thread = material("Sea green topstitch",(.17,.067,.25))
coat.outfit(material("Petrol leather",(.024,.024,.044)),1.52,.46,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Raven",(.029*f,.019*f,.068*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([.56,8.18,-.10])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63+.23,8.24+.16*v,.26+.66*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
violet = [material("Violet fibres",(.29*f,.033*f,.51*f),.46)
          for f in (.35,.66,1.0)]
# Interleave three bundles along each tapering guide for the long braids.
for braid in range(3):
    for index in range(108):
        phase = (index%3)*math.tau/3 + .11*random.uniform(-1,1)
        spread = random.uniform(-.041,.041)
        path = []
        for t in np.linspace(0,1,73):
            radius = (.125-.066*t)*(1-.27*braid)
            twist = math.tau*(4.+.55*braid)*t+phase
            x = .49+.16*braid+(.49+.04*braid)*math.sin(t*math.pi/1.6)
            y = 8.34+.048*braid-(2.71+.20*braid)*t
            z = -.16+(.38+.12*braid)*math.sin(t*math.pi/1.9)
            path.append((x+(radius+spread)*math.cos(twist),y,
                         z+(radius+spread)*math.sin(twist)))
        strand = tube("Lock",path,random.uniform(.005,.012),
                      random.choice(violet if index%9 < 3 else pink),"Head",True)
        strand["motion"] = "Curl"

for sign in (-1,1):
    for index in range(36):
        drift = random.uniform(-.05,.05)
        coat.lock([scalp(sign*(.59+drift),.14,.02),
                   (sign*(.39+drift),8.36,1.51),
                   (sign*(.55+drift),7.11,1.57),
                   (sign*(.39+drift),6.50+.32*random.random(),1.42)],
                  random.uniform(.003,.008),pink,motion="Veil")
beacon = material("Cyan collar bead",(.03,.46,.66),.43)
for side in (-1,1):
    tube("Stud braid collar beacon",[(side*1.12,5.57,.79),
         (side*1.20,5.69,.75),(side*1.28,5.85,.70)],.026,beacon,"Chest")
shade_locks()
export_actor(pink+violet)
