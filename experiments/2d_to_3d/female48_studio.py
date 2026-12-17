"""Arcade 48, asymmetric scarlet sweep, circuitry and acid-green collar welt."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_necklace import necklace
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Acid-green webbing", (.38,.54,.017))
coat.thread = material("Olive jacket topstitch", (.113,.19,.032))
collar = material("Olive collar facing", (.062,.10,.045), .44)
coat.outfit(material("Black field hide", (.027,.043,.039)),
            1.47, .49, collar, quilted=True)

cyan = material("Green collar signal guide", (.36,.68,.038), .29,.39)
metal = material("Gunmetal collar mount", (.038,.067,.082), .42,.71)
silver = material("Brushed piercing alloy", (.26,.27,.25), .36,.67)
for side in (-1,1):
    points = [(side*.68,5.34,1.12),(side*.87,5.43,1.09),
              (side*1.10,5.64,.94),(side*1.32,5.91,.73),
              (side*1.43,6.14,.50)]
    tube("Collar signal mount", points,.050,metal,"Chest")
    tube("Collar green inlay", [(x,y+.023,z+.041) for x,y,z in points],.022,cyan,"Chest")
    sphere("Ear stud", (side*.755,6.67,.54),(.030,.032,.029),silver,"Head")
    tube("Stud hanging earring", [(side*.754,6.65,.558),(side*.77,6.51,.60),
                                  (side*.774,6.30,.64)],.014,silver,"Head")

necklace(coat.tree,silver,label="Stud necklace",height=4.82,width=.77,
         rise_amount=.62,clearance=.006,scale=.82,shoulder_gap=.002)
sphere("Stud necklace green glass",coat.chest(0,4.76,.073),(.041,.089,.030),cyan,None)
hair = [material("Crimson hair", (.72*f,.014*f,.114*f))
        for f in (.30,.54,.73,.96,1.23)]
scalp = undercut(coat.tree,hair,feather=True)
for _ in range(440):
    u = random.random()
    v = random.uniform(-1,1)
    angle = -math.pi+2*math.pi*u
    bend = .36+.29*math.cos(angle)
    coat.lock([scalp(angle,.68+.23*u,.012),
               scalp(angle-.34,.64+.16*u,.12+.026*v),
               scalp(angle-bend,.39+.14*u,.16+.038*v),
               scalp(angle-bend,.13+.14*u,.04)],
              random.uniform(.003,.011),hair[:4])
for _ in range(388):
    u = random.random()
    v = random.uniform(-1,1)
    end = 5.94+1.24*u+.13*v+.078*math.sin(31*u)
    coat.lock([scalp(.23+.81*u,.15+.48*u,.012),
               (-.14-.50*u,8.62-.21*u+.091*v,1.71-.36*u),
               (-.74-.18*u+.052*v,7.77-.43*u,1.75-.32*u+.064*v),
               (-.53-.36*u+.093*v,end,1.37-.49*u)],
              random.uniform(.0028,.010),hair[1:],motion="Curl")
shade_locks()
export_actor(hair)
