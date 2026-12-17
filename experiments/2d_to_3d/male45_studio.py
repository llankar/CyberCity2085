"""Arcade 45. Scarlet shell, black harness and pierced brass drop."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube, sphere

from studio_necklace import necklace

red = material("Scarlet ripstop",(.42,.014,.006),.44)
lining = material("Crimson lining",(.28,.005,.009),.58)
brass = material("Earring brass",(.57,.306,.06),.32,.71)


def harness(side, shell, saddle, fold):
    rows = [[saddle(.312+.29*u,t,.092+.017*math.sin(math.pi*u))
             for u in np.linspace(0,1,25)] for t in np.linspace(.09,.984,96)]
    coat.panel("Webbing",rows,coat.edge,.009,coat.shoulder,reverse=side>0)
    for i in (2,22):
        tube("Tape seam",[row[i] for row in rows],.007,coat.thread,coat.shoulder)
    tube("Collar lip",[fold(u,1,.04) for u in np.linspace(0,.84,44)],.023,red,coat.torso)
    for t in (.36,.42,.56,.63):
        tube("Buckle",[saddle(u,t,.121) for u in np.linspace(.31,.61,16)],
             .023,coat.edge,coat.shoulder)


coat.outfit(red,1.54,.18,lining,lapels=harness)
necklace(coat.tree,coat.edge,label="Stud necklace",height=4.635,width=.78,
         rise_amount=.68,clearance=.0049,scale=.83,shoulder_gap=.00165)
sphere("Stud pendant",coat.chest(0,4.52,.158),(.053,.102,.03),brass,None)
sphere("Stud clasp",(.826,6.71,.54),(.046,.044,.038),brass,"Head")
tube("Stud drop",[(.834+.047*math.sin(t)*(1-math.cos(t)),6.47+.24*math.cos(t),.553)
                  for t in np.linspace(0,2*math.pi,48)],.013,brass,"Head")
ink = [material("Obsidian fibers",(.011*f,.009*f,.009*f)) for f in (.35,.6,.87,1.2,1.75)]
scalp = undercut(coat.tree,ink,feather=True,close_sides=True)
for _ in range(960):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.09-.22*u*u+.058*v-.06*u+.035*math.sin(12*u+v)
    coat.lock([scalp(.95*u,.008+.17*abs(v),.008),
               (.76*u+.18,crest,1.57-.48*u*u),
               (.66*u-.25,crest+.22,1.18-.24*u*u),
               scalp(math.pi-.97*u+.32,.46+.16*v,.056)],
              random.uniform(.003,.011),ink,motion="Sweep")
for _ in range(58):
    h=random.uniform(-.041,.041)
    coat.lock([scalp(.29+h,.062,.007),(.46+h,8.17,1.51),
               (.51+h,7.57,1.66),(.17+h,7.43+h,1.61)],.004,ink,motion="Sweep")
    coat.lock([scalp(-.83+h,.061,.008),(-.73+h,8.04,1.32),
               (-.77+h,7.43,1.40),(-.55+h,6.54+h,1.32)],.005,ink,motion="Sweep")
shade_locks()
export_actor(ink)
