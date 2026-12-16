"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import (apply, body, cloth, export_actor, grid, material, position,
                          shell, smooth, sphere, steel, tube)

from studio_groom import shade_locks, undercut
from studio_tailoring import fabric_uv, jacket, torso

green = material("Bottle green", (.009,.078,.042))
lapel = material("Dark nylon", (.012,.048,.045))
amber = material("Woven orange", (.93,.21,.023))
ink = material("Ink", (.006,.021,.022))
copper = [material("Copper", (.42*f,.081*f,.006*f)) for f in (.29,.54,.88,1.23,1.69)]

# Open jacket with a ribbed tank top following the actor's chest.
shell("Undersuit",lambda x,y,z: y < 4.17+.41*smooth(.0,1.0,abs(x)) or z<.1 and y<5.4,cloth,.004)
shell("Trousers",lambda x,y,z: y<.7,cloth,.009)
for side in [-1,1]:
    jacket_cut, saddle = jacket(side, green, lapel, ink, amber)
    def folded(t, h, lift=0):
        a = .65 + (math.pi-.65)*t
        # Bias-cut stand with compression folds below the turned leather edge.
        crease = h-.65+.15*math.sin(5*t)+.06*side
        roll = .14*math.sin(math.pi*h)-.072*math.exp(-(crease/.09)**2)
        roll += .022*math.cos(19*t+6*h)*math.sin(math.pi*t)
        throat = math.exp(-((t-.36)/.27)**2)
        turn = smooth(.46,1,h)
        compression = math.sin(math.pi*h)*(.058*math.sin(13*h+7*t+side)
                       +.043*math.sin(16*t-9*h))
        width = 1.04+.48*h+roll+lift-.45*throat+compression
        width += .14*turn*math.exp(-8*t)
        height = 4.51+1.76*h+.33*t-.42*h*math.exp(-t*9)
        height += .11*side*h*math.exp(-5*t)-.09*throat*turn
        target = (side*width*math.sin(a),height+.055*h*math.sin(11*t),
                  .24+(1.22+.31*h+roll+lift)*math.cos(a)+.53*math.exp(-t*8))
        # Pin the bottom of the lapel to the same pattern as the zip.
        blend = smooth(0,.71,h) * smooth(.35,0,t) + smooth(0,.35,t)
        if blend >= 1:
            return target
        foot = jacket_cut(.628+.344*h,.006+.74*t,.097+lift)
        return tuple(p+(q-p)*blend for p,q in zip(foot,target))
    span = np.linspace(0,1,72)
    rows = [[folded(t,h) for t in span] for h in np.linspace(0,1,36)]
    collar = grid("Storm collar",rows,lapel,torso)
    fabric_uv(collar,rows)
    apply(collar,"SOLIDIFY",thickness=.008,offset=0)
    # A bias panel joins the shoulder seam to the stand, including the
    # hollow that opens over the clavicle when the arm swings back.
    bridge = []
    for t in np.linspace(0,1,39):
        inner = Vector(folded(.08+.51*t,.43+.12*math.sin(math.pi*t),.046))
        outer = Vector(saddle(.105,.95-.68*t,.028))
        bridge.append([tuple(inner.lerp(outer,float(u))+
                      Vector((0,.042*math.sin(math.pi*u),0))) for u in np.linspace(0,1,16)])
    gusset = grid("Storm gusset",bridge,lapel,"Chest")
    fabric_uv(gusset,bridge)
    apply(gusset,"SOLIDIFY",thickness=.006,offset=0)
    # Carry the rear seam under the shoulder returns up to the collar.
    back = []
    for v in np.linspace(0,1,24):
        row = []
        for u in np.linspace(0,1,39):
            x = (1.68-.45*v)*u
            y = 4.29+.23*u*u+v*(1.46-.18*u*u)
            z = -.978+.20*u*u+.27*v**4-.057*math.sin(math.pi*v)*math.cos(5*u)
            row.append((side*x,y,z))
        back.append(row)
    yoke = grid("Storm back",back,green,torso)
    fabric_uv(yoke,back)
    if side > 0:
        yoke.data.flip_normals()
    apply(yoke,"SOLIDIFY",thickness=.007,offset=0)
    tube("Storm welt",back[0],.033,ink,torso)
    tube("Storm stitch",back[1],.011,steel,torso)
    cuff = [[folded(t,h,.071) for t in span] for h in np.linspace(.76,1,12)]
    trim = grid("Storm collar binding",cuff,green,"Chest")
    fabric_uv(trim,cuff)
    apply(trim,"SOLIDIFY",thickness=.006,offset=0)
    tube("Piping",[folded(t,1,.034) for t in span],.061,ink)
    tube("Facing",[folded(0,h,.02) for h in np.linspace(0,1,36)],.064,green,torso)
    sphere("Facing cap",folded(0,1,.028),(.065,.065,.065),ink,"Chest")
    # Turn the leather over the zipper side and finish its cut end.
    for h in np.linspace(.80,.98,3):
        tube("Lapel stitch",[folded(t,h,.093) for t in np.linspace(.018,.087,12)],.009,ink)
    tube("Collar seam",[folded(t,.76,.101) for t in span],.018,ink)
    for i in range(34):
        tube("Collar stitch",[folded((i+u)/34,.826,.106) for u in (.1,.42,.76)],
             .009,steel)
    for h in (.48,.85):
        sphere("Stud collar",folded(.025,h,.125),(.048,.048,.048),steel,"Chest")
    # Turn the facing back under the collar to meet the shirt. The inner
    # edge follows the clavicle instead of exposing the sleeve lining.
    def facing(t, u):
        a = -.48+3.46*t
        x = 1.22+.24*u+.08*math.cos(a)-.08*math.sin(a)
        y = 4.64+(.72+.38*u)*math.sin(a)-.09*math.sin(math.pi*u)
        z = .29+(.91+.08*u)*math.cos(a)+.03*math.sin(13*u+8*t)
        return (side*x,y,z)
    lining = [[facing(t,u) for u in np.linspace(0,1,20)] for t in np.linspace(0,1,48)]
    facing_mesh = grid("Jacket lining",lining,ink,"Chest")
    fabric_uv(facing_mesh,lining)
    apply(facing_mesh,"SOLIDIFY",thickness=.006,offset=0)

