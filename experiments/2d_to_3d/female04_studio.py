"""Arcade 04, high tail and luminous chest tag."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace
from studio_groom import shade_locks, undercut

coat.yellow = material("Turquoise tape",(.28,.65,.028))
coat.thread = material("Sea green topstitch",(.12,.27,.031))
coat.outfit(material("Petrol leather",(.023,.055,.048)),1.45,.46,coat.edge,quilted=True)
brass = material("Bronze",(.42,.18,.059),.34,.66)
necklace(coat.tree, brass, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
# A faceted tag hangs just over the fitted base layer.
tag_shell = material("Tag shell",(.032,.086,.013),.42,.51)
tag_lens = material("Tag lens",(.21,.76,.018),.28,.24)
sphere("Stud tag shell",coat.chest(0,4.59,.094),(.243,.087,.039),tag_shell,None)
relief = [(-.217,-.035),(-.174,-.077),(.174,-.077),(.217,-.035),
          (.217,.035),(.174,.077),(-.174,.077),(-.217,.035)]
tube("Stud tag lens",[coat.chest(x,4.59+y,.137) for x,y in relief+relief[:1]],
     .015,tag_lens,None)
hair = [material("Dark petrol hair",(.018*f,.029*f,.027*f))
        for f in (.13,.3,.56,.81,1.22)]
scalp = undercut(coat.tree,hair,feather=True,close_sides=True)
tie = np.array([.37,8.35,-.10])
for i in range(730):
    a = random.uniform(-math.pi,math.pi)
    v = random.uniform(-1,1)
    coat.lock([scalp(a,random.uniform(.01,.58),.006),scalp(a,.63,.115+.041*v),
               (math.sin(a)*.67+.12,8.44+.18*v,.30+.69*math.cos(a)),
               tie+.08*v],random.uniform(.005,.015),hair[:4])
sphere("Tie",tie,(.14,.12,.15),coat.edge,"Head")
for i in range(520):
    a = (i%43)*2.399 + random.uniform(-.13,.13)
    x,z = math.cos(a),math.sin(a)
    v = math.sin(3*a)*.69 + random.uniform(-.24,.24)
    coat.lock([tie+.084*np.array([x,z,v]),(.92+.36*x,9.0+.45*z,-.17+.38*v),
               (1.19+.44*x,6.83+.57*v,-.23+.40*z),
               (1.14+.33*z,5.75+.47*v,-.43+.4*x)],
              random.uniform(.005,.019),hair,motion="Curl")
for side in (-1,1):
    for i in range(49):
        v = random.uniform(-.053,.053)
        coat.lock([scalp(side*(.76+v),.11,.006),(side*.46,8.04,1.56+v),
                   (side*(.56+v),7.23,1.54),(side*(.60+v),6.69+5*v,1.26)],
                  random.uniform(.003,.008),hair,motion="Veil")
shade_locks()
export_actor(hair)
