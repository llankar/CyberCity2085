"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace
from studio_groom import shade_locks, undercut
import studio_outerwear as coat
from studio_outerwear import chest, edge, lock, outfit, tree

graphite = material("Teal ballistic nylon",(.021,.043,.066))
gold = material("Gold",(.89,.46,.095),.28,.75)
coat.yellow = material("Cyan shoulder tape",(.072,.20,.27))
outfit(graphite,1.28,.45,edge,quilted=True)
# Form the hood as a continuous shell with a raised, rolled opening.
# Pleats gather toward the nape while the front edge frames the face.
nylon = material("Slate rain hood",(.012,.036,.053),.47)
piping = material("Ink blue edge",(.018,.056,.079),.53)
def hood(angle, depth):
    opening = math.sin(angle)
    vx = math.cos(angle)
    fold = (.083*math.sin(19*angle+5*depth)+.042*math.sin(33*angle-13*depth))*math.sin(math.pi*depth)
    fall = math.cos(depth*math.pi/2)
    x = vx*(1.13+.13*opening+fold)*fall
    y = 5.51+(2.84*opening+.16*abs(vx))*fall+.16*depth+fold
    z = (.73+.57*opening)*(1-depth)-1.10*depth+.12*math.sin(math.pi*depth)+.26*fold
    return (x,y,z)
rows = [[hood(angle,depth) for angle in np.linspace(0,math.pi,76)]
        for depth in np.linspace(0,.997,86)]
coat.panel("Rain hood",rows,nylon,.007,"Head",reverse=True)
tube("Hood binding",rows[0],.035,piping,"Head")
tube("Hood top seam",[hood(math.pi/2,d) for d in np.linspace(.035,.95,72)],.018,piping,"Head")
for sign in (-1,1):
    for i in range(72):
        spread = random.uniform(-.041,.041)
        coat.lock([(sign*(.52+spread),7.88,1.02),
                   (sign*(.54+spread),7.52,1.37),
                   (sign*(.64+spread),6.79,1.42),
                   (sign*(.55+spread),6.02+.32*random.random(),1.18)],
                  random.uniform(.003,.009),
                  [piping] if i%7 else [nylon],motion="Veil")

silver = [material("Ash",(.08*f,.088*f,.11*f)) for f in (.29,.56,.89,1.18,1.29)]
scalp = undercut(tree,silver,feather=True,close_sides=True)
for i in range(388):
    a = random.uniform(-1.7,1.7)
    v = random.uniform(-1,1)
    lock([scalp(a,.022+.042*v,.009),
          scalp(a+.24,.29+.053*v,.068),
          scalp(a+.54,.50+.083*v,.078),
          scalp(a+.86,.57+.045*v,.01)],
         random.uniform(.004,.012),silver)
shade_locks()
export_actor(silver+[piping,nylon])
