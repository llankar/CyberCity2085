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

from studio_necklace import necklace
from studio_groom import shade_locks, undercut
from studio_tailoring import fabric_uv, jacket, torso, zipper

green = material("Bottle green", (.009,.078,.042))
lapel = material("Dark nylon", (.012,.048,.045))
amber = material("Woven orange", (.93,.21,.023))
ink = material("Ink", (.006,.021,.022))
copper = [material("Copper", (.42*f,.081*f,.006*f)) for f in (.29,.54,.88,1.23,1.69)]

# Open jacket with a ribbed tank top following the actor's chest.
shell("Undersuit",lambda x,y,z: y < 4.17+.41*smooth(.0,1.0,abs(x)) or z<.1 and y<5.4,cloth,.004)
shell("Trousers",lambda x,y,z: y<.7,cloth,.009)


def riding_guard(sign):
    """Folded leather spat secured to the two upper boot straps."""
    shin = "ShinL" if sign > 0 else "ShinR"
    def panel(u, v, lift=0):
        y = -6.79 + 1.18*v + .13*u*u*(1-2*v) - .07*u
        x = sign*(2.15-.19*(y+6.8)+u*(.365+.125*v))
        z = .69+.117*v-.092*abs(u)**2.7+.058*(1-abs(u)) + lift
        return x, y, z

    span = np.linspace(-1,1,25)
    rows = [[panel(u,v) for u in span] for v in np.linspace(0,1,21)]
    if sign < 0:
        rows.reverse()
    guard = grid("Boot guard",rows,lapel,shin)
    apply(guard,"SOLIDIFY",thickness=.009,offset=-1)
    for u in [-.91,.91]:
        tube("Boot binding",[panel(u,v,.01) for v in np.linspace(.035,.965,22)],.019,ink,shin)
    for v in [.76,.85]:
        tube("Spat braid",[panel(u,v,.018) for u in span[15:23]],.018,amber,shin)
    for u in [-.71,.71]:
        sphere("Stud spat",panel(u,.16,.012),(.045,.044,.024),steel,shin)


for side in [-1,1]:
    riding_guard(side)
    jacket_cut, saddle = jacket(side, green, lapel, ink, amber)
    def folded(t, h, lift=0):
        # Roll the front edge out over the clavicle. Keep the centre back
        # and padded neck facing fixed while the two lapels open into a V.
        flare = smooth(.18,1,h)*smooth(.28,0,t)
        a = .65 + (math.pi-.65)*t + .238*flare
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
        height = 4.51+1.53*h+.33*t-.42*h*math.exp(-t*9)
        height += .11*side*h*math.exp(-5*t)-.09*throat*turn
        # Fold the stand out over the shoulder. The front point and
        # the high back stay put while the side dips away from the jaw.
        fold = smooth(.025,.16,t)*smooth(.58,.26,t)*smooth(.36,.98,h)
        height -= (.142-.026*side)*fold
        width += .087*fold
        # Give the trapezius room below the padded ribs. Taper to zero
        # before the zip, back seam and top edge of the stand.
        shoulder = smooth(.12,.27,t)*smooth(.60,.40,t)
        width += .028*shoulder*smooth(.28,.48,h)*smooth(.84,.59,h)
        target = (side*width*math.sin(a),height+.055*h*math.sin(11*t),
                  .24+(1.22+.31*h+roll+lift)*math.cos(a)+.53*math.exp(-t*8)+.145*flare)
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
    # Turn the lining inwards under the rolled top. Compress each pad
    # along the diagonal stitch channels and taper it at both ends.
    def lining_pad(u, v):
        t = .19+.81*u
        h = .46+.506*v
        channel = math.sin(math.pi*(9*u-.81*v))**2
        loft = .082*channel**.48*math.sin(math.pi*v)**.55
        # Feather the quilt into the stand at the clavicle. Otherwise
        # the lower ends of the padded ribs clip the shoulder and chain.
        relief = smooth(.46,.79,h)
        # A plain lower band continues behind the shoulder. Keep the
        # deep quilting above the shoulder line as the camera turns.
        rib = smooth(.74-.24*smooth(.36,.6,t),.91,h)
        inset = .018+.031*relief+loft*rib*smooth(0,.1,u)
        return folded(t,h,-inset)
    padded = [[lining_pad(u,v) for u in np.linspace(0,1,109)]
              for v in np.linspace(0,1,26)]
    if side > 0:
        padded.reverse()
    insert = grid("Storm padding",padded,ink,"Chest")
    fabric_uv(insert,padded)
    apply(insert,"SOLIDIFY",thickness=.003,offset=-1)
    tube("Inner braid",[folded(t,.956,-.074) for t in np.linspace(.19,1,72)],
         .018,lapel,"Chest")
    # Bind the raw end of the quilt and run two rows of saddle stitches
    # down the turnback, following the opening rather than the neck.
    tube("Inner return",[lining_pad(0,v) for v in np.linspace(0,1,37)],
         .023,ink,"Chest")
    for t in (.144,.166):
        for i in range(14):
            tube("Collar stitch",[folded(t,.47+.034*(i+u),-.046)
                                  for u in (.08,.41,.76)],.007,steel,"Chest")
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
    # Space the teeth by distance along the turned facing, not row index.
    # One uninterrupted track from the hem through the lapel. A separate
    # lower row would poke through the facing where the patterns overlap.
    rail = np.array([jacket_cut(t,.006,.117) for t in np.linspace(.04,.628,116)[:-1]]
                    +[folded(0,h,.02) for h in np.linspace(0,.956,96)])
    length = np.r_[0,np.cumsum(np.linalg.norm(np.diff(rail,axis=0),axis=1))]
    tube("Storm zip tape",rail+(-side*.028,0,.051),.03,ink,torso)
    for d in np.arange(.024,length[-1],.062):
        p = np.array([np.interp(d,length,axis) for axis in rail.T])
        tube("Zip tooth",[p+(side*x,0,.074) for x in (-.068,-.014)],.016,zipper,torso)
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


