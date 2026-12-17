"""Arcade 48. Fluorescent storm shell and upturned crest."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

lime = material("Acid nylon",(.39,.55,.009),.47)
charcoal = material("Storm facing",(.013,.029,.031),.5)


def rescue_strap(side, shell, saddle, fold):
    rows = [[saddle(u,t,.126) for u in np.linspace(.27,.57,24)]
            for t in np.linspace(.09,.98,75)]
    coat.panel("Webbing",rows,coat.edge,.008,coat.shoulder,reverse=side>0)
    for i in (2,21):
        tube("Tape seam",[r[i] for r in rows],.007,coat.thread,coat.shoulder)
    for t in (.76,.84):
        tube("Buckle",[saddle(u,t,.163) for u in np.linspace(.26,.58,20)],
             .034,coat.steel,coat.shoulder)
    lapel = [[shell(u,t,.087) for u in np.linspace(0,.14,18)]
             for t in np.linspace(.39,.97,44)]
    coat.panel("Lapel blade",lapel,charcoal,.009,reverse=side<0)
    tube("Welt",[fold(u,1,.04) for u in np.linspace(0,.82,48)],.038,coat.edge,coat.torso)


coat.outfit(lime,1.59,.195,charcoal,lapels=rescue_strap)
ink = [material("Cinder tips",(.015*f,.018*f,.021*f)) for f in (.35,.6,.87,1.2,1.75)]
scalp = undercut(coat.tree,ink,feather=True,close_sides=True)
for _ in range(148):
    a=random.uniform(-1.06,1.06)
    t=random.uniform(.024,.68)
    height=random.uniform(.29,.54)*(1-.55*a*a)
    x,y,z=scalp(a,t,.006)
    lean=random.uniform(-.135,.145)
    for i in range(9):
        j=random.uniform(-.04,.04)
        coat.lock([scalp(a+j,t+.016*i,.006),
                   (x+j,y+height*.48,z+.08),
                   (x+lean*.52+j,y+height*.83,z+.15),
                   (x+lean+j*.25,y+height+j,z+.09)],
                  random.uniform(.004,.012),ink,motion="Sweep")
shade_locks()
export_actor(ink)
