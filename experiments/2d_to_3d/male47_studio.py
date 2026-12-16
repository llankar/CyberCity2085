"""Arcade agent_male_47. Shared portrait for Vanta, Iris, Null and Siren."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_human import export_actor, material, sphere, steel, tube
from studio_groom import shade_locks, undercut

coat.yellow = material("Slate patch", (.037,.069,.086))
coat.thread = material("Reflective stitch", (.078,.32,.38))
coat.outfit(material("Petrol shell", (.022,.043,.058)),1.71,.51,
            material("Graphite lining", (.018,.027,.039)))

for side in (-1,1):
    sphere("Ear plug",(side*.733,6.54,.50),(.067,.064,.043),coat.edge,"Head")
    tube("Titanium rim",[(side*(.733+.055*math.cos(t)),6.54+.055*math.sin(t),.542)
                         for t in np.linspace(0,math.tau,32)],.012,steel,"Head")

# A short swept ridge above clipped sides. Project roots onto this
# sculpt and taper the length at the temples and occiput.
dark = [material("Carbon hair",(.017*f,.019*f,.022*f)) for f in (.35,.65,.95,1.35,1.9)]
scalp = undercut(coat.tree,dark,close_sides=True,feather=True)
for i in range(690):
    a = random.uniform(-1.45,1.45)
    start = random.uniform(.02,.84)
    ridge = (1.-abs(a)/1.45)**.65
    length = random.uniform(.19,.36)*(.52+.48*ridge)
    sweep = .09*math.sin(11*a)+.14*a
    lift = (.046+.119*ridge)*random.uniform(.72,1.22)
    path = np.array([scalp(a+sweep*t,start+length*t,.009+lift*t**.8)
                     for t in np.linspace(0,1,16)])
    for _ in range(3):
        path[1:-1] = .25*path[:-2]+.5*path[1:-1]+.25*path[2:]
    tube("Lock",path,random.uniform(.003,.012),random.choice(dark),"Head",True)
shade_locks()
export_actor(dark)
