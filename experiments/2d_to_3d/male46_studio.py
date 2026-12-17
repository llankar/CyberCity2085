"""Warden. Field jacket, webbing, steel hoop and loose swept hair."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

olive = material("Waxed olive",(.087,.073,.028),.45)
lining = material("Moss facing",(.114,.112,.037),.53)
steel = material("Hoop steel",(.29,.284,.244),.32,.81)


def field_kit(side, shell, saddle, fold):
    for u in (.29,.56):
        tube("Tape seam",[saddle(u,t,.132) for t in np.linspace(.11,.94,60)],
             .007,coat.thread,coat.shoulder)
    strap = [[saddle(u,t,.103+.015*math.sin(5*u)) for u in np.linspace(.26,.59,20)]
             for t in np.linspace(.07,.96,80)]
    coat.panel("Webbing",strap,coat.edge,.008,coat.shoulder,reverse=side>0)
    for t in (.76,.88):
        tube("Buckle",[saddle(u,t,.148) for u in np.linspace(.24,.62,18)],.026,steel,coat.shoulder)
    for u in (.24,.62):
        tube("Buckle",[saddle(u,t,.148) for t in np.linspace(.76,.88,16)],.026,steel,coat.shoulder)
    rows = [[shell(u*.117,t,.083+.067*u) for u in np.linspace(0,1,16)]
            for t in np.linspace(.56,.96,35)]
    coat.panel("Lapel blade",rows,olive,.008,reverse=side<0)
    tube("Felled seam",[r[-2] for r in rows],.009,coat.thread,coat.torso)
    tube("Collar lip",[fold(u,1,.041) for u in np.linspace(0,.84,42)],.025,olive,coat.torso)


coat.outfit(olive,1.76,.27,lining,lapels=field_kit)
tube("Stud hoop",[(.823+.054*math.sin(t),6.633+.087*math.cos(t),.51+.057*math.sin(t))
                  for t in np.linspace(0,math.tau,36)],.015,steel,"Head")
ink = [material("Raven hair",(.017*f,.014*f,.012*f)) for f in (.35,.6,.87,1.2,1.75)]
scalp = undercut(coat.tree,ink,feather=True,close_sides=True)
for _ in range(1020):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.14-.245*u*u+.087*v+.07*u+.046*math.sin(18*u+v)
    coat.lock([scalp(.97*u,.008+.17*abs(v),.008),
               (.72*u-.31+.08*v,crest-.08,1.61-.43*u*u),
               (.73*u+.14,crest+.16,1.22-.26*u*u),
               scalp(math.pi-.97*u-.42,.48+.16*v,.056)],
              random.uniform(.003,.011),ink,motion="Sweep")
for x,y,width in [(-.55,7.19,.033),(-.34,7.44,.021),(.51,7.57,.013)]:
    for _ in range(32):
        h=random.uniform(-width,width)
        coat.lock([scalp(x+h,.097,.012),(x-.22+h,8.12,1.53),
                   (x-.17+h,7.80,1.71),(x+h,y+h,1.57-.26*x*x)],.0037,ink,motion="Sweep")
shade_locks()
export_actor(ink)
