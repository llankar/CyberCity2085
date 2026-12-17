"""Arcade 50, asymmetric coffee-brown crop, cyan headset and magenta badge."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Black radar webbing", (.052,.077,.079))
coat.thread = material("Blue-grey jacket topstitch", (.063,.136,.171))
collar = material("Petrol collar facing", (.024,.053,.069), .44)
coat.outfit(material("Black waterproof fabric", (.023,.038,.051)),
            1.58, .50, collar, quilted=True)

cyan = material("Headset cyan inlay", (.048,.49,.69),.38,.49)
shell = material("Headset graphite", (.023,.046,.054),.41,.63)
pink = material("Badge magenta inlay", (.66,.046,.29),.39)
sphere("Headset pad",(.765,6.99,.53),(.115,.33,.239),coat.edge,"Head")
sphere("Headset shell",(.901,6.99,.53),(.155,.312,.221),shell,"Head")
tube("Headset cyan ring",[(1.031,6.99+.231*math.sin(a),.53+.171*math.cos(a))
                        for a in np.linspace(0,math.tau,44)],.023,cyan,"Head")
tube("Headset hinged mount",[(.954,7.19,.47),(.955,7.38,.37),(.819,7.61,.28),
                             (.62,7.93,.19),(.33,8.23,.09)],.047,shell,"Head")
tube("Headset microphone boom",[(.975,6.86,.64),(.94,6.66,.86),(.67,6.46,1.14),
                                (.528,6.43,1.24)],.029,shell,"Head")
sphere("Headset boom capsule",(.514,6.425,1.268),(.071,.040,.032),shell,"Head")
x,y,z=coat.chest(.71,4.90,.14)
sphere("Stud radio tab",(x,y,z),(.125,.156,.043),shell,None)
tube("Stud pink badge chevron",[(x-.082,y+.028,z+.038),(x,y+.079,z+.055),
                                (x+.082,y+.028,z+.038)],.017,pink,"Chest")

hair = [material("Dark brown hair", (.093*f,.067*f,.047*f))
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
    end = 6.41+1.17*u+.13*v+.078*math.sin(31*u)
    coat.lock([scalp(.23+.81*u,.15+.48*u,.012),
               (-.13-.49*u,8.45-.18*u+.085*v,1.66-.37*u),
               (-.69-.18*u+.042*v,7.78-.43*u,1.72-.33*u+.064*v),
               (-.53-.36*u+.093*v,end,1.37-.49*u)],
              random.uniform(.0028,.010),hair[1:],motion="Curl")
shade_locks()
export_actor(hair)