# Trace the pendant and angular neck implant directly on the sculpt.
tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                            [p.vertices[:] for p in body.data.polygons])


def trace(points, lift):
    path = []
    for a,b in zip(points,points[1:]):
        for t in np.linspace(0,.99,10):
            x,y = np.array(a)*(1-t)+np.array(b)*t
            hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
            if hit is None:
                raise ValueError((x,y))
            path.append((x,y,-hit.y*10+lift))
    return path


# Carry the knit down to the belt without a cut across the pectorals.
# Bias folds fan out from the side seam and compress above the waist.
def knit_row(drop):
    row = []
    for x in np.linspace(-1.16,1.16,97):
        neckline = 4.41+.51*x*x
        y = neckline-drop
        hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
        if hit is None:
            raise ValueError(("Missing shirt support",x,y))
        ease = smooth(.11,.46,drop)*smooth(.0,.48,y)
        fold = .0
        for anchor, slope, width, height in [(3.94,.37,.09,.036),
                (3.77,.27,.12,.028),(2.83,-.25,.12,.049),(1.72,.35,.15,.062),
                (1.38,.22,.11,.056),(.91,-.26,.14,.075),(.56,-.11,.1,.049)]:
            q = (y-anchor-slope*x-.09*math.cos(3*x+anchor*4))/width
            fold += height*(math.exp(-q*q)-.46*math.exp(-((q+1.4)**2)))
        offset = .078 + ease*(.032+fold+.012*math.sin(11*x+2*y))
        row.append((x,y,-hit.y*10+offset))
    return row


rows = [knit_row(d) for d in np.linspace(0,4.7,112)]
shirt = grid("Crew neck",rows,cloth)
shirt.data.flip_normals()
apply(shirt,"SOLIDIFY",thickness=.004,offset=-1)
# The folded binding sits outside the panel and turns with the neckline.
band = []
for t in np.linspace(0,1,12):
    roll = .025+.023*math.sin(math.pi*t)
    band.append([(x,y,z+roll) for x,y,z in knit_row(.155*t)])
binding = grid("Ribbing binding",band,cloth)
binding.data.flip_normals()
apply(binding,"SOLIDIFY",thickness=.003,offset=-1)
tube("Ribbing",band[0],.024,cloth,None)
tube("Ribbing cord",band[-1],.012,ink,None)
for i in range(0,96,2):
    tube("Ribbing stitch",[(x,y,z+.009) for x,y,z in band[8][i:i+2]],
         .006,lapel,None)
# Project a closed loop onto the clavicles from above and in front
# instead of sinking a straight return through the trapezius.
def chain_contact(angle):
    sn, cs = math.sin(angle), math.cos(angle)
    x = .91*sn
    rise = smooth(.0,.86,abs(sn))
    y = 4.88+.43*abs(sn)**1.4+.19*(1-cs)
    direction = Vector((.16*sn,-cs,.64*rise)).normalized()
    start = position(x,y,.23)+direction*.26
    hit,normal,_,_ = tree.ray_cast(start,-direction)
    if hit is None:
        raise ValueError(("Missing clavicle contact",angle))
    p = (hit+.0033*normal)*10
    return (p.x,p.z-8.1676,-p.y)


