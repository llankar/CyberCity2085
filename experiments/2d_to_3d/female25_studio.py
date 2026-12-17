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

graphite = material("Satin graphite",(.023,.030,.044))
gold = material("Gold",(.39,.42,.49),.28,.75)
coat.yellow = material("Oxide trim",(.63,.029,.035))
coat.thread = material("Red top stitch",(.27,.025,.038))
outfit(graphite,1.48,.49,material("Oxblood lining",(.037,.022,.035)),quilted=True)
brass = material("Earring brass",(.48,.27,.078),.46,.68)
sphere("Stud clasp",(.782,6.53,.50),(.035,.038,.025),brass,"Head")
tube("Stud drop",[(.783,6.53,.50),(.802,6.28,.51),(.788,6.12,.52)],
     .013,brass,"Head")
necklace(tree, gold, label="Stud necklace", height=4.635, width=.78,
         rise_amount=.68, clearance=.0049, scale=.83, shoulder_gap=.00165)
sphere("Stud pendant",chest(0,4.51,.062),(.064,.091,.031),gold,None)
sphere("Pendant stone",chest(0,4.51,.087),(.041,.068,.017),
       material("Pendant turquoise",(.058,.093,.119),.42),None)

def mirror_lock(points, radius, colors, *, motion=""):
    coat.lock([(-x,y,z) for x,y,z in points],radius,colors,
              motion="Curl" if motion else "")

silver = [material("Slate",(.082*f,.093*f,.108*f)) for f in (.29,.56,.89,1.18,1.29)]
scalp = undercut(tree,silver,feather=True,close_sides=True)
# Side part rooted in the crown. Each lock returns to the scalp above
# the far ear. Use shorter lengths on the exposed temple.
for i in range(442):
    u = random.random()
    v = random.uniform(-1,1)
    side = 1 if i%3 == 0 else -1
    root = .34-.25*u+.023*v
    path = []
    for t in np.linspace(0,1,18):
        arch = math.sin(math.pi*t)
        sweep = 1.10+.26*v if side > 0 else .56
        a = side*(.15+2.85*u+sweep*t*(1-u)+.10*arch*(1-u))
        # Feather the transition into the short crop above the ear.
        h = .95-(.86-.35*u)*t+.067*v*t*t
        tuck = (.082 if side > 0 else .069)*max(0,t-.43)/.57
        x,y,z = scalp(a,h,.037+(.076+.052*v)*arch-tuck)
        path.append((x+root*(1-t)**3,y+.049*arch,z))
    tube("Lock",path,random.uniform(.005,.011 if side > 0 else .016),random.choice(silver),"Head",True)

# Framing locks taper past the cheek. Vary tips and highlights by
# bundle, keeping the near eye visible even at the low opening angle.
for i in range(355):
    bundle = i%24
    u = bundle/23
    v = random.uniform(-1,1)
    # Break the curtain into overlapping locks. Fine hairs separate at
    # the tip but stay together where the hair sweeps over the brow.
    arc = math.sin(2.4*bundle+.6)
    depth = 1.40-.44*u+.044*v+.052*arc
    root = .35-.11*u+.047*v
    end = 6.19+.86*u+.153*v+.198*math.sin(1.7*bundle)
    wave = .072*math.sin(19*u)+.043*v
    veil = bundle in (0,3,4,10,11,16,20)
    tone = silver[1:] if veil else silver[:4]
    mirror_lock([scalp(.23+.62*u,.02+.45*u+.035*v,.004),
          (root-.11,8.87+.075*v+.063*arc,depth+.18),
          (-.93+wave,8.06-.51*u,depth+.27),
          (-.66-.18*u-.83*wave,end,depth-.30+.062*v+.085*arc+.18*u**3)],
         random.uniform(.003,.011 if veil else .014),tone,
         motion="Veil" if veil else "Fringe")
for i in range(154):
    u = random.random()
    v = random.uniform(-1,1)
    mirror_lock([(.33-.24*u,7.66+.11*u,1.17-.22*u),
          (.06-.31*u,8.61+.083*v,1.58-.18*u),
          (-.74+.08*v,8.37-.15*u,1.12-.40*u),
          (-.63+.069*v,7.24+.32*u,.62-.15*u)],random.uniform(.005,.016),silver)
for i in range(143):
    u = random.random()
    v = random.uniform(-1,1)
    mirror_lock([(.33-.24*u,7.57+.16*u,1.23-.08*u),
          (.061-.59*u,8.63+.095*v,1.66-.041*u),
          (-.78+.069*v,7.86-.19*u,1.57-.067*u),
          (-.62-.08*u+.041*v,6.52+.57*u,1.12-.13*u)],
         random.uniform(.004,.016),silver)
