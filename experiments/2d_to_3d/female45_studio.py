"""Arcade 45, cropped ash sweep and crimson field jacket markings."""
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

coat.yellow = material("Black webbing", (.043,.039,.037))
coat.thread = material("Crimson topstitch", (.243,.043,.039))
collar = material("Crimson collar facing", (.093,.039,.038), .44)
coat.outfit(material("Weathered black jacket", (.031,.034,.037)),
            1.38, .46, collar, quilted=True)

ruby = material("Ear stud red glass", (.53,.049,.040), .35,.34)
silver = material("Brushed piercing alloy", (.26,.27,.25), .36,.67)
necklace(coat.tree,silver,label="Stud necklace",height=4.83,width=.76,
         rise_amount=.62,clearance=.006,scale=.82,shoulder_gap=.002)
for side in (-1,1):
    sphere("Ear stud mount", (side*.762,6.69,.55),(.039,.042,.030),silver,"Head")
    sphere("Ear stud", (side*.765,6.69,.579),(.024,.026,.015),ruby,"Head")
x,y,z=coat.chest(-.69,4.73,.14)
tube("Stud jacket insignia", [(x-.102,y-.093,z+.03),(x,y+.102,z+.04),
                             (x+.091,y-.08,z+.04),(x,y-.021,z+.060)],
     .019,ruby,"Chest")

hair = [material("Ash blonde hair", (.36*f,.30*f,.24*f))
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
    end = 6.17+1.17*u+.13*v+.078*math.sin(31*u)
    coat.lock([scalp(.23+.81*u,.15+.48*u,.012),
               (-.13-.49*u,8.45-.18*u+.085*v,1.66-.37*u),
               (-.70-.22*u+.054*v,7.81-.44*u,1.73-.30*u+.064*v),
               (-.53-.36*u+.093*v,end,1.37-.49*u)],
              random.uniform(.0028,.010),hair[1:],motion="Curl")
shade_locks()
export_actor(hair)
