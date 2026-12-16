"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import export_actor, material, tube, steel
from studio_groom import shade_locks, undercut
from studio_outerwear import lock, outfit, tree

olive = material("Oilskin",(.024,.022,.031))
outfit(olive,1.61,.48,material("Graphite lining",(.026,.037,.046)), signal_stripes=True)
dark = [material("Charcoal",(.018*f,.024*f,.029*f)) for f in (.38,.65,.95,1.41,2.4)]
scalp = undercut(tree,dark,close_sides=True,feather=True)
# Short swept bundles, longer at the forehead. Roots and tips follow
# the sculpt so the cut remains closed during the listening turn.
for i in range(493):
    u = random.uniform(-1,1)
    v = random.uniform(-1,1)
    spread = abs(u)
    side = -1 if u < 0 else 1
    tuft = math.sin(17*u)
    path = []
    for t in np.linspace(0,1,25):
        arch = math.sin(math.pi*t)
        h = .033+.021*v+.22*t+(.87-.49*spread+.056*math.sin(26*u+3*t))*arch
        a = side*(.53*spread+(math.pi-1.36*spread)*t)
        a += .15*math.sin(18*u+5*t)*arch
        # Comb the sides closer to the fade, keeping the roots and
        # a little air under the centre of the sweep.
        loft = (.096+.032*v+.037*tuft)*arch*(1-.87*spread)
        x,y,z = scalp(a,h,.012+loft)
        wave = arch*math.sin(math.tau*t+u)
        path.append((x-.081*wave+.018*v,y+.072*arch*(1-t),z+.066*wave))
    # The projected paths inherit small changes of slope from the scalp
    # triangles. Relax only the exposed lengths, keeping both ends fixed.
    strand = np.asarray(path)
    for _ in range(3):
        strand[2:-2] = .25*strand[1:-3]+.5*strand[2:-2]+.25*strand[3:-1]
    tube("Lock",strand,random.uniform(.006,.018),random.choice(dark),"Head",True)

for i in range(255):
    u = random.uniform(-1,1)
    v = random.uniform(-1,1)
    x = .47*u
    depth = 1.41-.34*u*u
    # Offset the roots and sweep each tuft sideways from its own part.
    # The tips return over the crown, away from the single loose curl.
    bend = .175*math.sin(14*u+.16*v)
    crest = 8.26-.32*u*u+.068*v+.154*math.sin(17*u)
    sweep = .175*(1-u*u)
    lock([(x,7.58+.052*v+.03*math.sin(11*u),depth-.068),
          (x-.24+bend-sweep,crest,depth+.31+.58*bend),
          (x+.18-bend-sweep,crest+.051,.69),
          (x+.067*v,7.87-.22*u*u,.24)],random.uniform(.005,.017),dark,motion="Sweep")
for i in range(72):
    x = random.uniform(-.53,.49)
    offset = random.uniform(-.1,.1)
    # Break the continuous rim into swept tufts. The lock ends return
    # into the main mass rather than sticking out above the fade.
    wave = math.sin(29*x)
    lock([(x,7.63,1.3-.46*x*x),(x-.32+.12*wave,8.22+offset+.085*wave,1.69-.41*x*x),
          (x+.18,8.16+offset+.074*wave,.63),(x,7.91,.37)],.005,dark[1:],motion="Sweep")
# Follow the fine lock already visible in Oracle's Arcade reference.
# Keep the short flyaways together at the part, then curve the longer
# tips inward against the brow instead of ending in parallel wires.
curl = random.Random(1606)
for i in range(22):
    u = curl.uniform(-1,1)
    reach = 1.-abs(u)**1.5
    x = .317+.029*u
    lock([(x-.064,7.89,1.235),
          (x+.139+.013*u,7.77,1.42+.023*u),
          (x+.142+.009*u,7.46-.032*reach,1.511+.015*u),
          (x+.019-.117*reach,7.39-.117*reach+.014*u,1.407+.019*reach)],
         curl.uniform(.0011,.0026),dark,motion="Curl")
# Carry the front sweep back over the crown. The outer locks part on
# either side of the scalp pole, leaving daylight beneath their arch.
for i in range(84):
    u = random.uniform(-1,1)
    x = .255*u
    crest = 8.43-.15*u*u+random.uniform(-.118,.046)
    lock([(x-.05,7.88,1.12-.12*u*u),
          (x-.145,crest+.092,1.04),
          (x+.18,crest,.36),
          (x+.115,7.89-.08*u*u,.015)],random.uniform(.009,.018),dark[:4])
