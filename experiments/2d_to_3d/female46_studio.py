"""Arcade 46, platinum hair with rose tips, metal clips and amber armor details."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_necklace import necklace
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Olive equipment webbing", (.34, .27, .075))
coat.thread = material("Amber field topstitch", (.21, .134, .035))
coat.outfit(material("Charcoal field leather", (.038, .044, .042)),
            1.28, .46, coat.edge, quilted=True)

shell = material("Dark titanium fasteners", (.062,.068,.075), .34,.66)
amber = material("Amber hardware accents", (.62,.36,.039), .42,.51)
for i in range(3):
    y = 7.72+.17*i
    x = -.73+.072*i
    points = [(x,y,.51),(x-.053,y+.12,.49),(x+.11,y+.164,.46),
              (x+.162,y+.044,.480),(x,y,.51)]
    tube("Titanium hair clip",points,.028,shell,"Head")
    sphere("Hair clip rivet", (x+.148,y+.053,.499),(.023,.026,.015),amber,"Head")
necklace(coat.tree,shell,label="Stud necklace",height=4.83,width=.78,
         rise_amount=.59,clearance=.006,scale=.82,shoulder_gap=.002)
sphere("Stud amber insignia",coat.chest(-.69,4.76,.14),(.106,.13,.033),amber,None)

hair = [material("Platinum hair", (.59*f,.53*f,.46*f))
        for f in (.30, .49, .71, .90, 1.14)]
scalp = undercut(coat.tree, hair, feather=True, close_sides=True)
tie = np.array([-.31, 8.27, -.39])
for _ in range(500):
    u = random.random()
    v = random.uniform(-1, 1)
    angle = -2.72+5.23*u
    coat.lock([scalp(angle, .09+.39*u, .012),
               scalp(angle-.34, .57+.14*u, .086+.036*v),
               (-.31+.46*math.sin(angle), 8.29+.14*v, .49*math.cos(angle)),
               tie+.083*v], random.uniform(.005, .012), hair[:4])
sphere("Ponytail fastener", tie, (.16, .15, .14), shell, "Head")
for _ in range(405):
    u = random.random()
    v = random.uniform(-1, 1)
    coat.lock([tie+.066*v, (-.70-.22*u, 8.62+.14*v, -.40+.24*u),
               (-1.03-.25*u, 7.85+.19*v, -.68+.31*u),
               (-.87-.34*u+.10*v, 6.23+.59*u+.14*v, -.43+.38*u)],
              random.uniform(.003, .014), hair, motion="Curl")

for _ in range(280):
    u = random.random()
    v = random.uniform(-1, 1)
    coat.lock([scalp(.22+.39*u, .10+.44*u, .012),
               (.18+.41*u, 8.41+.085*v, 1.52-.18*u),
               (.64+.17*u+.064*v, 7.51-.45*u, 1.59-.33*u),
               (.55+.26*u+.060*v, 6.35+.59*u+.11*v, 1.30-.36*u)],
              random.uniform(.003, .013), hair[1:], motion="Curl")

rose = [material("Rose ends",(.49*f,.115*f,.260*f)) for f in (.31,.58,.82,1.04)]
for _ in range(164):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([(-.96-.19*u,7.80+.19*v,-.44-.17*u),
               (-1.09-.24*u,7.18+.16*v,-.56+.07*u),
               (-.95-.26*u,6.70+.19*v,-.45+.13*u),
               (-.87-.34*u+.10*v,6.19+.57*u+.11*v,-.39+.31*u)],
              random.uniform(.003,.011),rose,motion="Curl")
shade_locks()
export_actor(hair+rose)
