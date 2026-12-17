"""Arcade 29, copper wave, crimson scars and brown field webbing."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import studio_outerwear as coat
from studio_groom import shade_locks, undercut
from studio_human import export_actor, material, sphere, tube

coat.yellow = material("Brown leather webbing", (.107,.067,.039))
coat.thread = material("Copper stitched seams", (.24,.112,.069))
coat.outfit(material("Black leather laminate", (.031,.034,.044)),
            1.29, .46, coat.edge)
signal = material("Tarnished brass shoulder rivets",(.24,.137,.062),.34,.53)
graphite = material("Brushed grey collar fastener",(.141,.143,.152),.38,.68)
for side in (-1,1):
    for step in range(3):
        x,y,z = coat.chest(side*(.89+step*.085),4.90+step*.14,.38)
        sphere("Stud webbing rivet",(x,y,z),(.028,.033,.014),signal,None)
    x,y,z = coat.chest(side*.94,5.27,.45)
    rim = [(x+dx,y+dy,z+.020) for dx,dy in (
        (-.117,-.098),(-.117,.102),(.112,.102),(.112,-.098),(-.117,-.098),
    )]
    tube("Square field buckle",rim,.018,graphite,"Chest")

dark=[material("Vermilion fibers",(.39*f,.062*f,.036*f)) for f in (.35,.58,.82,1.10,1.53)]
scalp=undercut(coat.tree,dark,feather=True,close_sides=True)
for _ in range(565):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    crest=8.46-.18*u*u+.078*v+.064*math.sin(13*u)
    coat.lock([scalp(.44*u,.048+.26*abs(u),.011),
               (.55*u-.25+.085*v,crest,1.63-.29*u*u),
               (.55*u-.06,crest+.066,.55-.17*u*u),
               scalp(.84*u+2.86,.59+.14*u,.031)],
              random.uniform(.0035,.014),dark,motion="Sweep")
for _ in range(46):
    u=random.uniform(-1,1)
    v=random.uniform(-1,1)
    coat.lock([scalp(.44+.15*u,.12+.12*u,.02),
               (-.49+.15*u,8.17+.08*v,1.48-.12*u),
               (-.51+.11*u,7.62+.13*v,1.61-.08*u),
               (-.46+.21*u,7.11+.30*v,1.47-.21*u)],
              random.uniform(.0018,.0055),dark[1:],motion="Curl")
shade_locks()
export_actor(dark)