for i in range(164):
    u = random.uniform(0,1)
    v = random.uniform(-1,1)
    a = .28+1.04*u+.045*v
    mirror_lock([scalp(a,.022+.021*v,.004),
          scalp(a+.21,.16+.048*v,.138),
          scalp(a+.72,.34+.18*u,.21+.042*v),
          scalp(a+1.04,.64+.067*v,.025)],
         random.uniform(.003,.010),silver)
for i in range(138):
    a = random.uniform(-.54,.26)
    v = random.uniform(-1,1)
    x,y,z = scalp(a,.012+.019*v,.006)
    # Turn away from the brow as soon as the roots leave the scalp.
    # A vertical first tangent made the fringe look cut straight across.
    mirror_lock([(x,y,z),(x-.13+.055*v,y+.38,z+.14),
          (-.31+.092*v,8.39+.13*v,1.57),(-.67+.04*v,7.41+.24*v,1.37)],
         random.uniform(.003,.009),silver[:4])
# Sweep fine temple strands back over the short crop, converging behind
# the ear. Offset the bundles to leave the darker roots visible.
for i in range(103):
    a = .21+1.01*random.random()
    v = random.uniform(-1,1)
    mirror_lock([scalp(a,.018+.022*v,.006),
          scalp(a+.24,.19+.072*v,.123),
          scalp(a+.75,.32+.14*v,.184),
          scalp(a+1.18,.58+.15*v,.016)],
         random.uniform(.002,.007),silver[1:])
# Blend the crown into the temple below the swept outer layer.
for i in range(84):
    a = random.uniform(.32,.92)
    v = random.uniform(-1,1)
    mirror_lock([scalp(a-.15,.24+.063*v,.011),
          scalp(a+.28,.34+.06*v,.154),
          scalp(a+.55,.55+.09*v,.166),
          scalp(a+.95,.77+.078*v,.009)],
         random.uniform(.003,.008),silver[:4])
# Looser outer strands catch the backlight above the part.
for i in range(42):
    a = random.uniform(.11,.40)
    v = random.uniform(-1,1)
    mirror_lock([scalp(a,.09,.007),(.36+.07*v,8.59+.12*v,1.46),
          (-.88+.06*v,8.36+.14*v,1.66),(-.73+.06*v,6.96+.34*v,1.26)],
         random.uniform(.002,.006),silver[2:])
# Stagger the short hairs across the forehead. Start just under the skin
# and lift into the part, with a shallower angle over the temples.
roots = random.Random(1606)
for i in range(252):
    a = roots.uniform(-.61,.83)
    start = roots.uniform(-.043,.021)+.009*math.sin(21*a)
    sweep = math.tanh(6*(a-.27))*roots.uniform(.08,.31)
    height = roots.uniform(.10,.24)
    path = []
    for t in np.linspace(0,1,11):
        rise = -.008+.037*math.sin(2.6*t)
        path.append(scalp(a+sweep*t*(.62+.38*t),start+height*t,rise))
    tube("Lock",path,roots.uniform(.0009,.0022),roots.choice(silver[:2]),"Head",True)

# Cross the pole of the shaved cap. The longer swept strands start to
# one side of it, leaving the part exposed to elevated tactical cameras.
for i in range(116):
    a = -.35+random.uniform(-.17,.17)
    drift = -.23+.44*i/115
    path = []
    for t in np.linspace(0,1,15):
        arch = math.sin(math.pi*t)
        x,y,z = scalp(a,.58+.81*t,-.029+.158*arch)
        path.append((x+drift+.041*arch,y-.62*drift*drift,z+.36*drift))
    tube("Lock",path,random.uniform(.004,.008),random.choice(silver[:4]),"Head",True)
# Overlap the two sweeps at the high end of the part. Shorter, darker
# fibres underneath keep the bright backdrop out of the root line.
part = random.Random(1607)
for i in range(94):
    a = part.uniform(.15,.55)
    v = part.uniform(-1,1)
    # Interpolate the guide, not every scalp triangle. This avoids
    # sharp turns where the swept locks pass over the temple.
    mirror_lock([scalp(a,.19+.042*v,.009),
          scalp(a+.24,.49+.062*v,.18),
          scalp(a+.78,.68+.051*v,.16),
          scalp(a+1.26,.62+.049*v,.01)],
         part.uniform(.003,.008),silver[:3])
# The narrow band sits over the base layer and follows the neck.
def neck_band(angle,y):
    return (.625*math.sin(angle),y,.41+.65*math.cos(angle))
coat.panel("Neck band",[[neck_band(a,y) for a in np.linspace(-1.32,1.32,44)]
                         for y in np.linspace(5.36,5.48,10)],edge,.008,"Neck")
shade_locks()
export_actor(silver)
