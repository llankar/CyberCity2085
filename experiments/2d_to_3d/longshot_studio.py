"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import (apply, export_actor, grid, hair, leather,
                          shell, smooth, sphere, steel, tube)


from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import body, material, position
from studio_groom import undercut
from studio_tailoring import fabric_uv, torso

knit = material("Mulberry jersey", (.105,.033,.122))
binding = material("Purple binding", (.054,.016,.072))
web = material("Carbon webbing", (.019,.014,.026))
edge = material("Graphite edging", (.054,.047,.07))
violet = material("Violet enamel", (.43,.021,.285))
plate = material("Blued plate", (.076,.081,.11))
tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                            [p.vertices[:] for p in body.data.polygons])


def front(x, y, lift):
    hit = tree.ray_cast(position(x,y,3), Vector((0,1,0)))[0]
    if hit is None:
        raise ValueError((x,y))
    return (x,y,-10*hit.y+lift)


def panel(name, rows, mat, thickness, bind=torso):
    obj = grid(name, rows, mat, bind)
    fabric_uv(obj,rows)
    apply(obj,"SOLIDIFY",thickness=thickness,offset=0)
    return obj


# The jersey continues underneath both front panels. Its bound edge
# follows the chest rather than bridging the hollow above the sternum.
shell("Undersuit",lambda x,y,z: .06<y<3.99 and abs(x)<1.76,knit,.005)
shell("Trousers",lambda x,y,z: y<.66, leather, .008)
rows = []
for t in np.linspace(0,1,32):
    row = []
    for x in np.linspace(-1.15,1.15,81):
        y = 3.42+t*(.92+.45*x*x)
        row.append(front(x,y,.078+.016*math.sin(11*y+3*x*x)*(1-t)))
    rows.append(row)
panel("Neck knit",rows,knit,.004)
tube("Ribbing",rows[-1],.042,binding,torso)
tube("Neck stitch",rows[-3],.009,knit,torso)


def wrist_guard(side):
    # Project each section onto the forearm so the binding meets the
    # asymmetric wrist even at the thumb side of the glove.
    elbow = Vector((side*3.13,3.49,.13))
    wrist = Vector((side*4.12,2.60,1.56))
    axis = (wrist-elbow).normalized()
    u = axis.cross(Vector((0,0,1))).normalized()
    v = axis.cross(u)
    bind = "ForearmL" if side > 0 else "ForearmR"
    rows = []
    for t in np.linspace(-.71,.19,21):
        center = wrist+axis*float(t)
        section = []
        for a in np.arange(48)*math.tau/48:
            radial = math.cos(a)*u+math.sin(a)*v
            ray = Vector((radial.x,-radial.z,radial.y))
            distance = tree.ray_cast(position(*center),ray,.09)[3]
            if distance is None:
                raise ValueError(("Wrist binding",side,t,a))
            lift = .074+.023*math.cos(3*a)*math.sin(math.pi*(t+.71)/.9)
            section.append(tuple(center+radial*(10*distance+lift)))
        rows.append(section+[section[0]])
    panel("Gloves binding",rows,leather,.007,bind)
    for i in [0,-1]:
        tube("Wrist piping",rows[i],.036,edge,bind)
    tube("Wrist stitch",rows[2],.013,binding,bind)
    panel("Wrist band",rows[6:13],web,.015,bind)
    for i in [6,12]:
        tube("Wrist trim",rows[i],.025,binding,bind)