necklace(tree, steel, label="Chain", height=4.88, width=.91,
         rise_amount=.43, clearance=.0033, shoulder_gap=.00165)
tube("Tag",trace([(-.093,4.90),(-.042,4.75),(.073,4.78),(.026,4.93),(-.093,4.90)],.034),.027,steel,None)
for line in [[(.32,5.6),(.45,5.79),(.53,5.58),(.46,5.45),(.52,5.30)],
             [(.32,5.52),(.42,5.63),(.44,5.55),(.39,5.48),(.43,5.37)]]:
    tube("Neck circuit",trace(line,.007),.015,ink,None)

scalp = undercut(tree,copper,feather=True,close_sides=True)


def sweep(controls, width, colour, loose=False):
    p = np.array(controls)
    path = [(1-t)**3*p[0]+3*(1-t)**2*t*p[1]+
            3*(1-t)*t*t*p[2]+t**3*p[3] for t in np.linspace(0,1,23)]
    strand = tube("Lock",path,width,colour,"Head",True)
    if loose:
        strand["motion"] = "Curl"


# Lift the fringe from the actual forehead. Each bundle curls back above
# the roots, then falls into the next one toward the shaved temple.
for i in range(226):
    group = i%19
    u = group/18
    v = random.uniform(-1,1)
    angle = -.84+1.56*u+.079*v
    root = scalp(angle,.029+.041*v+.078*u+.032*math.sin(13*u),.002)
    x,y,z = root
    height = .19+.34*u+.073*math.cos(3*group)+.056*v
    comb = .14+.062*math.sin(17*u)+.038*v
    # Turn the temple ends into the crest. Extending every tip by the
    # same amount left a comb of horizontal spikes in front view.
    temple = smooth(.38,0,u)
    sweep([root,(x+comb,y+.19,z+.096+.04*v),
           (x-.067,y+height+.23,z+.18+.063*v),
           (x-.44+.38*temple+.037*v,y+height-.12+.08*temple,z-.12-.13*temple)],
          random.uniform(.004,.014),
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
    crest = 8.25+.11*math.sin(math.pi*u)+.065*v+.055*math.sin(group*4)
    # Sweep the front bundles across the brow. Expose the clipped
    # temple on the part side and let fine hairs escape the outer arc.
    front = smooth(.59,.05,u)
    drift = front*(.16+.056*math.cos(group*1.7))
    if fly:
        crest += random.uniform(.04,.135)
    tip = 7.22+.16*v if loose else 7.47+.40*u+.15*v+.1*math.sin(group)
    flick = random.uniform(.014,.11) if fly else 0
    controls = [
        scalp(.68+1.42*u,.12+.16*u+.05*v,.003),
        (x+.21-drift,crest+.64,depth+.07),
        (-1.53+.13*v+.43*u**3-flick-drift,crest-.31,depth+.17),
        (-.52+.105*v-.22*u+.32*u**3-flick,tip-.29*u**3,1.39 if loose else depth-.24+.42*u**3)]
    width = random.uniform(.002,.005) if loose or fly else random.uniform(.007,.021)
    sweep(controls,width,random.choice(copper),loose)

# Break the silhouette with lighter wisps around the outside of the curl.
for i in range(74):
    v = random.uniform(-1,1)
    root = scalp(-.50+.13*v,.02+.11*random.random(),.005)
    sweep([root,(-.57,8.03+.09*v,1.68),(-1.12+.12*v,7.71+.14*v,1.54),
           (-.56+.085*v,7.42+.18*v+random.uniform(-.11,.12),1.36+.056*v)],
          random.uniform(.002,.005),random.choice(copper),loose=True)

shade_locks()
export_actor(copper)
