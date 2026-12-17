"""Arcade 50. Rain slicker, offset fly and damp fringe."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

oil = material("Wet leather",(.007,.017,.021),.24)
lining = material("Slate lining",(.013,.037,.042),.46)


def weather_flap(side, shell, saddle, fold):
    lapel = [[shell(u*(.19 if side>0 else .13),t,.095+.053*u)
              for u in np.linspace(0,1,18)] for t in np.linspace(.47,.97,44)]
    coat.panel("Lapel blade",lapel,oil,.011,reverse=side<0)
    tube("Felled seam",[r[-2] for r in lapel],.009,coat.thread,coat.torso)
    for i in (9,29):
        sphere("Stud snap",lapel[i][13],(.033,.033,.02),coat.steel,coat.torso)
    flap = [[saddle(u,t,.089) for u in np.linspace(.22,.91,34)]
            for t in np.linspace(.42,.69,30)]
    coat.panel("Jacket epaulette",flap,oil,.009,coat.shoulder,reverse=side>0)
    tube("Felled seam",flap[1],.008,coat.thread,coat.shoulder)
    tube("Collar lip",[fold(u,1,.038) for u in np.linspace(0,.82,44)],.025,oil,coat.torso)


coat.outfit(oil,1.73,.26,lining,lapels=weather_flap)
ink = [material("Rain soaked hair",(.009*f,.014*f,.014*f),.25) for f in (.35,.6,.87,1.2,1.75)]
scalp = undercut(coat.tree,ink,feather=True,close_sides=True)
for _ in range(880):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.09-.25*u*u+.081*v+.06*math.sin(11*u+v)
    coat.lock([scalp(.98*u,.008+.17*abs(v),.008),
               (.78*u+.21*v,crest,1.51-.43*u*u),
               (.72*u+.29,crest+.16,1.18-.26*u*u),
               scalp(math.pi-.97*u-.42,.48+.16*v,.056)],
              random.uniform(.003,.011),ink,motion="Sweep")
# Spaced, curved locks. Bring the tips back to the temples.
for root, bend, x, y, depth in [(-.68,-.54,-.48,7.44,1.33),(-.54,-.43,-.13,7.45,1.59),
                                (-.38,-.16,-.25,7.52,1.56),(.26,.22,-.18,7.41,1.62),
                                (.41,.62,.31,7.45,1.50),(.72,.79,.53,7.24,1.28),
                                (.84,.86,.63,7.04,1.18)]:
    for _ in range(17):
        h=random.uniform(-.031,.031)
        coat.lock([scalp(root+h,.047,.012),(bend+h,8.07,1.52-.26*bend*bend),
                   (bend+h,7.75,1.72-.37*bend*bend),(x+.46*h,y+h,depth)],
                  random.uniform(.002,.004),ink,motion="Sweep")
shade_locks()
export_actor(ink)