# Relax a coarse chain under tension. Keep the pendant at the sternum
# and project each displaced contact back outside the skin.
loop = np.array([chain_contact(t) for t in np.arange(128)*math.tau/128])
for _ in range(105):
    relaxed = (np.roll(loop,1,axis=0)+2*loop+np.roll(loop,-1,axis=0))*.25
    for i in range(1,len(loop)):
        p = position(*relaxed[i])
        hit,normal,_,_ = tree.find_nearest(p)
        gap = (p-hit).dot(normal)
        if gap < .0032:
            p += normal*(.0032-gap)
        loop[i] = p.x*10,p.z*10-8.1676,-p.y*10
loop = np.vstack([loop,loop[0]])
arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(loop,axis=0),axis=1))]
count = 2*round(arc[-1]/.071)
samples = np.linspace(0,arc[-1],count*4+1)
chain = np.column_stack([np.interp(samples,arc,axis) for axis in loop.T])
tube("Chain",chain,.0065,steel,None)
for i in range(0,len(chain)-1,4):
    p = Vector(chain[i])
    along = (Vector(chain[i+2])-Vector(chain[(i-2)%(len(chain)-1)])).normalized()
    across = along.cross(Vector((0,0,1))).normalized()
    if i%8 == 0:
        across = across*.32+along.cross(across)*.947
    link = [tuple(p+.025*math.cos(a)*along+.014*math.sin(a)*across)
            for a in np.linspace(0,math.tau,13)]
    tube("Chain link",link,.0055,steel,None)
tube("Tag",trace([(-.093,4.90),(-.042,4.75),(.073,4.78),(.026,4.93),(-.093,4.90)],.034),.027,steel,None)
for line in [[(.32,5.6),(.45,5.79),(.53,5.58),(.46,5.45),(.52,5.30)],
             [(.32,5.52),(.42,5.63),(.44,5.55),(.39,5.48),(.43,5.37)]]:
    tube("Neck circuit",trace(line,.007),.015,ink,None)

scalp = undercut(tree,copper)


def sweep(controls, width, colour):
    p = np.array(controls)
    path = [(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+
            3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,23)]
    tube("Lock",path,width,colour,"Head",True)


# Lift the fringe from the actual forehead. Each bundle curls back above
# the roots, then falls into the next one toward the shaved temple.
for i in range(226):
    group = i%19
    u = group/18
    v = random.uniform(-1,1)
    angle = -.84+1.56*u+.079*v
    root = scalp(angle,.029+.041*v+.078*u+.032*math.sin(13*u),.002)
    x,y,z = root
    height = .30+.12*u+.073*math.cos(3*group)+.056*v
    comb = .14+.062*math.sin(17*u)+.038*v
    sweep([root,(x+comb,y+.19,z+.096+.04*v),
           (x-.067,y+height+.23,z+.18+.063*v),
           (x-.44,y+height-.12,z-.05)],random.uniform(.005,.017),
          copper[random.choice([0,1,1,2,2,3])])

# Offset families of arcs across the part, from the front curl to the crown.
for i in range(342):
    group = i%29
    u = group/28
    v = random.uniform(-1,1)
    loose = group < 3
    fly = i < 32
    x = .51-.24*u+.085*v
    depth = 1.36-1.48*u+.035*v
    crest = 8.33+.16*math.sin(math.pi*u)+.065*v+.055*math.sin(group*4)
    if fly:
        crest += random.uniform(.05,.17)
    tip = 7.18+.16*v if loose else 7.47+.40*u+.15*v+.1*math.sin(group)
    flick = random.uniform(.014,.11) if fly else 0
    controls = [
        scalp(.68+1.42*u,.12+.16*u+.05*v,.003),
        (x+.12,crest+.22,depth+.07),
        (-1.43+.13*v+.43*u**3-flick,crest-.04,depth+.17),
        (-.52+.105*v-.22*u+.32*u**3-flick,tip-.29*u**3,1.39 if loose else depth-.24+.42*u**3)]
    width = random.uniform(.003,.007) if loose or fly else random.uniform(.009,.025)
    sweep(controls,width,random.choice(copper))

# Break the silhouette with lighter wisps around the outside of the curl.
for i in range(74):
    v = random.uniform(-1,1)
    root = scalp(-.50+.13*v,.02+.11*random.random(),.005)
    sweep([root,(-.57,8.15+.09*v,1.68),(-1.07+.12*v,7.81+.14*v,1.54),
           (-.54+.17*v,7.33+.18*v+random.uniform(-.11,.12),1.39+.08*v)],
          random.uniform(.003,.012),random.choice(copper))

shade_locks()
export_actor(copper)