# Fine charcoal tufts break the top contour under the cool rim light.
rng = random.Random(1607)
for i in range(52):
    offset = rng.uniform(-.035,.035)
    u = (i%9)/8
    x = -.4+.79*u+offset
    side = math.sin(13*u)
    height = 8.41+.125*side+offset*2
    lock([(x,7.7,1.22-.26*u),
          (x-.37+.20*side,height+.05,1.66-.32*u),
          (x+.13,height,.49+.15*side),
          (x+.18,7.86,.28)],rng.uniform(.002,.005),dark[1:],motion="Sweep")
# Break the silhouette with a curled return at the temple. Keep the
# roots in the forelock so the side view never exposes a detached tip.
for _ in range(34):
    spread = rng.uniform(-.053,.053)
    lock([(-.22+spread,7.97,1.23),
          (-.58+spread,8.20+spread,1.34),
          (-.74+spread,7.82+spread,1.24),
          (-.57+spread,7.48+rng.uniform(-.09,.18),1.11)],
         rng.uniform(.0016,.0048),dark[1:],motion="Sweep")
# Fine secondary hairs catch the cool strip across the upper sweep.
# Vary the height within each small group and break up the bare temple.
for i in range(146):
    u = (i%16)/15.
    x = -.48+.99*u+rng.uniform(-.031,.031)
    wave = math.sin(17*u)
    crest = 8.42+.063*wave+rng.uniform(-.055,.046)
    lock([(x,7.71,1.26-.26*x*x),
          (x-.218+.091*wave,crest,1.63-.48*x*x),
          (x+.13,crest-.065,.63+.084*wave),
          (x+.04,7.85,.21)],rng.uniform(.0012,.003),dark[1:],motion="Sweep")
# Fill the inside of the left curl with shorter strands that start
# on the temple itself. Leave the outside wisps free of the dense core.
fill = random.Random(1608)
for _ in range(84):
    a = fill.uniform(-.91,-.44)
    strand_root = scalp(a,fill.uniform(.015,.13),.006)
    offset = fill.uniform(-.056,.058)
    high = fill.uniform(7.99,8.17)
    lock([strand_root,
          (-.69+offset,7.85+offset,1.31+offset),
          (-.54+offset,high,1.38+offset),
          (-.21+offset,7.94,.97)],fill.uniform(.004,.009),dark[:3])
# A short, dense return behind the flyaways at the outer edge. The
# broad locks start at the hairline and tuck back into the crown.
for _ in range(56):
    spread = fill.uniform(-.075,.075)
    bias = fill.uniform(-.044,.044)
    lock([(-.38+spread,7.63+bias,1.22),
          (-.72+spread,8.12+bias,1.29+spread),
          (-.38+spread,8.43+bias,.86),
          (-.18+spread,7.95,.43)],fill.uniform(.007,.013),dark[:4],motion="Sweep")
# Smooth the projected temple paths over the individual scalp triangles.
# The shorter hairs lie flatter and stay dark below the part.
for i in range(174):
    u = rng.uniform(.72,1.66)
    t0 = rng.uniform(.08,.42)
    sweep = rng.uniform(.22,.51)
    arch = rng.uniform(.021,.046)
    path = np.array([scalp(u+sweep*t,t0+.145*t,.012+arch*math.sin(math.pi*t))
                     for t in np.linspace(0,1,17)])
    for _ in range(6):
        path[1:-1] = .25*path[:-2]+.5*path[1:-1]+.25*path[2:]
    tube("Lock",path,rng.uniform(.0015,.0044),rng.choice(dark[:3]),"Head",True,sides=5)
# The second loose strand crosses the temple at a different height.
for index in range(25):
    spread = random.uniform(-.034,.034)
    lock([(-.27+spread,7.89,1.24),
          (-.51+spread,7.79,1.61),
          (-.22+spread,7.33,1.65),
          (-.39+spread,7.31+abs(spread),1.49)],.0045,dark,motion="Curl")
for index in range(85):
    offset = random.uniform(-.06,.06)
    tuft = index % 4 / 3
    lock([(.18-.44*tuft,7.99,1.12+offset),
          (-.22-.48*tuft,8.52,1.54+offset),
          (-.13-.49*tuft,7.59,1.58+offset),
          (-.13-.19*tuft,7.51-.22*tuft+offset,1.63-.23*tuft)],
         random.uniform(.003,.011),dark,motion="Curl")
shade_locks()
export_actor(dark)
