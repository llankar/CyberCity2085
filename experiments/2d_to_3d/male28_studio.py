"""Arcade 28, swept quiff, lime collar and ochre shoulder fittings."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Dark graphite shoulder straps", (.044,.047,.049))
coat.thread = material("Ochre field stitch", (.19,.13,.033))
coat.outfit(material("Black armoured hide", (.032,.043,.053)),
            1.55, .50, material("Acid yellow collar facing", (.46,.69,.031), .42))
ochre = material("Ochre chest indicator",(.55,.28,.037),.32,.56)
trim = material("Graphite chest module",(.042,.044,.048),.39,.67)
lime = material("Lime collar accent",(.44,.67,.029),.37,.54)
for side in (-1,1):
    tube("Lime collar welt", [(side*.70,5.29,1.13),(side*.92,5.53,1.07),
                              (side*1.14,5.81,.89),(side*1.32,6.08,.61)],
         .024,lime,"Chest")
    x,y,z = coat.chest(side*.65,4.90,.21)
    sphere("Stud warning module",(x,y-.13,z),(.11,.26,.049),trim,None)
    tube("Stud ochre warning inlay",[(x,y+.05,z+.042),(x+side*.063,y-.095,z+.055),
                                  (x+side*.047,y-.26,z+.049)],.024,ochre,"Chest")

for side in (-1,1):
    x,y,z = coat.chest(side*.94,5.25,.48)
    sphere("Stud lime status marker",(x,y,z),(.096,.12,.038),trim,None)
    sphere("Stud lime status diode",(x,y+.018,z+.042),(.038,.044,.014),lime,None)

dark=[material("Wet black fibers",(.030*f,.032*f,.037*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.46-.18*u*u+.10*v+.091*math.sin(11*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for index in range(28):
    tuft = index % 6
    drift = random.uniform(-.041,.041)
    x = -.14+.085*tuft
    v = random.uniform(-1,1)
    bend = .11*math.sin(tuft*1.56)
    coat.lock([scalp(.67*x,.11+.045*tuft,.016),
               (x+.23+bend+drift,8.10+.10*v,1.62-.11*x*x),
               (x+.13+bend+drift,7.78+.12*v,1.69-.16*x*x),
               (x-.17+drift,7.55+.18*v,1.49-.28*x*x)],
              random.uniform(.0022,.0081),dark,motion="Curl")
shade_locks()
export_actor(dark)
