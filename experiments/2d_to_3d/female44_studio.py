"""Arcade 44, braided knot, green tendrils and armored jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_human import export_actor, material, sphere
from studio_necklace import necklace
from studio_groom import shade_locks, undercut

coat.yellow = material("Turquoise tape",(.22,.47,.031))
coat.thread = material("Sea green topstitch",(.096,.23,.041))
coat.outfit(material("Petrol leather",(.029,.049,.043)),1.67,.43,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Raven",(.018*f,.017*f,.033*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([-.56,8.14,.11])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63-.23,8.24+.16*v,.26+.66*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
green = [material("Lime fibres",(.105*f,.53*f,.006*f),.46)
         for f in (.35,.66,1.0)]
# Three interleaving bundles spiral around the tie.
knot = np.array([-.76,8.18,-.34])
for index in range(510):
    bundle = index % 3
    radial = random.uniform(-.054,.057)
    drift = random.uniform(-.15,.15)
    path = []
    for t in np.linspace(0,1,25):
        a = math.tau*t+drift
        twist = 5*a+bundle*math.tau/3
        radius = .28+.069*math.cos(twist)+radial
        path.append(knot+np.array((radius*math.cos(a),radius*math.sin(a),
                                   .085*math.sin(twist)+radial)))
    coat.tube("Lock",path,random.uniform(.006,.013),
              random.choice(green if index%11==0 else pink),"Head",True)

for index in range(290):
    phase = random.uniform(0,math.tau)
    drift = random.uniform(-.08,.08)
    rim = knot+np.array((.23*math.cos(phase),.24*math.sin(phase),drift))
    coat.lock([tie,rim+(0,.14,-.27),rim+(0,-.078,-.23),
               knot+(drift,0,-.15)],random.uniform(.006,.016),pink)
for sign in (-1,1):
    for index in range(76):
        drift = random.uniform(-.053,.053)
        coat.lock([scalp(sign*(.59+drift),.14,.02),
                   (sign*(.39+drift),8.36,1.51),
                   (sign*(.61+drift),7.11,1.56+.07*sign),
                   (sign*(.39+drift),6.50+.32*random.random(),1.42+.1*sign)],
                  random.uniform(.003,.012),green if index%4 else pink,motion="Veil")
shade_locks()
export_actor(pink)
