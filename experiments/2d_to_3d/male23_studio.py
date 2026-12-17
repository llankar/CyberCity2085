"""Arcade 23, undercut and angular neon lapel piping."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Dark violet webbing", (.061,.039,.079))
coat.thread = material("Magenta topstitch", (.34,.047,.175))
coat.outfit(material("Aubergine rainproof laminate", (.050,.025,.060)),
            1.45, .55, coat.edge)
violet = material("Neon magenta lapel piping",(.63,.026,.29),.34,.53)
shader = violet.node_tree.nodes.get("Principled BSDF")
shader.inputs["Emission Color"].default_value = (.61,.007,.21,1)
shader.inputs["Emission Strength"].default_value = .85
for x_offset in (0., .080):
    points = [coat.chest(x+x_offset,y,lift) for x,y,lift in (
        (.19,4.52,.40),(.26,4.77,.44),(.43,4.96,.48),
        (.40,5.17,.48),(.57,5.32,.52),(.58,5.51,.51),
        (.63,5.53,.49),
    )]
    tube("Angular neon lapel",points,.016,violet,"Chest")

dark=[material("Dark aubergine fibers",(.053*f,.040*f,.061*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.55-.23*u*u+.09*v+.063*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(8):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
