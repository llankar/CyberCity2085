"""Arcade 33, dark slick back and pink seam tracer."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Warm graphite webbing", (.061,.046,.054))
coat.thread = material("Magenta topstitch", (.34,.047,.175))
coat.outfit(material("Black plum coated leather", (.046,.029,.048)),
            1.52, .54, coat.edge)
violet = material("Neon magenta lapel piping",(.63,.026,.29),.34,.53)
shader = violet.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (.61,.007,.21,1)
shader.inputs["Emission Strength"].default_value = .85
for side in (-1,1):
    points = [coat.chest(side*x,y,lift) for x,y,lift in (
        (.75,5.02,.52),(.84,5.13,.53),(.94,5.09,.54),
        (1.03,5.23,.57),(1.14,5.18,.57),
    )]
    tube("Pink oscillation shoulder tracer",points,.024,violet,"Chest")

dark=[material("Dark aubergine fibers",(.053*f,.040*f,.061*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.27-.23*u*u+.09*v+.063*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
shade_locks()
export_actor(dark)
