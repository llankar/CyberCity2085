"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, shell, tube, steel
from studio_outerwear import edge, lock, outfit, yellow

olive = material("Oilskin",(.116,.115,.065))
outfit(olive,1.59,.49,material("Lining",(.049,.064,.054)))
for sign in (-1,1):
    for i in range(6):
        y = 5.27-.06*i
        tube("Patch",[(sign*(1.72+.35*t),y-.09*t,1.38-.24*t+.018*i)
                       for t in np.linspace(0,1,9)],.032,yellow)
    for i in range(2):
        tube("Cable",[(sign*(1.04+.07*i-.27*t),5.24-1.11*t,1.48+.38*t)
                       for t in np.linspace(0,1,21)],.044,edge)
    tube("Stud hoop",[(sign*(.762+.058*math.cos(a)),6.52+.079*math.sin(a),.38)
                       for a in np.linspace(0,math.tau,36)],.011,steel,"Head")

dark = [material("Charcoal",(.026*f,.021*f,.019*f)) for f in (.38,.65,.95,1.41,2.4)]
shell("Undercut",lambda x,y,z:y>6.93+.86*max(0,min(1,z-.17)),dark[0],.004)
for i in range(470):
    u = random.uniform(-1,1)
    x = .59*u
    v = random.random()
    y = 7.38+.10*(1-u*u)+random.uniform(-.05,.05)
    z = 1.24-.31*u*u-.15*v
    crest = 8.40+.21*v-.29*u*u
    lean = random.uniform(-.14,.11)
    lock([(x,y,z),(x-.31,crest-.03,z+.58),(x+.2,crest+.14, .5),
          (x+lean,7.51+.42*v,-.33)],random.uniform(.008,.028),dark)
for i in range(7):
    x = random.uniform(.18,.22)
    lock([(x,7.93,1.3),(x+.17,7.81,1.45),(x+.13,7.62,1.54),
          (x-.04,7.34+random.random()*.08,1.42)],.004,dark)
for i in range(143):
    x = random.uniform(.03,.54)
    u = random.uniform(-.05,.05)
    lock([(x,7.37+u,1.16), (x-.27,8.12+u,1.57),
          (x+.27,8.23+u,1.01), (x+.14,7.61+u,.6)],.012,dark)
export_actor(dark)