for side in [-1,1]:
    wrist_guard(side)
    # Cut a shallow armhole between the two harness ends. The side
    # panels tuck under the straps and meet at the back seam.
    def wrap(u,t,lift=0):
        a = .55+u*(math.pi-.55)
        s,c = math.sin(a),math.cos(a)
        y = .32+t*(4.42-.91*math.exp(-((a-1.54)/.54)**2))
        keys = [.32,1,2,3.3,4,4.74]
        width = np.interp(y,keys,[1.97,1.88,1.68,1.62,1.82,1.86])
        front_z = np.interp(y,keys,[1.47,1.52,1.51,1.45,1.52,1.33])
        back_z = np.interp(y,keys,[-1.11,-.98,-.49,-.41,-.57,-.72])
        r = lift+.016*math.sin(13*y+3*s)*math.sin(math.pi*t)
        x = (width+r)*s**.80
        z = (front_z+back_z)*.5+((front_z-back_z)*.5+r)*math.copysign(abs(c)**.72,c)
        return side*x,y,z

    body_rows = [[wrap(u,t) for u in np.linspace(0,1,68)] for t in np.linspace(0,1,54)]
    panel("Jacket",body_rows,leather,.007)
    for h in (0,1):
        tube("Armhole binding",[wrap(u,h,.032) for u in np.linspace(0,1,86)],.039,web,torso)
    tube("Armhole stitch",[wrap(u,.978,.044) for u in np.linspace(0,1,86)],.009,edge,torso)
    for h in (.18,.44,.69):
        band = [[wrap(u,t,.072) for u in np.linspace(.075,.72,45)]
                for t in np.linspace(h,h+.083,8)]
        panel("Harness band",band,web,.006)
        for t in (h+.008,h+.075):
            tube("Side seam",[wrap(u,t,.107) for u in np.linspace(.075,.72,45)],.009,edge,torso)

    def lapel(t, f):
        angle = .76 + t*(math.pi-.76)
        return (side*(1.09+.18*f)*math.sin(angle), 4.78+1.24*f+.38*t-.59*f*math.exp(-t*11),
                .17+(1.11+.12*f)*math.cos(angle)+(.48-.27*f)*math.exp(-t*7))
    rows = [[lapel(t,f) for t in np.linspace(0,1,60)] for f in np.linspace(0,1,24)]
    panel("Raised lapel",rows,leather,.009)
    tube("Edge",rows[-1],.034,edge)
    tube("Inner piping",rows[-3],.011,web)
    tube("Front seam",[r[0] for r in rows],.036,web)
    for t in (.11,.139,.168):
        tube("Lapel tab",[lapel(t,f) for f in np.linspace(.78,1,9)],.032,violet)

    # A continuous path across each shoulder from waist to back.
    # Dimensions are measured on the sculpt, in decimetres.
    def strap(t, f, lift=0):
        a = min(math.pi,max(0,t))
        rise = math.sin(a)
        y = 4.99+.86*rise+min(0,t,math.pi-t)
        x = .86+.18*smooth(3.55,5.25,y)+.26*rise
        width = .77-.12*rise+.16*smooth(4.5,3.8,y)
        h = f-.5
        x += h*width
        z = .17+(.99-.11*h)*math.cos(a)
        if t < 0:
            z += np.interp(y,[.3,1.5,2.7,3.6,4.0,4.45,5],[.32,.28,.27,.25,.24,.135,0])
            z -= h*h*.09+h*.27
        if t > math.pi:
            z += np.interp(y,[.3,2,3.3,5],[-.13,.14,.21,0])
        pad = .036*math.cos(5*h) + .014*math.sin(13*y+3*f)+lift
        return (side*x,y+rise*pad,z+math.cos(a)*pad)

    def cut(t0,t1,f0,f1,lift,n=48,m=15):
        return [[strap(t,f,lift) for f in np.linspace(f0,f1,m)] for t in np.linspace(t0,t1,n)]

    base = cut(-4.64,7.77,0,1,0,151,23)
    panel("Yoke",base,leather,.011)
    for f in (.036,.964):
        tube("Welt",[strap(t,f,.059) for t in np.linspace(-4.64,7.77,158)],.023,web,torso)
    webbing = cut(-.61,4.41,.19,.81,.099,84)
    panel("Harness",webbing,web,.006)
    for f in (.23,.77):
        tube("Stitch",[strap(t,f,.132) for t in np.linspace(-.61,4.41,80)],.008,edge)
    for t in (-.26,-.1,.12):
        tube("Buckle",[strap(t,f,.158) for f in np.linspace(.15,.85,15)],.033,steel)
    for f in (.15,.85):
        tube("Buckle",[strap(t,f,.158) for t in np.linspace(-.26,.12,12)],.034,steel)
    for t in (.58,1.02):
        panel("Shoulder panels",cut(t,t+.232,.105,.895,.15,9),plate,.007)
        tube("Tab",[strap(t+.13,f,.195) for f in np.linspace(.17,.43,9)],.023,violet)

    for index,(top,bottom) in enumerate([(-.38,-1.19),(-1.39,-1.97),(-2.09,-2.61)]):
        # Clipped corners, raised perimeter, fasteners and recessed centre.
        def armour(u,v,lift):
            bevel = max(0, abs(v-.5)-.33)
            f = .5+(.82-1.6*bevel)*(u-.5)
            t = top+(bottom-top)*v-.048*(1-abs(2*u-1))*v
            x,y,_ = strap(t,f)
            # Rigid face with a shallow rolled bevel over the padded backing.
            top_z = (1.57,1.64,1.66)[index]
            return x,y,top_z-.25*(f-.5)+.063*v+lift-.061*(abs(u-.5)*2)**5
        rows = [[armour(u,v,0) for u in np.linspace(0,1,25)] for v in np.linspace(0,1,25)]
        panel("Breastplate",rows,plate,.012)
        for f in [0,1]:
            tube("Panel edge",[armour(f,v,.056) for v in np.linspace(0,1,25)],.022,edge,torso)
            tube("Panel edge",[armour(u,f,.056) for u in np.linspace(0,1,25)],.022,edge,torso)
        for u in [.12,.88]:
            for v in [.18,.82]:
                sphere("Stud",armour(u,v,.072),(.031,.031,.018),steel,torso)

