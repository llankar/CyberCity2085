"""Arcade 31, swept mauve ponytail, field headset and yellow armor trim."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Amber equipment webbing", (.65, .34, .018))
coat.thread = material("Grey field topstitch", (.109, .105, .094))
coat.outfit(material("Carbon ballistic textile", (.026, .029, .033)),
            1.53, .49, coat.edge, quilted=True)

shell = material("Graphite headset shell", (.026, .047, .057), .34, .51)
pad = material("Ear cushion", (.025, .030, .034), .86)
ring = material("Headset teal alloy", (.060, .19, .23), .50, .58)
brass = material("Amber headset rivet", (.57, .327, .039), .31, .62)
sphere("Headset ear cushion", (.77, 6.96, .53), (.124, .334, .26), pad, "Head")
sphere("Headset ear shell", (.898, 6.96, .51), (.15, .31, .235), shell, "Head")
tube("Headset octagonal rim", [(1.025, 6.96+.237*math.sin(a), .51+.175*math.cos(a))
                              for a in np.linspace(0, math.tau, 9)], .018, ring, "Head")
tube("Headset yoke", [(.94, 6.98, .51), (1.035, 7.24, .38), (.903, 7.51, .28),
                     (.73, 7.89, .04), (.43, 8.19, -.19)], .052, shell, "Head")
for height in (6.79, 7.13):
    sphere("Ear cup rivet", (1.034, height, .525), (.019, .025, .025), brass, "Head")

hair = [material("Smoky mauve hair", (.31*f, .220*f, .269*f))
        for f in (.30, .49, .71, .90, 1.14)]
scalp = undercut(coat.tree, hair, feather=True, close_sides=True)
tie = np.array([.43, 8.33, -.28])
for _ in range(500):
    u = random.random()
    v = random.uniform(-1, 1)
    angle = -2.72+5.23*u
    coat.lock([scalp(angle, .09+.39*u, .012),
               scalp(angle-.34, .57+.14*u, .086+.036*v),
               (.51+.36*math.sin(angle), 8.33+.14*v, .53*math.cos(angle)),
               tie+.083*v], random.uniform(.005, .012), hair[:4])
sphere("Ponytail fastener", tie, (.16, .15, .14), shell, "Head")
for _ in range(405):
    u = random.random()
    v = random.uniform(-1, 1)
    coat.lock([tie+.066*v, (.79+.22*u, 8.69+.14*v, -.44+.24*u),
               (1.12+.25*u, 7.84+.19*v, -.77+.31*u),
               (.95+.43*u+.10*v, 6.45+.56*u+.14*v, -.46+.38*u)],
              random.uniform(.003, .014), hair, motion="Curl")

for _ in range(360):
    u = random.random()
    v = random.uniform(-1, 1)
    coat.lock([scalp(.22+.39*u, .10+.44*u, .012),
               (-.16-.38*u, 8.46+.085*v, 1.55-.18*u),
               (-.66-.22*u+.064*v, 7.68-.45*u, 1.63-.37*u),
               (-.55-.31*u+.060*v, 6.36+.56*u+.11*v, 1.30-.36*u)],
              random.uniform(.003, .013), hair[1:], motion="Curl")

shade_locks()
export_actor(hair)
