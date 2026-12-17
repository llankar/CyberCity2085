"""Arcade 32, cyan swept undercut and segmented combat gorget."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Ochre load-bearing webbing", (.452, .27, .036))
coat.thread = material("Teal topstitch", (.026, .134, .137))
coat.outfit(material("Black ripstop field armor", (.020, .033, .035)),
            1.03, .44, coat.edge, quilted=True)

shell = material("Gorget graphite ceramic", (.031, .056, .064), .32, .62)
signal = material("Gorget cyan inlay", (.032, .46, .50), .34, .27)
seal = material("Gorget rubber seal", (.013, .023, .026), .76)
def throat(angle, y, clearance):
    return ((.68+clearance)*math.sin(angle), y,
            .40+(.66+clearance)*math.cos(angle))

coat.panel("Gorget seal",
           [[throat(angle,y,0) for angle in np.linspace(-1.48,1.48,60)]
            for y in np.linspace(5.10,5.55,13)], seal,.008,"Neck")
for start, stop in ((-1.42,-.75),(-.70,-.31),(-.26,.26),(.31,.70),(.75,1.42)):
    coat.panel("Gorget overlapping plate",
               [[throat(angle,y,.042) for angle in np.linspace(start,stop,14)]
                for y in np.linspace(5.17,5.51,7)], shell,.006,"Neck")
    tube("Gorget plate inlay",
         [throat(angle,5.438,.077) for angle in np.linspace(start+.045,stop-.045,12)],
         .011,signal,"Neck")
tube("Gorget chevron", [throat(-.16,5.23,.082),throat(0,5.35,.082),
                       throat(.16,5.23,.082)], .014,signal,"Neck")

roots = [material("Dark roots", (.012*f, .033*f, .041*f))
         for f in (.35,.58,.77,1.04,1.31)]
cyan = [material("Dyed turquoise", (.015*f,.27*f,.33*f))
        for f in (.30,.48,.68,.89,1.11)]
scalp = undercut(coat.tree, roots, feather=True, close_sides=True)
for _ in range(500):
    u = random.random()
    v = random.uniform(-1,1)
    a = -.39+1.12*u
    coat.lock([scalp(a,.39+.47*u,.014),
               scalp(a-.44,.54+.15*u,.087+.046*v),
               (-.62-.26*u,8.35+.10*v,1.41-.37*u),
               (-.77-.19*u,7.22+.26*u,1.37-.49*u)],
              random.uniform(.003,.010),cyan[:4])
for _ in range(458):
    u = random.random()
    v = random.uniform(-1,1)
    end = 6.24+.92*u+.13*v+.081*math.sin(27*u)
    coat.lock([scalp(.12+.37*u,.14+.43*u,.011),
               (-.27-.47*u,8.51+.105*v,1.77-.29*u),
               (-.76-.16*u+.032*v,7.59-.31*u,1.65-.26*u+.048*v),
               (-.52-.40*u+.071*v,end,1.39-.35*u+.058*v)],
              random.uniform(.0028,.012),cyan[1:],motion="Curl")
shade_locks()
export_actor(roots+cyan)
