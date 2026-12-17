"""Arcade 35, wet black fringe and lime shoulder shell."""
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Carbon field webbing", (.054,.061,.055))
coat.thread = material("Rust-red stitching", (.25,.056,.031))
coat.outfit(material("Dark graphite armor textile", (.036,.039,.047)),
            1.45, .55, coat.edge)
amber_shell = material("Lime polymer armor",(.34,.55,.045),.32,.57)
amber = material("Lime shoulder signal",(.38,.72,.034),.28,.45)
led = amber.node_tree.nodes.get("Principled BSDF")
led.inputs["Emission Color"].default_value = (.27,.65,.008,1)
led.inputs["Emission Strength"].default_value = .86
for item in bpy.context.scene.objects:
    if item.type=="MESH" and item.name.startswith(("Shoulder shell","Shoulder crest")):
        item.data.materials[0]=amber_shell
for side in (-1,1):
    x,y,z = coat.chest(side*1.03,5.25,.50)
    points = [(x+side*dx,y+dy,z+.032) for dx,dy in (
        (-.14,-.11),(-.08,.03),(.005,.15),(.135,.135),(.182,.02),
    )]
    tube("Angular shoulder lime signal",points,.022,amber,"Chest")

emblem = material("Copper red insignia",(.44,.054,.021),.38,.55)
x,y,z = coat.chest(-.85,4.92,.47)
tube("Angular copper-red harness emblem",[(x+dx,y+dy,z+.027) for dx,dy in (
     (-.10,-.08),(0,.12),(.101,-.073),(0,-.013),(-.10,-.08),
)],.016,emblem,"Chest")

dark=[material("Smoky slate fibers",(.029*f,.038*f,.048*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.48-.23*u*u+.076*v+.067*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.53*u-.27+.092*v,crest,1.64-.36*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(40):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (.54+.15*u,8.17+.08*v,1.48-.12*u),
               (.51+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.21+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
