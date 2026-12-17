"""Arcade 21, blonde ponytail and stereo headset."""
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

coat.yellow = material("Turquoise tape",(.83,.45,.028))
coat.thread = material("Sea green topstitch",(.23,.16,.056))
coat.outfit(material("Petrol leather",(.027,.031,.042)),1.65,.43,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Ash blonde",(.55*f,.44*f,.30*f)) for f in (.13,.3,.56,.81,1.22)]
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
for i in range(540):
    a = (i%37)*2.4 + random.uniform(-.14,.14)
    x,z = math.cos(a),math.sin(a)
    v = math.sin(3*a)*.76 + random.uniform(-.24,.24)
    coat.lock([tie+.089*np.array([x,z,v]),
               (-1.57+.45*x,8.98+.49*z,-.13+.39*v),
               (-.61+.56*x+.16*v,6.62+.58*v,-.43+.4*z),
               (-1.13+.39*z,6.12+.55*v,-.64+.47*x)],
              random.uniform(.005,.021),pink,motion="Curl")
# A diagonal part leaves the iris clear while crossing the outer brow.
for i in range(390):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([scalp(.28+.56*u,.05+.39*u,.006),
               (.12-.29*u,8.68+.14*v,1.69-.36*u),
               (-.61-.36*u,7.91-.33*u,1.73-.62*u+.078*v),
               (-.55-.24*u+.055*v,6.93+.63*u+.24*v,1.16-.58*u)],
              random.uniform(.003,.015),pink[1:],motion="Veil")
cup = material("Brushed comms",(.19,.21,.23),.37,.7)
pad = material("Headset padding",(.021,.025,.031),.8)
hub = material("Headset hub",(.39,.42,.46),.42,.59)
for side in (-1,1):
    sphere("Stud headset pad",(side*.778,6.79,.57),(.14,.29,.232),pad,"Head")
    sphere("Stud headset cup",(side*.914,6.81,.59),(.13,.248,.197),cup,"Head")
    sphere("Stud headset hub",(side*1.039,6.81,.59),(.018,.082,.077),hub,"Head")
    tube("Stud headset rim",[(side*1.007,6.81+.184*math.sin(a),.59+.157*math.cos(a))
                             for a in np.linspace(0,math.tau,48)],.018,hub,"Head")
tube("Stud headset support",[(.93*math.cos(a),6.95+1.48*math.sin(a),.36)
                             for a in np.linspace(0,math.pi,61)],.047,pad,"Head")
for strand in range(40):
    spread = random.uniform(-.041,.041)
    coat.lock([scalp(.45+spread,.18,.017),(.52,8.02,1.62+spread),
               (.51+spread,7.11,1.49),(.51+spread,6.52+.37*random.random(),1.44)],
              .005,pink,motion="Veil")
shade_locks()
export_actor(pink)
