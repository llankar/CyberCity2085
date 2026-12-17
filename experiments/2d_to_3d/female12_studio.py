"""Arcade 12, auburn braids, cyan headset and teal armored jacket."""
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

coat.yellow = material("Turquoise tape",(.83,.56,.035))
coat.thread = material("Sea green topstitch",(.16,.29,.11))
coat.outfit(material("Petrol leather",(.023,.081,.079)),1.66,.47,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Raven",(.098*f,.036*f,.021*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([-.36,8.19,-.10])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63+.23,8.24+.16*v,.26+.66*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
violet = [material("Copper fibres",(.29*f,.088*f,.042*f),.46)
          for f in (.35,.66,1.0)]
# Interleave three bundles along each tapering guide for the long braids.
for braid in range(3):
    for index in range(126):
        phase = (index%3)*math.tau/3 + .28*random.uniform(-1,1)
        spread = random.uniform(-.062,.044)
        path = []
        for t in np.linspace(0,1,73):
            radius = (.102-.055*t)*(1-.22*braid)
            core = .12 if index%7 < 2 else 1.0
            twist = math.tau*(4.+.55*braid)*t+phase
            x = -.36-.15*braid-(.28+.03*braid)*math.sin(t*math.pi/1.6)
            y = 8.35+.048*braid-(2.37+.20*braid)*t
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
shell = material("Comms shell",(.013,.029,.035),.38,.55)
pad = material("Comms pad",(.017,.041,.045),.76)
lens = material("Cyan optics",(.019,.60,.59),.34)
sphere("Stud comms pad",(.78,6.70,.57),(.14,.28,.22),pad,"Head")
sphere("Stud comms shell",(.91,6.70,.59),(.13,.25,.20),shell,"Head")
for radius in (.135,.181):
    tube("Stud headphone trim",[(1.013,6.70+radius*math.sin(a),.59+radius*.8*math.cos(a))
                                for a in np.linspace(0,math.tau,48)],
         .011,lens,"Head")
tube("Stud comms arm",[(.92,6.86,.50),(.88,7.23,.43),(.79,7.60,.39),
                      (.55,7.99,.24)],.051,shell,"Head")
shade_locks()
export_actor(pink+violet)
