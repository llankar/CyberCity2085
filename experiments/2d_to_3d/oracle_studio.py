"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, tube, steel
from studio_groom import shade_locks, undercut
from studio_outerwear import lock, outfit, tree

olive = material("Oilskin",(.116,.115,.065))
outfit(olive,1.59,.49,material("Lining",(.049,.064,.054)))
for sign in (-1,1):
    tube("Stud hoop",[(sign*(.762+.058*math.cos(a)),6.52+.079*math.sin(a),.38)
                       for a in np.linspace(0,math.tau,36)],.011,steel,"Head")

dark = [material("Charcoal",(.026*f,.021*f,.019*f)) for f in (.38,.65,.95,1.41,2.4)]
scalp = undercut(tree,dark,close_sides=True,feather=True)
# Short swept bundles, longer at the forehead. Roots and tips follow
# the sculpt so the cut remains closed during the listening turn.
for i in range(493):
    u = random.uniform(-1,1)
    v = random.uniform(-1,1)
    spread = abs(u)
    side = -1 if u < 0 else 1
    tuft = math.sin(17*u)
    path = []
    for t in np.linspace(0,1,25):
        arch = math.sin(math.pi*t)
        h = .033+.021*v+.22*t+(.87-.49*spread+.056*math.sin(26*u+3*t))*arch
        a = side*(.53*spread+(math.pi-1.36*spread)*t)
        a += .15*math.sin(18*u+5*t)*arch
        x,y,z = scalp(a,h,.012+(.133+.047*v+.05*tuft)*arch*(1-.79*spread))
        wave = arch*math.sin(math.tau*t+u)
        path.append((x-.11*wave+.026*v,y+.105*arch*(1-t),z+.066*wave))
    # The projected paths inherit small changes of slope from the scalp
    # triangles. Relax only the exposed lengths, keeping both ends fixed.
    strand = np.asarray(path)
    for _ in range(3):
        strand[2:-2] = .25*strand[1:-3]+.5*strand[2:-2]+.25*strand[3:-1]
    tube("Lock",strand,random.uniform(.006,.018),random.choice(dark),"Head",True)

for i in range(255):
    u = random.uniform(-1,1)
    v = random.uniform(-1,1)
    x = .47*u
    depth = 1.41-.34*u*u
    # Offset the roots and sweep each tuft sideways from its own part.
    # The tips return over the crown, away from the single loose curl.
    bend = .13*math.sin(14*u+.29*v)
    crest = 8.39-.36*u*u+.092*v+.14*math.sin(17*u)
    sweep = .12*(1-u*u)
    lock([(x,7.58+.052*v+.03*math.sin(11*u),depth-.068),
          (x-.24+bend-sweep,crest,depth+.20+.51*bend),
          (x+.18-bend-sweep,crest+.051,.69),
          (x+.067*v,7.87-.22*u*u,.24)],random.uniform(.005,.017),dark)
for i in range(72):
    x = random.uniform(-.53,.49)
    offset = random.uniform(-.1,.1)
    lock([(x,7.63,1.3-.46*x*x),(x-.29,8.48+offset,1.6-.41*x*x),
          (x+.18,8.42+offset,.63),(x,7.91,.37)],.005,dark)
for i in range(12):
    x = random.uniform(.13,.21)
    lock([(x,7.91,1.3),(x+.18,7.81,1.47),(x+.10,7.62,1.56),
          (x-.06,7.32+random.random()*.15,1.48)],.004,dark,motion="Curl")
# Carry the front sweep back over the crown. The outer locks part on
# either side of the scalp pole, leaving daylight beneath their arch.
for i in range(84):
    u = random.uniform(-1,1)
    x = .255*u
    crest = 8.53-.15*u*u+random.uniform(-.118,.046)
    lock([(x-.05,7.88,1.12-.12*u*u),
          (x-.145,crest+.092,1.04),
          (x+.18,crest,.36),
          (x+.115,7.89-.08*u*u,.015)],random.uniform(.009,.018),dark[:4])
# Fine charcoal tufts break the top contour under the cool rim light.
rng = random.Random(1607)
for i in range(52):
    offset = rng.uniform(-.035,.035)
    u = (i%9)/8
    x = -.4+.79*u+offset
    side = math.sin(13*u)
    height = 8.53+.09*side+offset*2
    lock([(x,7.7,1.22-.26*u),
          (x-.31+.15*side,height+.05,1.51-.32*u),
          (x+.13,height,.49+.15*side),
          (x+.18,7.86,.28)],rng.uniform(.002,.005),dark[1:])
# Break the silhouette with a curled return at the temple. Keep the
# roots in the forelock so the side view never exposes a detached tip.
for _ in range(34):
    spread = rng.uniform(-.053,.053)
    lock([(-.22+spread,7.97,1.23),
          (-.58+spread,8.20+spread,1.34),
          (-.74+spread,7.82+spread,1.24),
          (-.57+spread,7.48+rng.uniform(-.09,.18),1.11)],
         rng.uniform(.0016,.0048),dark[1:])
shade_locks()
export_actor(dark)