# Hair cap and swept locks are attached to the same head joint.
scalp = undercut(tree,hair)
# Fan out from the part and settle into the back of the skull.
# The same surface projection controls the crown and each tapered tip.
for i in range(354):
    u = random.uniform(-1,1)
    side = -1 if u < 0 else 1
    spread = abs(u)
    rise = random.uniform(.065,.19)
    path = []
    for t in np.linspace(0,1,25):
        a = side*(.63*spread+(math.pi-1.42*spread)*smooth(.09,.88,t))
        h = .07+.18*t+(.84-.52*spread)*math.sin(t*math.pi)
        thickness = .019+rise*math.sin(math.pi*t)**.86
        x,y,z = scalp(a,h,thickness)
        path.append((x+.10*(1-t)**3,y+.12*(1-t)*math.sin(math.pi*t),z))
    tube("Lock",path,random.uniform(.006,.019),random.choice(hair),"Head",True)

# Cross the part with a finer layer. Keep the centre line under the
# outer sweep at the temples and let short tips break the silhouette.
for i in range(84):
    offset = random.uniform(-.23,.19)
    height = random.uniform(.086,.203)
    path = []
    for t in np.linspace(0,1,29):
        sweep = math.sin(math.pi*t)
        h = .17+1.53*t
        x,y,z = scalp(0,h,.024+height*sweep)
        path.append((x+offset+.12*(1-t)-.15*sweep,y,z))
    tube("Lock",path,random.uniform(.004,.016),random.choice(hair),"Head",True)

# Sweep out from an off-centre part. Vary crest height and length by bundle.
for side, count in ((-1, 255), (1, 135)):
    for i in range(count):
        u = random.random()
        left = side < 0
        high = random.uniform(-.04,.04)
        loose = i < 15
        crest = 8.13 + .265*u + high - (.20 if not left else 0)
        end = 7.04 + .36*u if loose else 7.29 + .55*u
        start = .15 + side*(.13*u + random.uniform(-.055,.055))
        reach = (.57 if left else .65) + random.uniform(-.06,.06)
        depth = 1.45-.24*u+random.uniform(-.03,.03)
        controls = [
            (start,7.42+high+.11*u,1.204-.13*u),
            (start+.16*side*u,crest,depth+.17),
            (side*reach,crest-.18,depth),
            (side*(reach+.04),end,depth-.03 if loose else .75-.46*u)]
        path = [tuple(sum(math.comb(3,k)*t**k*(1-t)**(3-k)*np.array(p)
                          for k,p in enumerate(controls))) for t in np.linspace(0,1,24)]
        tube("Lock",path,random.uniform(.002,.006) if loose else random.uniform(.005,.019),
             random.choice(hair),"Head",True)

export_actor(hair)
