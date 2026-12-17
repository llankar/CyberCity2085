"""Arcade 41, swept curls and bronze shoulder armor."""
import math
import random
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, tube

coat.yellow = material("Slate armor webbing", (.055,.058,.068))
coat.thread = material("Bronze stitching", (.21,.115,.039))
coat.outfit(material("Dark graphite armor textile", (.036,.039,.047)),
            1.45, .55, coat.edge)
amber_shell = material("Brushed bronze shoulder armor",(.41,.211,.041),.32,.57)
amber = material("Warm orange armor marker",(.60,.23,.022),.28,.45)
led = amber.node_tree.nodes.get("Principled BSDF")
led.inputs["Emission Color"].default_value = (.72,.19,.012,1)
led.inputs["Emission Strength"].default_value = .86
for item in bpy.context.scene.objects:
    if item.type=="MESH" and item.name.startswith(("Shoulder shell","Shoulder crest")):
        item.data.materials[0]=amber_shell
for side in (-1,1):
    x,y,z = coat.chest(side*1.03,5.25,.50)
    points = [(x+side*dx,y+dy,z+.032) for dx,dy in (
        (-.14,-.11),(-.08,.03),(.005,.15),(.135,.135),(.182,.02),
    )]
    tube("Angular shoulder orange marker",points,.022,amber,"Chest")

metal = material("Satin titanium sternum clasp",(.13,.21,.23),.34,.66)
x,y,z = coat.chest(.38,4.90,.32)
tube("Staggered sternum clasp",[(x+dx,y+dy,z+.032) for dx,dy in (
     (-.20,-.11),(-.10,.10),(.10,.18),(.25,.11),(.18,-.03),
)],.033,metal,"Chest")

dark=[material("Smoky slate fibers",(.061*f,.046*f,.035*f)) for f in (.35,.58,.82,1.10,1.53)]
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
               (.43+.15*u,8.17+.08*v,1.48-.12*u),
               (.42+.11*u,7.62+.13*v,1.61-.08*u),
               (.34+.21*u,7.21+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
