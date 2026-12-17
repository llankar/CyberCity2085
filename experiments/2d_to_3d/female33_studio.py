"""Arcade 33, long magenta side fringe, black headset and field jacket."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Ochre field straps", (.36, .21, .064))
coat.thread = material("Rose topstitch", (.34, .028, .129))
lining = material("Wine collar lining", (.126, .022, .073))
coat.outfit(material("Carbon field hide", (.032, .027, .035)),
            1.35, .50, lining, quilted=True)

shell = material("Headset black alloy", (.026, .035, .044), .32, .62)
pad = material("Headset rubber", (.020, .025, .030), .81)
signal = material("Headset sky blue", (.038, .24, .65), .32, .42)
sphere("Headset ear pad", (-.76, 6.99, .50), (.124, .34, .245), pad, "Head")
sphere("Headset ear cover", (-.90, 6.99, .49), (.15, .31, .224), shell, "Head")
tube("Headset blue rim", [(-1.033, 6.99+.22*math.sin(a), .49+.155*math.cos(a))
                          for a in np.linspace(0,math.tau,40)], .019,signal,"Head")
tube("Headset crown band", [(.94*math.cos(a),6.90+1.50*math.sin(a), .30)
                           for a in np.linspace(0,math.pi,65)], .041,shell,"Head")
sphere("Headset center cap",(-1.043,6.99,.49),(.023,.078,.073),shell,"Head")

pink = [material("Magenta dye", (.62*f, .013*f, .153*f))
        for f in (.24,.46,.69,.94,1.22)]
scalp = undercut(coat.tree,pink,feather=True)
for _ in range(520):
    u = random.random()
    v = random.uniform(-1,1)
    a = -.31-2.37*u
    coat.lock([scalp(a,.072+.37*u,.007),
               scalp(a+.31,.38+.32*u,.12+.043*v),
               scalp(a+.83,.61+.17*u,.18+.065*v),
               scalp(a+1.64,.72+.10*u,.034)],
              random.uniform(.004,.012),pink[:4])
for _ in range(540):
    u = random.random()
    v = random.uniform(-1,1)
    dim = random.randint(0,1)
    coat.lock([scalp(-.33+.63*u,.16+.55*u,.012),
               (.24+.48*u,8.57+.20*u+.095*v,1.71-.37*u),
               (.72+.24*u+.075*v,7.03-.45*u,1.55-.47*u),
               (.55+.36*u+.12*v,5.67+.88*u+.16*v,1.35-.52*u)],
              random.uniform(.0028,.014),pink[dim:],
              motion="Curl")

patch = material("Magenta indicator", (.61,.023,.20),.46)
x,y,z = coat.chest(-.78,4.76,.12)
sphere("Stud radio patch", (x,y,z),(.15,.16,.036),pad,None)
tube("Stud radio patch border", [(x+.115*math.cos(a),y+.12*math.sin(a),z+.033)
                               for a in np.linspace(0,math.tau,33)], .011,patch,"Chest")
shade_locks()
export_actor(pink)
