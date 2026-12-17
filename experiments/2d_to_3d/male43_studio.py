"""Arcade 43. Swept black hair and leather biker jacket with notched lapels."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

coat.thread = material("Magenta topstitch", (.34,.047,.175))
hide = material("Oxblood leather", (.065,.025,.042),.38)
piping = material("Hot pink welt",(.57,.006,.173),.32,.36)
lining = material("Mulberry satin",(.21,.006,.083),.42)


def biker(side, shell, saddle, fold):
    # The lower point of the notch folds out over the breast.
    rows = []
    for t in np.linspace(.46,.93,55):
        span = np.interp(t,[.46,.74,.842,.885,.89,.93],[.016,.12,.17,.073,.072,.089])
        rows.append([shell(u*span,t,.114+.074*u+.043*math.sin(math.pi*u))
                     for u in np.linspace(0,1,16)])
    coat.panel("Lapel blade",rows,hide,.008,reverse=side<0)
    tube("Stud pink welt",[r[-1] for r in rows],.024,piping,coat.torso)
    # Bring the bright edge over the rolled chest facing.
    line = []
    for y,x,z in [(3.02,.52,1.87),(3.68,.78,1.88),(4.36,1.21,1.77),
                  (4.63,.88,1.73),(4.80,1.19,1.68),(5.16,1.37,1.48)]:
        line.append((side*x,y,z))
    for k in range(len(line)-1):
        a,b = np.array(line[k]),np.array(line[k+1])
        band = [[tuple(a+(b-a)*t+np.array((side*d,0,-.055-abs(d)*.18)))
                 for d in np.linspace(-.082,.086,6)] for t in np.linspace(0,1,7)]
        coat.panel("Lapel blade",band,hide,.006,reverse=side<0)
    tube("Stud pink welt",line,.027,piping,coat.torso)
    tube("Felled seam",[r[-2] for r in rows],.009,coat.thread,coat.torso)
    sphere("Stud lapel",rows[42][11],(.04,.04,.034),coat.steel,coat.torso)
    tube("Stud pink welt",[fold(u,1,.04) for u in np.linspace(0,.52,48)],.018,piping,coat.torso)
    # Epaulettes follow the shoulder rather than the chest.
    flap = [[saddle(u,t,.086) for u in np.linspace(.18,.84,36)]
            for t in np.linspace(.38,.77,24)]
    coat.panel("Jacket epaulette",flap,hide,.009,coat.shoulder,reverse=side>0)
    tube("Stud pink welt",flap[-1],.018,piping,coat.shoulder)
    tube("Felled seam",flap[-2],.009,coat.thread,coat.shoulder)


coat.outfit(hide,1.55,.14,lining,lapels=biker)
dark=[material("Espresso fibers",(.031*f,.021*f,.026*f)) for f in (.35,.58,.82,1.1,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
# Broad, low wave. Keep the roots spread over both temples.
for _ in range(960):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.22-.39*u*u+.072*v+.034*math.sin(19*u+2*v)
    coat.lock([scalp(.92*u,.008+.17*abs(v),.008),
               (.71*u-.29+.053*v,crest-.13,1.65-.49*u*u),
               (.79*u+.11,crest+.20,1.11-.27*u*u),
               scalp(math.pi-.97*u-.17,.48+.16*v,.056)],
              random.uniform(.003,.012),dark,motion="Sweep")
shade_locks()
export_actor(dark)
