"""Arcade 36, platinum side sweep, round ear assembly and amber trim."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace

coat.yellow = material("Amber shoulder webbing", (.57,.32,.034))
coat.thread = material("Dark amber jacket stitching", (.21,.14,.064))
coat.outfit(material("Carbon field hide", (.032,.031,.034)),
            1.49, .49, material("Grey collar lining", (.043,.056,.061)), quilted=True)
steel = material("Necklace burnished steel", (.22,.23,.26), .34,.72)
necklace(coat.tree, steel, label="Stud steel necklace", height=4.86, width=.74,
         rise_amount=.59, clearance=.005, scale=.83, shoulder_gap=.002)
sphere("Stud necklace clasp", coat.chest(0,4.81,.067), (.049,.060,.028), steel, None)

hair = [material("Platinum fiber", (.53*f,.50*f,.43*f))
        for f in (.30,.50,.66,.85,1.13)]
scalp = undercut(coat.tree,hair,feather=True)
for _ in range(510):
    u = random.random()
    v = random.uniform(-1,1)
    angle = -math.pi+2*math.pi*u
    side = math.sin(angle)
    depth = math.cos(angle)
    coat.lock([scalp(angle,.63+.24*u,.012),
               (.78*side,8.31+.092*v,.52+1.00*depth),
               (.94*side,7.65-.15*abs(side),.44+.94*depth+.09*v),
               (.80*side+.041*v,6.48+.38*depth+.13*v,.36+.65*depth)],
              random.uniform(.003,.012),hair[:4],motion="Curl")
for side in (-1,1):
    for _ in range(330 if side < 0 else 75):
        u = random.random()
        v = random.uniform(-1,1)
        coat.lock([scalp(side*(.10+.47*u),.17+.54*u,.012),
                   (side*(.29+.48*u),8.43-.12*u+.093*v,1.60-.44*u),
                   (side*(.59+.25*u),7.52-.47*u,1.70-.49*u+.03*v),
                   (side*(.55+.28*u+.054*v),5.92+.83*u+.13*v if side < 0 else 7.52+.21*u,1.32-.46*u)],
                  random.uniform(.0028,.0095),hair[1:],motion="Curl")
chrome = material("Earpiece chrome", (.30,.32,.35), .29,.68)
rubber = material("Earpiece gasket", (.018,.025,.031), .68)
status = material("Comm status blue", (.043,.37,.57), .40,.48)
sphere("Comms earring mount", (.83,6.69,.48),(.094,.236,.153),rubber,"Head")
tube("Comms earring ring", [(.912,6.64+.193*math.sin(a),.48+.134*math.cos(a))
                          for a in np.linspace(0,math.tau,44)], .028,chrome,"Head")
tube("Stud blue sleeve indicator", [coat.chest(.66,4.59,.18),coat.chest(.66,4.76,.18)],
     .023,status,"Chest")
shade_locks()
export_actor(hair)
