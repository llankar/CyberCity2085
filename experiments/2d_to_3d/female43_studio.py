"""Arcade 43, side-swept pink ponytail and magenta field jacket details."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Charcoal webbing", (.070, .075, .083))
coat.thread = material("Magenta field topstitch", (.38,.029,.145))
coat.outfit(material("Wet charcoal leather", (.039, .043, .052)),
            1.55, .50, material("Mulberry collar lining", (.081,.023,.056)), quilted=True)

shell = material("Graphite headset shell", (.026, .047, .057), .34, .51)
pad = material("Ear cushion", (.025, .030, .034), .86)
ring = material("Headset teal alloy", (.060, .19, .23), .50, .58)
brass = material("Amber headset rivet", (.57, .327, .039), .31, .62)
sphere("Headset ear cushion", (-.77, 7.03, .51), (.123, .30, .24), pad, "Head")
sphere("Headset ear shell", (-.909, 7.02, .50), (.144, .281, .203), shell, "Head")
tube("Headset chamfered bezel", [(-1.03, 7.02+.231*math.sin(a), .50+.169*math.cos(a))
                                for a in np.linspace(0, math.tau, 13)], .019, ring, "Head")
tube("Headset radio fork", [(-.98, 7.12, .48), (-1.015, 7.32, .40),
                           (-.87, 7.58, .271), (-.70, 7.94, .09)], .046, shell, "Head")
tube("Headset blue cable", [(-.91, 6.99, .61), (-.89, 6.79, .64),
                            (-.79, 6.59, .66)], .014, ring, "Head")
ink = material("Chest unit crest", (.67,.23,.050), .55,.45)
signal = material("Magenta chest indicator", (.71,.039,.183),.35)
x,y,z = coat.chest(-.72,4.76,.14)
sphere("Stud unit patch",(x,y,z),(.165,.173,.055),pad,None)
tube("Stud unit insignia",[(x-.082,y-.04,z+.047),(x,y+.093,z+.055),
                            (x+.082,y-.04,z+.047),(x-.082,y-.04,z+.047)],
     .013,ink,"Chest")
for offset in (0,.056):
    tube("Stud magenta strap indicator",[(x-.107,y+.28+offset,z+.04),
                                        (x+.071,y+.32+offset,z+.05)], .015,signal,"Chest")

hair = [material("Hot pink dye", (.73*f,.019*f,.16*f))
        for f in (.30, .49, .71, .90, 1.14)]
scalp = undercut(coat.tree, hair, feather=True, close_sides=True)
tie = np.array([-.42, 8.17, -.49])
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
    coat.lock([tie+.066*v, (-.97-.31*u, 8.51+.16*v, -.45+.24*u),
               (-1.32-.33*u, 7.46+.33*v, -.75+.31*u),
               (-1.04-.37*u+.23*v, 6.11+.53*u+.20*v, -.51+.38*u)],
              random.uniform(.003, .014), hair, motion="Curl")

for _ in range(280):
    u = random.random()
    v = random.uniform(-1, 1)
    coat.lock([scalp(.22+.39*u, .10+.44*u, .012),
               (.18+.41*u, 8.41+.085*v, 1.52-.18*u),
               (.64+.17*u+.064*v, 7.51-.45*u, 1.59-.33*u),
               (.51+.28*u+.095*v, 6.03+.70*u+.15*v, 1.30-.36*u)],
              random.uniform(.003, .013), hair[1:], motion="Curl")

shade_locks()
export_actor(hair)
