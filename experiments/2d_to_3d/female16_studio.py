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

graphite = material("Teal ballistic nylon",(.041,.045,.053))
gold = material("Gold",(.89,.46,.095),.28,.75)
coat.yellow = material("Cyan shoulder tape",(.81,.43,.013))
outfit(graphite,1.47,.53,edge,quilted=True)
# Full circumaural headset with pads, two pivots and a flexible crown band.
shell = material("Headphone shell",(.018,.021,.032),.36,.51)
pad = material("Headphone pad",(.019,.032,.036),.79)
lens = material("Headphone beacon",(.042,.68,.65),.37,.23)
for side in (1,):
    center = (side*.762,6.91,.54)
    sphere("Stud headphone pad",center,(.121,.282,.242),pad,"Head")
    sphere("Stud headphone shell",(side*.887,6.92,.52),(.148,.273,.227),shell,"Head")
    tube("Stud headphone trim",[(side*1.013,6.92+.176*math.sin(a),.52+.152*math.cos(a))
                              for a in np.linspace(0,math.tau,48)],.016,lens,"Head")
tube("Stud crown band",[(.917*math.cos(a),6.82+1.42*math.sin(a),.24)
                       for a in np.linspace(0,math.pi,65)],.056,shell,"Head")
# Add an etched brass tab over the jacket and a collar index LED.
brass = material("Brushed gold",(.64,.36,.055),.37,.68)
sphere("Stud breast tab",coat.chest(.66,4.35,.17),(.11,.18,.042),brass,None)
tube("Stud collar beacon",[(.98,5.51,.94),(1.05,5.57,.94),(1.15,5.68,.93),
                          (1.22,5.76,.90)],.025,lens,"Chest")
silver = [material("Platinum",(.63*f,.60*f,.55*f)) for f in (.29,.56,.89,1.18,1.29)]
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
        path.append((x+root*(1-t)**3,y+.025*arch,z))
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
    end = 5.79+.91*u+.153*v+.198*math.sin(1.7*bundle)
    wave = .072*math.sin(19*u)+.043*v
    veil = bundle in (0,3,4,10,11,16,20)
    tone = silver[1:] if veil else silver[:4]
    lock([scalp(.23+.62*u,.02+.45*u+.035*v,.004),
          (root-.11,8.87+.075*v+.063*arc,depth+.18),
          (-.93+wave,8.06-.51*u,depth+.27),
          (-.57-.23*u-.83*wave,end,depth-.30+.062*v+.085*arc+.18*u**3)],
         random.uniform(.003,.011 if veil else .014),tone,
         motion="Veil" if veil else "Fringe")
for i in range(154):
    u = random.random()
    v = random.uniform(-1,1)
    lock([(.33-.24*u,7.66+.11*u,1.17-.22*u),
          (.06-.31*u,8.61+.083*v,1.58-.18*u),
          (-.74+.08*v,8.37-.15*u,1.12-.40*u),
          (-.63+.069*v,7.24+.32*u,.62-.15*u)],random.uniform(.005,.016),silver)
for i in range(196):
    u = random.random()
    v = random.uniform(-1,1)
    lock([(.33-.24*u,7.57+.16*u,1.23-.08*u),
          (.061-.59*u,8.63+.095*v,1.66-.041*u),
          (-.78+.069*v,7.86-.19*u,1.57-.067*u),
          (-.62-.08*u+.041*v,6.52+.57*u,1.12-.13*u)],
         random.uniform(.004,.016),silver)
for i in range(164):
    u = random.uniform(0,1)
    v = random.uniform(-1,1)
    a = .28+1.04*u+.045*v
    lock([scalp(a,.022+.021*v,.004),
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
    lock([(x,y,z),(x-.13+.055*v,y+.38,z+.14),
          (-.31+.092*v,8.39+.13*v,1.57),(-.67+.04*v,7.41+.24*v,1.37)],
         random.uniform(.003,.009),silver[:4])
# Sweep fine temple strands back over the short crop, converging behind
# the ear. Offset the bundles to leave the darker roots visible.
for i in range(103):
    a = .21+1.01*random.random()
    v = random.uniform(-1,1)
    lock([scalp(a,.018+.022*v,.006),
          scalp(a+.24,.19+.072*v,.123),
          scalp(a+.75,.32+.14*v,.184),
          scalp(a+1.18,.58+.15*v,.016)],
         random.uniform(.002,.007),silver[1:])
# Blend the crown into the temple below the swept outer layer.
for i in range(84):
    a = random.uniform(.32,.92)
    v = random.uniform(-1,1)
    lock([scalp(a-.15,.24+.063*v,.011),
          scalp(a+.28,.34+.06*v,.154),
          scalp(a+.55,.55+.09*v,.166),
          scalp(a+.95,.77+.078*v,.009)],
         random.uniform(.003,.008),silver[:4])
# Looser outer strands catch the backlight above the part.
for i in range(42):
    a = random.uniform(.11,.40)
    v = random.uniform(-1,1)
    lock([scalp(a,.09,.007),(.36+.07*v,8.59+.12*v,1.46),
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
    lock([scalp(a,.19+.042*v,.009),
          scalp(a+.24,.49+.062*v,.18),
          scalp(a+.78,.68+.051*v,.16),
          scalp(a+1.26,.62+.049*v,.01)],
         part.uniform(.003,.008),silver[:3])
# Tight waves curl under the headset at the jaw and nape.
for index in range(430):
    bundle = index % 29
    a = -.95-3.55*bundle/28
    spread = random.uniform(-.09,.09)
    y = 6.00+.32*math.sin(1.7*bundle)+.19*spread
    x = .94*math.sin(a)
    z = .28+.64*math.cos(a)
    lock([scalp(a,.52+.11*spread,.035),
          (x*1.22,7.44+spread,z+.08),
          (x*1.14,6.53+spread,z+.17),
          (x*.93,y,z+.23+.06*math.cos(bundle))],
         random.uniform(.005,.015),silver,motion="Curl")

# Gold harness catches over the chest move with the armor.
buckles = material("Gold harness catch",(.76,.44,.037),.46,.63)
for side in (-1,1):
    path = [(side*.77,4.27),(side*1.02,4.27),(side*1.05,4.43),
            (side*.80,4.43),(side*.77,4.27)]
    tube("Buckle harness catch",[coat.chest(x,y,.23) for x,y in path],
         .032,buckles,None)
# The dyed rear streak remains visible behind the raised ear cup.
rose = [material("Rose tint",(.46*f,.095*f,.22*f))
        for f in (.35,.62,.9,1.21)]
for index in range(178):
    a = random.uniform(.43,1.58)
    v = random.uniform(-1,1)
    lock([scalp(a,.24+.12*v,.013),
          (.49+.12*v,8.48+.15*v,.98-.36*a),
          (.94+.098*v,8.00+.135*v,.52-.25*a),
          (.76+.071*v,7.44+.18*v,.16-.29*a)],
         random.uniform(.005,.014),rose,motion="Sweep")
shade_locks()
export_actor(silver+rose)
