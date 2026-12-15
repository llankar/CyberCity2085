"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import (apply, cloth, export_actor, grid, hair, leather, plum,
                          shell, smooth, sphere, steel, teal, trim, tube)


shell("Undersuit", lambda x,y,z: -7.9 < y < 5.53 - .35*(1-smooth(.64,1.05,abs(x))) and abs(x)<4.4, cloth, .004)
shell("Jacket", lambda x,y,z: 0.1 < y < 5.44 and abs(x)<4.2 and (abs(x)>.83 or z<0), leather, .010)
# Form a padded sleeve head independent of the tactical body topology.
for side in [-1, 1]:
    rows = []
    for t in np.linspace(-.46, math.pi/2-.001, 26):
        w = .84*math.cos(t)
        rows.append([(side*(1.85 + w*math.sin(a)), 5.12+.70*math.sin(t)-.27*w*math.sin(a),
                      .20+.93*math.cos(t)*math.cos(a)) for a in np.arange(64)*math.tau/64])
    pad = grid("Shoulder panels",rows,leather,"Chest",True)
    apply(pad,"SOLIDIFY",thickness=.008)
shell("Trousers", lambda x,y,z: y<.66, leather, .008)


for side in [-1,1]:
    def lapel(t, f):
        angle = .82 + t*2.32
        return (side*(1.0+.27*f)*math.sin(angle), 4.72+1.36*f+.32*t-.31*f*math.exp(-t*16),
                .15+(1.06+.19*f)*math.cos(angle)+(.62-.25*f)*math.exp(-t*7))
    rows = [[lapel(t,f) for t in np.linspace(0,1,55)] for f in np.linspace(0,1,18)]
    collar = grid("Raised lapel",rows,leather,"Chest")
    apply(collar,"SOLIDIFY",thickness=.004)
    tube("Edge",rows[-1],.017,trim)
    tube("Inner piping",rows[-3],.012,plum)
    tube("Front seam",[r[0] for r in rows],.025,trim)
    strap = [[(side*(.70+.39*f+.27*t), 3.64+2.01*t, 1.77-.55*max(t,0)**2-.16*f)
              for f in np.linspace(0,1,7)] for t in np.linspace(-.77,1,49)]
    panel = grid("Harness",strap,leather,"Chest")
    apply(panel,"SOLIDIFY",thickness=.007)
    for i in [0,-1]:
        tube("Welt",[r[i] for r in strap],.018,plum)
    for y in (4.38,5.25):
        sphere("Stud",(side*(.82+.13*(y-3.64)),y,1.80-.14*(y-3.64)**2),(.05,.05,.035),steel,"Chest")

    # Buckle and double rows of inset stitching, fitted to the strap.
    def strap_point(t, f):
        return (side*(.70+.39*f+.27*t),3.64+2.01*t,1.83-.55*max(t,0)**2-.16*f)
    for t in (.49,.56,.67):
        tube("Buckle",[strap_point(t,f) for f in np.linspace(.035,.965,9)],.026,steel)
    for f in (.035,.965):
        tube("Buckle",[strap_point(t,f) for t in np.linspace(.49,.67,9)],.024,steel)
        tube("Stitch",[strap_point(t,f) for t in np.linspace(-.77,.49,32)],.007,trim)

# Sweater collar, fitted above the shoulders with a rolled upper edge.
rows = []
for t in np.linspace(0, 1, 25):
    radius = .755 + .83*(1-t)**1.55 + .025*math.cos(10*t)
    rows.append([(radius*math.sin(a), 4.87+.89*t-.084*math.cos(a),
                  .14+(radius+.075)*math.cos(a)) for a in np.arange(96)*math.tau/96])
knit = grid("Neck knit", rows, cloth, None, True)
apply(knit,"SOLIDIFY",thickness=.003)
tube("Roll",rows[-1]+[rows[-1][0]],.016,cloth,None)
for sign in [-1, 1]:
    # Curved shoulder yokes cover the armhole and terminate beneath the harness.
    rows = []
    for h in np.linspace(0,1,18):
        rows.append([(sign*(1.14+.38*h+.94*t), 5.69-.58*h-.29*t*t,
                      .86+.42*(1-t*t)+.22*h) for t in np.linspace(0,1,20)])
    panel = grid("Yoke", rows, plum, "Chest")
    apply(panel, "SOLIDIFY", thickness=.009)
    for row in [rows[0],rows[-1]]:
        tube("Shoulder welt", row, .015, trim)
    for h in [0.35,0.54]:
        tube("Chevron",[(sign*(1.14+.38*h+.94*t),5.69-.58*h-.29*t*t-.07*(1-abs(2*t-1)),1.14+.42*(1-t*t)+.22*h)
                         for t in np.linspace(.24,.62,15)],.024,teal)
for i in range(3):
    y = 5.12-i*.46
    panel = grid("Breastplate", [[(x,y-f*.425-.15*(1-abs(x)),1.59+i*.085-.17*x*x)
                                 for x in np.linspace(-.9,.9,31)] for f in [0,1]], leather,"Chest")
    apply(panel,"SOLIDIFY",thickness=.005)
    tube("Panel edge",[(x,y-.15*(1-abs(x)),1.60+i*.085-.17*x*x) for x in np.linspace(-.9,.9,31)],.014,steel)

# Hair cap and swept locks are attached to the same head joint.
cap = shell("Undercut", lambda x,y,z: y>6.97+.80*smooth(.25,1.41,z), hair[0],.004)
# A dense hairline follows the forehead and flows towards the crown.
for i in range(280):
    u = random.uniform(-1,1)
    x = .645*u
    rise = random.uniform(-.06,.08)
    path = []
    for t in np.linspace(0,1,23):
        arch = math.sin(math.pi*t)
        path.append((x*(1-.16*t)+.22*math.sin(math.tau*t)*arch-.22*t+.055*math.sin(5*t+u*3),7.31+.12*(1-abs(u))+.57*rise+(.69+rise-.14*u*u)*math.sin(t*math.pi)**.8+.11*t,
                     1.285-.40*u*u-1.55*t+.423*math.sin(math.tau*t)))
    tube("Lock",path,random.uniform(.008,.022),random.choice(hair),"Head",True)

# Sweep out from an off-centre part. Vary crest height and length by bundle.
for side, count in ((-1, 255), (1, 135)):
    for i in range(count):
        u = random.random()
        left = side < 0
        high = random.uniform(-.04,.04)
        loose = i < 15
        crest = 8.13 + .265*u + high - (.20 if not left else 0)
        end = 7.04 + .36*u if loose else 7.29 + .55*u
        start = .15 + side*(.13*u + random.uniform(-.055,.055))
        reach = (.57 if left else .65) + random.uniform(-.06,.06)
        depth = 1.45-.24*u+random.uniform(-.03,.03)
        controls = [
            (start,7.42+high+.11*u,1.204-.13*u),
            (start+.16*side*u,crest,depth+.17),
            (side*reach,crest-.18,depth),
            (side*(reach+.04),end,depth-.03 if loose else .75-.46*u)]
        path = [tuple(sum(math.comb(3,k)*t**k*(1-t)**(3-k)*np.array(p)
                          for k,p in enumerate(controls))) for t in np.linspace(0,1,24)]
        tube("Lock",path,random.uniform(.002,.006) if loose else random.uniform(.005,.019),
             random.choice(hair),"Head",True)

export_actor(hair)
