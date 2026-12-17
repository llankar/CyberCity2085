"""Arcade 19, swept violet braid, high neck band and olive harness."""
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

coat.yellow = material("Turquoise tape",(.27,.19,.087))
coat.thread = material("Sea green topstitch",(.18,.067,.25))
coat.outfit(material("Petrol leather",(.031,.029,.052)),1.43,.44,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Raven",(.059*f,.023*f,.081*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([.38,8.22,-.11])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63+.23,8.24+.16*v,.26+.66*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
violet = [material("Violet fibres",(.20*f,.039*f,.31*f),.46)
          for f in (.35,.66,1.0)]
# Interleave three bundles along each tapering guide for the long braids.
for braid in range(1):
    for index in range(260):
        phase = (index%3)*math.tau/3 + .49*random.uniform(-1,1)
        spread = random.uniform(-.062,.044)
        path = []
        for t in np.linspace(0,1,73):
            radius = .164-.114*t
            core = .19+.095*(index%9)
            twist = math.tau*(4.+.55*braid)*t+phase
            x = .37+(.71+.2*spread)*math.sin(t*math.pi/1.75)
            y = 8.56-(3.69+.22*spread)*t
            z = -.13-(.49+.12*braid)*math.sin(t*math.pi/1.9)
            path.append((x+core*(radius+spread)*math.cos(twist),y,
                         z+core*(radius+spread)*math.sin(twist)))
        strand = tube("Lock",path,random.uniform(.007,.014),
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
# Soft neck band with a violet seam over the fitted base layer.
collar = material("Midnight neck band",(.018,.014,.032),.61)
seam = material("Violet edge",(.11,.037,.20),.52)
def throat(angle,y,lift):
    return (.64*math.sin(angle),y,.41+.65*math.cos(angle)+lift)
rows = [[throat(a,y,0) for a in np.linspace(-1.28,1.28,48)]
        for y in np.linspace(5.18,5.55,14)]
coat.panel("Neck band",rows,collar,.009,"Neck")
tube("Neck band seam",[throat(t,5.54,.034) for t in np.linspace(-1.28,1.28,51)],
     .013,seam,"Neck")
shade_locks()
export_actor(pink+violet)
