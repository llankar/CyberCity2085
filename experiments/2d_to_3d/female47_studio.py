"""Arcade 47, swept black high tie and cyan rain jacket trim."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Charcoal webbing", (.040,.052,.059))
coat.thread = material("Cool grey topstitch", (.060,.128,.145))
coat.outfit(material("Black rainproof laminate", (.013,.029,.035)),
            1.59, .48, coat.edge, quilted=True)
blue = material("Cyan radio inlay", (.049,.50,.70), .34,.57)
metal = material("Black anodized plate", (.052,.077,.089), .42,.71)
for side in (-1,1):
    tube("Cyan collar seam", [(side*.70,5.30,1.11),(side*.92,5.50,1.05),
                              (side*1.18,5.75,.95),(side*1.35,6.03,.66)],
         .021,blue,"Chest")
x,y,z=coat.chest(.66,4.76,.17)
sphere("Stud collar radio",(x,y,z),(.11,.189,.042),metal,None)
for offset in (.03,.087):
    tube("Stud radio trim",[(x-.065,y+offset,z+.032),(x+.065,y+offset,z+.032)],
         .013,blue,"Chest")

hair = [material("Blue black hair", (.016*f, .022*f, .030*f))
        for f in (.35, .59, .83, 1.13, 1.53)]
scalp = undercut(coat.tree, hair, feather=True, close_sides=True)
bun = np.array([.03,8.34,-.67])
for _ in range(610):
    a = random.uniform(-math.pi, math.pi)
    spread = random.uniform(-1, 1)
    coat.lock([scalp(a, random.uniform(.01, .59), .007),
               scalp(a, .60, .112 + .05*spread),
               (.53*math.sin(a)-.11, 8.32+.09*spread, .62*math.cos(a)),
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

for side, count in ((-1, 78), (1, 118)):
    for _ in range(count):
        u = random.random()
        noise = random.uniform(-.041, .041)
        coat.lock([scalp(side*(.15+.43*u), .14+.35*u, .013),
                   (side*(.34+.31*u), 8.27-.24*u, 1.44+noise),
                   (side*(.56+.17*u), 7.46-.31*u, 1.60+noise),
                   (side*(.57+.31*u+noise), 6.46+.76*u+noise, 1.25+.23*u)],
                  random.uniform(.002, .0065), hair[1:], motion="Curl")

shade_locks()
export_actor(hair)
