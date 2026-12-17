"""Arcade 49, violet braid, cyan radio and segmented neck guard."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube
from studio_necklace import necklace

coat.yellow = material("Violet strap accents", (.174,.083,.30))
coat.thread = material("Deep lavender topstitch", (.124,.047,.154))
coat.outfit(material("Black violet composite", (.025,.031,.047)),
            1.14, .43, coat.edge, quilted=True)

metal = material("Oxidized steel jewelry", (.085, .125, .096), .42, .69)
neon = material("Cyan collar signal", (.035, .42, .69), .31, .48)
necklace(coat.tree, metal, label="Stud chain", height=4.75, width=.77,
         rise_amount=.62, clearance=.006, scale=.83, shoulder_gap=.002)
neck = material("Neck guard graphite",(.030,.042,.054),.44,.52)
for start, stop in ((-1.42,-.57),(-.54,.54),(.57,1.42)):
    rows = [[(.61*math.sin(angle),y,.41+.65*math.cos(angle))
             for angle in np.linspace(start,stop,25)]
            for y in np.linspace(5.17,5.50,10)]
    coat.panel("Neck guard segment",rows,neck,.007,"Neck")
shell = material("Headset graphite", (.023,.038,.057), .30,.57)
sphere("Headset pad", (-.77,7.02,.52),(.132,.31,.225),shell,"Head")
sphere("Headset housing", (-.915,7.02,.52),(.142,.286,.206),metal,"Head")
tube("Headset cyan ring", [(-1.04,7.02+.235*math.sin(a),.52+.166*math.cos(a))
                          for a in np.linspace(0,math.tau,48)],.018,neon,"Head")
tube("Headset angular yoke", [(-1.01,7.12,.52),(-.98,7.38,.50),(-.75,7.55,.37),
                             (-.67,7.84,.22),(-.37,8.21,.04)],.043,shell,"Head")
for side in (-1,1):
    tube("Stud cyan collar strip", [(side*(.58+.43*t),5.41+.38*t,1.09-.25*t)
                                   for t in np.linspace(0,1,18)], .024,neon,"Chest")

hair = [material("Violet braid fibers", (.166*f,.044*f,.252*f))
        for f in (.28,.48,.70,.91,1.19)]
scalp = undercut(coat.tree, hair, feather=True)
for row, start in enumerate(np.linspace(-2.16,2.16,12)):
    for strand in range(12):
        path = []
        phase = strand*math.tau/3 + .24*(strand//3)
        for t in np.linspace(0,1,62):
            angle = start + .28*math.sin(math.pi*t)
            radius = .11*(1-.55*t)
            twist = t*math.tau*5.2 + phase
            path.append(scalp(angle + radius*math.cos(twist),
                              .052 + .82*t,
                              .071 + .038*math.sin(twist) + .008*(strand//3)))
        tube("Lock", path, .011+.003*(strand%3), hair[(strand+row)%len(hair)], "Head", True)

tie = np.array([-.31,8.35,-.53])
sphere("Braided tie", tie, (.15,.13,.14), coat.edge, "Head")
for strand in range(120):
    path = []
    phase = strand*math.tau/3+.12*(strand//3)
    v = random.uniform(.43,1.0)
    for t in np.linspace(0,1,69):
        twist = math.tau*5.8*t+phase
        r = v*(.253-.116*t)
        path.append((-.31-.55*math.sin(1.42*t)+r*math.cos(twist),
                     8.35+.19*math.sin(math.pi*t)-3.36*t,
                     -.53-.27*math.sin(1.48*t)+r*math.sin(twist)))
    lock = tube("Lock", path, random.uniform(.006,.013), random.choice(hair), "Head", True)
    lock["motion"] = "Curl"

for side in (-1,1):
    for _ in range(47):
        t = random.random()
        coat.lock([scalp(side*(.33+.18*t),.11,.02),
                   (side*(.35+.17*t),8.17,1.54),
                   (side*(.43+.20*t),7.24,1.61),
                   (side*(.47+.21*t),6.12+.35*t,1.27+.11*t)],
                  random.uniform(.0028,.0068),hair,motion="Curl")

shade_locks()
export_actor(hair)
