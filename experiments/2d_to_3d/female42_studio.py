"""Arcade 42, two-tone cropped sweep, stereo comms and draped teal scarf."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Acid yellow field straps", (.63,.57,.014))
coat.thread = material("Teal shell stitching", (.041,.193,.19))
coat.outfit(material("Teal covered armor", (.025,.085,.089)),
            .96, .44, coat.edge, quilted=True)

textile = material("Teal neck scarf cloth", (.028,.166,.155), .88)
binding = material("Scarf braided edge", (.017,.095,.102), .83)
for i in range(3):
    rows = []
    for t in np.linspace(0,1,13):
        row = []
        for a in np.linspace(-1.88,1.88,65):
            fold = math.sin(7*a+.89*i) * math.sin(math.pi*t)
            spread = .77 + .098*i + .043*fold
            y = 5.51-i*.225-.34*math.cos(a)+.21*t+.058*math.sin(3*a+.79*i)
            z = .31+(.81+.114*i)*math.cos(a)+.051*fold
            row.append((spread*math.sin(a),y,z))
        rows.append(row)
    coat.panel("Scarf overlapping fold", rows, textile, .010, "Chest")
    tube("Scarf rolled binding", rows[-1], .026,binding,"Chest")

shell = material("Black comms shell", (.032,.047,.061), .39,.58)
light = material("Cyan radio inlay", (.049,.45,.61), .33,.42)
for side in (-1,1):
    sphere("Ear cup pad",(side*.755,6.99,.51),(.11,.281,.187),coat.edge,"Head")
    sphere("Comms cup",(side*.873,6.99,.49),(.128,.253,.163),shell,"Head")
    tube("Radio cup accent",[(side*.990,6.99+.202*math.sin(a),.49+.122*math.cos(a))
                             for a in np.linspace(0,math.tau,39)],.016,light,"Head")
tube("Comms crown band",[(.899*math.cos(a),6.91+1.50*math.sin(a),.28)
                        for a in np.linspace(0,math.pi,53)],.037,shell,"Head")

dark = [material("Dark roots",(.036*f,.051*f,.051*f)) for f in (.35,.62,.86,1.05)]
teal = [material("Turquoise hair",(.072*f,.39*f,.37*f)) for f in (.35,.59,.81,1.11)]
rose = [material("Magenta hair",(.57*f,.055*f,.29*f)) for f in (.35,.59,.81,1.11)]
scalp = undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(510):
    u = random.random()
    v = random.uniform(-1,1)
    a = -.85+2.22*u
    coat.lock([scalp(a,.043+.35*u,.018),
               (.17+.52*u,8.42+.20*v,.98+.47*(1-u)),
               (.47+.38*u,8.69+.14*v,.59-.59*u),
               scalp(.38+2.08*u,.56+.21*u,.024)],
              random.uniform(.003,.011),rose if u < .36 else teal)
for _ in range(220):
    u = random.random()
    v = random.uniform(-1,1)
    coat.lock([scalp(-.68+.37*u,.15+.46*u,.018),
               (-.40-.26*u,8.46+.085*v,1.55-.24*u),
               (-.72-.16*u+.071*v,7.63-.37*u,1.57-.29*u),
               (-.62-.32*u+.058*v,6.81+.50*u+.13*v,1.39-.35*u)],
              random.uniform(.0028,.009),rose[1:],motion="Curl")
shade_locks()
export_actor(dark+teal+rose)
