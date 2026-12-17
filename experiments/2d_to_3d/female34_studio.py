"""Arcade 34, swept scalp braids and green collar on covered field armor."""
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

coat.yellow = material("Acid green strap accents", (.36, .62, .022))
coat.thread = material("Dark moss topstitch", (.051, .19, .053))
coat.outfit(material("Olive tactical leather", (.026, .044, .032)),
            1.24, .45, coat.edge, quilted=True)

metal = material("Oxidized steel jewelry", (.085, .125, .096), .42, .69)
neon = material("Green collar and comms", (.29, .66, .037), .31, .48)
necklace(coat.tree, metal, label="Stud chain", height=4.75, width=.77,
         rise_amount=.62, clearance=.006, scale=.83, shoulder_gap=.002)
for side in (-1, 1):
    tube("Headset ear ring", [(side*(.791+.068*math.cos(a)), 6.78+.17*math.sin(a), .53)
                             for a in np.linspace(0, math.tau, 38)], .020, metal, "Head")
    sphere("Ear ring inlay", (side*.792,6.615,.53),(.029,.032,.025),neon,"Head")
    tube("Stud green collar", [(side*(.59+.40*t),5.41+.36*t,1.08-.24*t)
                              for t in np.linspace(0,1,18)], .022, neon, "Chest")

hair = [material("Black braid fibers", (.024*f,.032*f,.025*f))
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

tie = np.array([.38,8.28,-.45])
sphere("Braided tie", tie, (.15,.13,.14), coat.edge, "Head")
for strand in range(120):
    path = []
    phase = strand*math.tau/3+.12*(strand//3)
    v = random.uniform(.43,1.0)
    for t in np.linspace(0,1,69):
        twist = math.tau*5.8*t+phase
        r = v*(.22-.10*t)
        path.append((.38+.58*math.sin(1.42*t)+r*math.cos(twist),
                     8.29+.17*math.sin(math.pi*t)-3.08*t,
                     -.45-.29*math.sin(1.48*t)+r*math.sin(twist)))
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
