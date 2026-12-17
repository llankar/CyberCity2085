"""Arcade 30, swept black bun, ear implant and petrol field jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Olive webbing", (.25, .28, .089))
coat.thread = material("Petrol topstitch", (.037, .115, .121))
coat.outfit(material("Petrol waxed field leather", (.017, .039, .048)),
            1.48, .48, coat.edge, quilted=True)
implant = material("Black ceramic", (.014, .039, .045), .34, .48)
copper = material("Patinated copper", (.24, .104, .053), .38, .65)
sphere("Ear implant", (-.765, 7.106, .14), (.105, .19, .145), implant, "Head")
tube("Ear implant circuit", [(-.855, 7.225, .18), (-.868, 7.095, .245),
                            (-.836, 6.978, .21)], .017, copper, "Head")

hair = [material("Blue black hair", (.016*f, .022*f, .030*f))
        for f in (.35, .59, .83, 1.13, 1.53)]
scalp = undercut(coat.tree, hair, feather=True, close_sides=True)
bun = np.array([-.22, 8.21, -.66])
for _ in range(610):
    a = random.uniform(-math.pi, math.pi)
    spread = random.uniform(-1, 1)
    coat.lock([scalp(a, random.uniform(.01, .59), .007),
               scalp(a, .60, .112 + .05*spread),
               (.53*math.sin(a)-.11, 8.28+.09*spread, .62*math.cos(a)),
               bun+.10*spread], random.uniform(.006, .016), hair[:4])

sphere("Bun core", bun, (.31, .19, .27), hair[0], "Head")
for index in range(350):
    phase = index*2.4
    spiral = []
    for t in (0., .30, .68, 1.):
        angle = phase + 2.85*t
        radius = .08+.26*math.sin(math.pi*t)
        spiral.append(bun + np.array([radius*math.cos(angle), .19*(1-2*t),
                                      radius*.89*math.sin(angle)]))
    coat.lock(spiral, random.uniform(.007, .017), hair)

for side, count in ((-1, 310), (1, 142)):
    for _ in range(count):
        u = random.random()
        noise = random.uniform(-.041, .041)
        coat.lock([scalp(side*(.15+.43*u), .14+.35*u, .013),
                   (side*(.33+.36*u), 8.28-.23*u, 1.46+noise),
                   (side*(.56+.17*u), 7.46-.31*u, 1.60+noise),
                   (side*(.57+.31*u+noise), 6.46+.76*u+noise, 1.25+.23*u)],
                  random.uniform(.002, .009), hair[1:], motion="Curl")

shade_locks()
export_actor(hair)
