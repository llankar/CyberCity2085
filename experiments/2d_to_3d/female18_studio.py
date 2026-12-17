"""Arcade 18, crimson ponytail and brushed-steel headset."""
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

coat.yellow = material("Turquoise tape",(.32,.132,.045))
coat.thread = material("Sea green topstitch",(.16,.085,.046))
coat.outfit(material("Petrol leather",(.023,.037,.046)),1.56,.46,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Crimson",(.59*f,.019*f,.038*f)) for f in (.13,.3,.56,.81,1.22)]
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
               (-1.50+.32*z,5.16+.61*v,-.46+.47*x)],
              random.uniform(.005,.021),pink,motion="Curl")
# A diagonal part leaves the iris clear while crossing the outer brow.
for i in range(390):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([scalp(.28+.56*u,.05+.39*u,.006),
               (.12-.29*u,8.68+.14*v,1.69-.36*u),
               (-.61-.36*u,7.91-.33*u,1.73-.62*u+.078*v),
               (-.55-.24*u+.055*v,6.45+.99*u+.24*v,1.16-.58*u)],
              random.uniform(.003,.015),pink[1:],motion="Veil")
cup = material("Brushed comms",(.19,.21,.23),.37,.7)
pad = material("Headset padding",(.021,.025,.031),.8)
hub = material("Headset hub",(.39,.42,.46),.42,.59)
sphere("Stud headset pad",(-.778,6.70,.57),(.14,.29,.232),pad,"Head")
sphere("Stud headset cup",(-.914,6.72,.59),(.13,.248,.197),cup,"Head")
sphere("Stud headset hub",(-1.039,6.72,.59),(.018,.082,.077),hub,"Head")
tube("Stud headset rim",[(-1.007,6.72+.184*math.sin(a),.59+.157*math.cos(a))
                         for a in np.linspace(0,math.tau,48)],.018,hub,"Head")
tube("Stud headset support",[(-.88,6.9,.45),(-.83,7.29,.40),(-.76,7.74,.35),
                             (-.57,8.12,.25)],.042,cup,"Head")
for strand in range(40):
    spread = random.uniform(-.041,.041)
    coat.lock([scalp(.45+spread,.18,.017),(.52,8.02,1.62+spread),
               (.51+spread,7.11,1.49),(.51+spread,6.52+.37*random.random(),1.44)],
              .005,pink,motion="Veil")
shade_locks()
export_actor(pink)
