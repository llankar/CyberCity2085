"""Arcade 27, dark ash braid and blue loose strands."""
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

coat.yellow = material("Turquoise tape",(.039,.20,.43))
coat.thread = material("Sea green topstitch",(.041,.125,.23))
coat.outfit(material("Petrol leather",(.016,.029,.042)),1.46,.51,coat.edge,quilted=True)
brass = material("Bronze",(.13,.21,.33),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Raven",(.042*f,.055*f,.076*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([.38,8.22,-.11])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63+.23,8.24+.16*v,.26+.66*math.cos(a)),
               (tie*np.array((-1 if a<0 else 1,1,1)))+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
violet = [material("Blue fibres",(.023*f,.114*f,.25*f),.46)
          for f in (.35,.66,1.0)]
# Interleave three bundles along each tapering guide for the long braids.
for braid in range(1):
    side = -1 if braid else 1
    for index in range(250):
        phase = (index%3)*math.tau/3 + .49*random.uniform(-1,1)
        spread = random.uniform(-.062,.044)
        path = []
        for t in np.linspace(0,1,73):
            radius = .145-.082*t
            core = .19+.095*(index%9)
            twist = math.tau*(4.+.55*braid)*t+phase
            x = side*(.46+(.57+.11*spread)*math.sin(t*math.pi/1.65))
            y = 8.25-(3.06+.22*braid+.2*spread)*t
            z = -.13-(.49+.12*braid)*math.sin(t*math.pi/1.9)
            path.append((x+core*(radius+spread)*math.cos(twist),y,
                         z+core*(radius+spread)*math.sin(twist)))
        strand = tube("Lock",path,random.uniform(.007,.014),
                      random.choice(violet if index%9 < 3 else pink),"Head",True)
        strand["motion"] = "Curl"

# Draw the loose strands away from the face before they taper at the neck.
for side in (-1,1):
    for index in range(108 if side>0 else 54):
        spread = random.uniform(-.071,.071)
        reach = random.uniform(0,1)
        coat.lock([scalp(side*(.62+spread),.21,.015),
                   (side*(.43+.6*spread),8.43,1.55),
                   (side*(.65+spread),6.87,1.55),
                   (side*(.77+.31*reach+spread),5.45+.84*reach,1.19)],
                  random.uniform(.003,.009),violet if index%3 else pink,
                  motion="Curl")
# Soft neck band, separate from the sleeved jacket and neck anatomy.
def band(angle,y):
    return (.62*math.sin(angle),y,.41+.63*math.cos(angle))
coat.panel("Neck band",[[band(a,y) for a in np.linspace(-1.35,1.35,44)]
                       for y in np.linspace(5.36,5.49,10)],coat.edge,.008,"Neck")
shade_locks()
export_actor(pink+violet)
