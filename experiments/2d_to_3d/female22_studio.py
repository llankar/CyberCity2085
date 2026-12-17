"""Arcade 22, pink ponytail and illuminated collar."""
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

coat.yellow = material("Turquoise tape",(.64,.39,.025))
coat.thread = material("Sea green topstitch",(.035,.24,.21))
coat.outfit(material("Petrol leather",(.022,.062,.060)),1.72,.45,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.59,.062),(.048,.092,.03),brass,None)
pink = [material("Ash blonde",(.62*f,.61*f,.50*f)) for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,pink,feather=True,close_sides=True)

# Fan the roots from the hairline into a single high tie.
tie = np.array([.52,8.04,-.16])
for i in range(740):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    start = random.uniform(.01,.58)
    coat.lock([scalp(a,start,.006),scalp(a,.62,.103+.053*v),
               (math.sin(a)*.63+.23,8.24+.16*v,.26+.66*math.cos(a)),
               tie+.08*v],random.uniform(.006,.016),pink[:4])
sphere("Tie",tie,(.172,.152,.175),coat.edge,"Head")
tail = [material("Pink tail",(.48*f,.064*f,.29*f))
        for f in (.35,.65,.95,1.25)]
for i in range(540):
    a = (i%37)*2.4 + random.uniform(-.14,.14)
    x,z = math.cos(a),math.sin(a)
    v = math.sin(3*a)*.76 + random.uniform(-.24,.24)
    coat.lock([tie+.089*np.array([x,z,v]),
               (1.40+.41*x,8.67+.40*z,-.29+.36*v),
               (.96+.44*x+.16*v,6.89+.48*v,-.52+.37*z),
               (1.28+.28*z,5.63+.49*v,-.64+.40*x)],
              random.uniform(.005,.021),tail,motion="Curl")
# A diagonal part leaves the iris clear while crossing the outer brow.
for i in range(390):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([scalp(.28+.56*u,.05+.39*u,.006),
               (.12-.29*u,8.68+.14*v,1.69-.36*u),
               (-.61-.36*u,7.91-.33*u,1.73-.62*u+.078*v),
               (-.55-.24*u+.055*v,6.93+.63*u+.24*v,1.16-.58*u)],
              random.uniform(.003,.015),pink[1:],motion="Veil")
cup = material("Brushed comms",(.016,.028,.029),.37,.7)
pad = material("Headset padding",(.021,.025,.031),.8)
hub = material("Headset hub",(.083,.18,.16),.42,.59)
for side in (1,):
    sphere("Stud headset pad",(side*.778,6.79,.57),(.14,.29,.232),pad,"Head")
    sphere("Stud headset cup",(side*.914,6.81,.59),(.13,.248,.197),cup,"Head")
    sphere("Stud headset hub",(side*1.039,6.81,.59),(.018,.082,.077),hub,"Head")
    tube("Stud headset rim",[(side*1.007,6.81+.184*math.sin(a),.59+.157*math.cos(a))
                             for a in np.linspace(0,math.tau,48)],.018,hub,"Head")
tube("Stud headset support",[(.93*math.cos(a),6.95+1.48*math.sin(a),.36)
                             for a in np.linspace(0,math.pi,61)],.047,pad,"Head")
# Cyan bars follow the front arc of the neck module.
beacon = material("Cyan bars",(.016,.64,.54),.31)
def module(angle,y,offset):
    return (.73*math.sin(angle),y,.41+(.66+offset)*math.cos(angle))
coat.panel("Collar module",[[module(a,y,0) for a in np.linspace(-1.36,1.36,52)]
                            for y in np.linspace(5.15,5.45,12)],pad,.012,"Neck")
for start,stop in [(-1.24,-.39),(-.28,.28),(.39,1.24)]:
    tube("Stud braid collar beacon",[module(a,5.30,.064)
         for a in np.linspace(start,stop,29)],.024,beacon,"Neck")
shade_locks()
export_actor(pink+tail)
