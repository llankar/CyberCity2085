"""Arcade 41, lilac tied hair, left radio headset and gold shoulder armor."""
import math
import random
import sys
from pathlib import Path

import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Gold equipment webbing", (.78, .43, .020))
coat.thread = material("Amber field topstitch", (.26, .13, .021))
coat.outfit(material("Black sheathed ballistic textile", (.027, .031, .031)),
            1.44, .47, coat.edge, quilted=True)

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
coating = material("Gold ceramic shoulders", (.62, .32, .037), .38, .58)
for item in bpy.context.scene.objects:
    if item.type == "MESH" and item.name.startswith(("Shoulder shell", "Shoulder crest")):
        item.data.materials[0] = coating

hair = [material("Lilac hair dye", (.44*f, .25*f, .41*f))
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

shade_locks()
export_actor(hair)
