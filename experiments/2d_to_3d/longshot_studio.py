"""Blender 4.5 cinematic character. Run from the repository root."""
import math
import random
import sys
from pathlib import Path

import numpy as np
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio_human import (apply, export_actor, grid, leather,
                          shell, smooth, sphere, steel, tube)


from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import body, material, position
from studio_groom import shade_locks, undercut
from studio_tailoring import fabric_uv, torso

knit = material("Mulberry jersey", (.105,.033,.122))
binding = material("Purple binding", (.054,.016,.072))
web = material("Carbon webbing", (.019,.014,.026))
edge = material("Graphite edging", (.054,.047,.07))
violet = material("Violet enamel", (.43,.021,.285))
lapel_thread = material("Smoked mauve thread", (.225,.105,.17), .85)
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


# The two harness panels tension the jersey across the sternum. Compress
# diagonal folds under the straps and leave the neckline free of gathers.
def inside_vest(x, y, z):
    # Keep the lining inside the curved armhole during shoulder swing.
    top = 3.99-.53*smooth(1.02,1.43,abs(x))
    return .06 < y < top and abs(x) < 1.76


shell("Undersuit",inside_vest,knit,.005)
shell("Trousers",lambda x,y,z: y<.66, leather, .008)


def jersey(x, drop, lift=0):
    y = 4.65+.30*x*x-drop
    ease = smooth(.18,.52,drop)*smooth(.96,.54,abs(x))
    folds = .016*math.sin(11*y+3*x*x)
    for centre, slope, width in ((3.83,.23,.077),(3.10,-.32,.11),(2.32,.42,.134),(1.54,-.22,.14)):
        d = (y-centre-slope*x-.13*x*x)/width
        folds += .045*math.exp(-d*d)-.018*math.exp(-((d-1.25)**2))
    return front(x,y,.101+ease*folds+lift)


def jersey_row(drop, lift=0):
    return [jersey(x,drop,lift) for x in np.linspace(-1.12,1.12,81)]


rows = [[jersey(x,(4.32+.30*x*x)*(1-t)) for x in np.linspace(-1.12,1.12,81)]
        for t in np.linspace(0,1,103)]
panel("Neck knit",rows,knit,.004)
# Folded rib tape with a raised lip and recessed channel for the seam.
tape = [jersey_row(d,z) for d,z in ((.157,.016),(.15,.047),(.136,.058),
        (.111,.049),(.074,.064),(.033,.072),(.009,.058),(-.004,.031),(.001,-.017))]
panel("Ribbing binding",tape,binding,.003)
for i in range(0,80,2):
    tube("Ribbing stitch", [jersey(-1.12+.028*(i+f),.111,.067)
                            for f in (.1,.7,1.45)], .007,knit,torso)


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


def shoulder_lining(side, strap):
    # Fit the foam underside to the clavicle. Sample before adding any
    # hardware, from above the sculpt, and close both edges of the pad.
    rows = []
    for t in np.linspace(.46,2.65,60):
        row = []
        for f in np.linspace(.045,.955,19):
            x,y,z = strap(t,f,-.044)
            hit = tree.ray_cast(position(x,6.65,z),Vector((0,0,-1)),.22)[0]
            depth = .07 if hit is None else y-(10*hit.z-8.1676)+.012
            roll = smooth(.46,.93,t)*smooth(2.65,2.18,t)
            row.append((x,y-.025-roll*max(0,min(.38,depth)-.025),z))
        rows.append(row)
    panel("Yoke padding",rows,web,.006,"Chest")
    for j,f in [(0,.045),(-1,.955)]:
        edge_rows = []
        for t,row in zip(np.linspace(.46,2.65,60),rows):
            upper = Vector(strap(t,f,-.025))
            lower = Vector(row[j])
            edge_rows.append([tuple(lower.lerp(upper,float(q))+
                                    Vector((side*(2*f-1)*.025*math.sin(math.pi*q),0,0)))
                              for q in np.linspace(0,1,7)])
        panel("Yoke gusset",edge_rows,leather,.004,"Chest")
        tube("Yoke piping",[row[2] for row in edge_rows],.012,edge)


def shoulder_scales(strap):
    """Two chamfered scales following the rolled leather shoulder."""
    for start, span in ((.53,.32),(.965,.34)):
        def surface(u, v, lift=0):
            corner = max(0.,abs(v-.5)-.28)
            f = .5+(u-.5)*(.88-1.10*corner)
            t = start+span*v+.068*(u-.5)
            # Crown the metal over the webbing and turn down all four edges.
            bevel = smooth(0,.12,min(u,1-u,v,1-v))
            crown = .038*math.sin(math.pi*u)
            return strap(t,f,.159+.047*bevel+crown+lift)

        rows = [[surface(u,v) for u in np.linspace(0,1,29)]
                for v in np.linspace(0,1,21)]
        panel("Shoulder panels",rows,plate,.008)
        # A recessed dark bed gives the enamel its own silhouette.
        for label,margin,lift,dye in [("Scale recess",0,.048,web),
                                      ("Scale enamel",.045,.076,violet)]:
            stripe = [[surface(u,v,lift) for u in np.linspace(.18+margin,.62-margin,13)]
                      for v in np.linspace(.27+margin*2,.73-margin*2,9)]
            panel(label,stripe,dye,.003)
        sphere("Stud shoulder",surface(.785,.5,.047),(.036,.035,.036),steel,torso)
        tube("Scale notch",[surface(.785,v,.082) for v in np.linspace(.44,.56,6)],
             .008,web,torso)


def harness_slider(side, strap):
    # Keep the metal planar in the local tangent frame, even where the
    # webbing rolls around the clavicle. All dimensions in decimetres.
    t = .16 if side < 0 else .085
    center = Vector(strap(t,.5,.176))
    u = (Vector(strap(t,.8))-Vector(strap(t,.2))).normalized()
    along = Vector(strap(t+.08,.5))-Vector(strap(t-.08,.5))
    normal = u.cross(along).normalized()*side
    v = normal.cross(u)*side

    def local(x,y,z):
        return tuple(center + u*float(x) + v*float(y) + normal*float(z))

    def frame(width,height,radius,z):
        points = []
        for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for a in np.linspace(i*math.pi/2,(i+1)*math.pi/2,7):
                points.append(local(sx*(width-radius)+radius*math.cos(a),
                                    sy*(height-radius)+radius*math.sin(a),z))
        return points[::side]

    # Rolled outer lip, brushed face, bevel and inner return.
    rings = [frame(*p) for p in [
        (.300,.253,.057,-.033),(.316,.269,.073,-.015),
        (.316,.269,.073,.028),(.300,.253,.057,.046),
        (.261,.214,.036,.046),(.247,.200,.022,.028),
        (.247,.200,.022,-.018),(.261,.214,.036,-.033)]]
    grid("Buckle",rings+[rings[0]],steel,"Chest",True)
    tube("Buckle bridge",[local(x,0,0) for x in np.linspace(-.27,.27,20)],.045,steel)
    # Fold the free end over the central bar. The short tail returns
    # underneath the upper edge, leaving the two metal rails exposed.
    profile = [(-.22,-.088),(-.15,-.065),(-.09,.025),(-.05,.076),
               (0,.092),(.05,.076),(.09,.025),(.15,-.065),(.22,-.088)]
    fold = [[local(x,y,z-.016*(x/.204)**2) for x in np.linspace(-.204,.204,21)]
            for y,z in profile]
    panel("Harness fold",fold,web,.004,"Chest")
    for i in [1,-2]:
        tube("Fold seam",[row[i] for row in fold],.009,edge)
    for x in [-.28,.28]:
        sphere("Stud pivot",local(x,0,.051),(.024,.024,.016),steel,"Chest")


def vest_section(y):
    keys = [.32,1,2,3.3,4,4.74]
    return (np.interp(y,keys,[1.97,1.88,1.68,1.62,1.82,1.86]),
            np.interp(y,keys,[1.47,1.52,1.51,1.45,1.52,1.33]),
            np.interp(y,keys,[-1.11,-.98,-.49,-.41,-.57,-.72]))


for side in [-1,1]:
    wrist_guard(side)
    # Cut a shallow armhole between the two harness ends. The side
    # panels tuck under the straps and meet at the back seam.
    def wrap(u,t,lift=0):
        a = .55+u*(math.pi-.55)
        s,c = math.sin(a),math.cos(a)
        y = .32+t*(4.42-.91*math.exp(-((a-1.54)/.54)**2))
        # Arch over the hip and let the leather hang lower between the
        # two rear straps. Ease the hem into the first webbing course.
        hip = math.exp(-((a-1.62)/.43)**2)
        vent = math.exp(-((a-math.pi)/.114)**2)
        back = smooth(1.85,2.77,a)
        y += (.31*hip-.082*back+.13*vent)*smooth(.21,0,t)
        width,front_z,back_z = vest_section(y)
        r = lift+.016*math.sin(13*y+3*s)*math.sin(math.pi*t)
        # Turn the edge under the binding and bunch it above the hip.
        r += (.045*math.exp(-((t-.038)/.024)**2)-.041*smooth(.031,0,t))
        r += hip*.037*math.sin(48*t+5*a)*smooth(.23,.05,t)
        # Tension runs obliquely from the harness towards the side seam.
        # Keep the straps smooth and let the leather gather between them.
        side_panel = smooth(.07,.24,u)*smooth(.69,.44,u)
        for start, slope in ((.346,.21),(.607,-.16),(.853,.19)):
            crease = t-start-slope*(u-.34)-.012*side
            r += side_panel*(.038*math.exp(-((crease+.030)/.030)**2)
                             -.031*math.exp(-(crease/.019)**2))
        x = (width+r)*s**.80
        z = (front_z+back_z)*.5+((front_z-back_z)*.5+r)*math.copysign(abs(c)**.72,c)
        return side*x,y,z

    body_rows = [[wrap(u,t) for u in np.linspace(0,1,68)] for t in np.linspace(0,1,103)]
    panel("Jacket",body_rows,leather,.007)
    for offset in (-.009,.009):
        tube("Dart stitch",[wrap(.394+offset+.033*math.sin(3*t),t,.022)
                            for t in np.linspace(.035,.977,108)],.008,edge,torso)
    for h in (0,1):
        tube("Armhole binding",[wrap(u,h,.032) for u in np.linspace(0,1,86)],.039,web,torso)
    tube("Armhole stitch",[wrap(u,.978,.044) for u in np.linspace(0,1,86)],.009,edge,torso)
    tube("Side seam",[wrap(u,.034,.045) for u in np.linspace(0,1,122)],.009,edge,torso)
    for h in (.18,.44,.69):
        band = [[wrap(u,t,.072) for u in np.linspace(.075,.72,45)]
                for t in np.linspace(h,h+.083,8)]
        panel("Harness band",band,web,.006)
        for t in (h+.008,h+.075):
            tube("Side seam",[wrap(u,t,.107) for u in np.linspace(.075,.72,45)],.009,edge,torso)

    def lapel(t, f):
        # Sweep the leading edge in towards the sternum, then flare
        # over the harness. Preserve the existing join at the nape.
        tuck = (1-smooth(.03,.78,f))*math.exp(-t*9)
        angle = .76 + t*(math.pi-.76) - .20*math.exp(-t*9)+.43*tuck
        # Tuck the collar inside the padding instead of intersecting it
        # along the top of the shoulder.
        fold = math.exp(-((t-.35)/.26)**2)
        radius = 1.09+.18*f-fold*(.165+.063*f)
        radius += .028*math.sin(13*f+4*t)*math.sin(math.pi*f)
        roll = smooth(.44,1.,f)
        radius += roll*(.068+.155*fold)+.094*tuck
        height = 4.78+1.24*f+.38*t-.59*f*math.exp(-t*11)
        height += smooth(.08,1.,f)*(.24*fold-.065*t)*smooth(0,.49,t)
        depth = .17+(1.11+.12*f)*math.cos(angle)+(.46-.29*f)*math.exp(-t*7)
        # Roll the standing leather back towards the neck above the
        # harness. The throat, rear join and shoulder anchors stay put.
        stand = smooth(.22,.96,f)*smooth(.025,.25,t)*smooth(.99,.57,t)
        radius -= .173*stand
        radius -= .038*math.exp(-((f-.72)/.18)**2)*fold
        height += .067*stand*(1.-t)
        depth += .116*stand*math.sin(3.1*t-1.11)
        # Both halves share the same centre line. The exponential
        # falloff otherwise leaves a narrow slit at the back.
        if t == 1:
            return (0.,height,depth)
        return (side*radius*math.sin(angle),height,depth)
    rows = [[lapel(t,f) for t in np.linspace(0,1,60)] for f in np.linspace(0,1,24)]
    panel("Raised lapel",rows,leather,.009)
    # Continuous leather bridge from the arched base of the collar to
    # the rear panel. The sides tuck underneath the two rear straps.
    def nape(u,v):
        lower = Vector(wrap(1-.243*u,.974,.07))
        upper = Vector(lapel(1-.432*u,.064))
        upper.z += .036
        p = lower.lerp(upper,float(v))
        p.z -= (.092+.017*math.cos(10*u))*math.sin(math.pi*v)
        return tuple(p)
    bridge = [[nape(u,v) for u in np.linspace(0,1,36)] for v in np.linspace(0,1,18)]
    panel("Yoke lining",bridge,leather,.007,"Chest")
    tube("Yoke binding",bridge[5],.024,binding)
    tube("Yoke stitch",bridge[7],.011,edge)
    # One uninterrupted binding around the front corner. Offset the
    # inset seam along the inside normal of the rolled leather.
    # Match the end tangents of the open piping tubes. Without a short
    # straight run the two angled end rings form a V-shaped gap.
    _, top, back = rows[-1][-1]
    piping = rows[-1][:-1] + [(side*.016,top,back),rows[-1][-1]]
    tube("Edge",[r[0] for r in rows[:-1]]+piping,.048,edge,torso)
    def facing(t,f,lift):
        tangent = Vector(lapel(t+.001,f))-Vector(lapel(t-.001,f))
        rise = Vector(lapel(t,f+.001))-Vector(lapel(t,f-.001))
        return tuple(Vector(lapel(t,f))-side*lift*tangent.cross(rise).normalized())
    for level, width, fabric in [(.889,.021,web),(.847,.008,edge)]:
        tube("Inner piping",[facing(t,level,.047) for t in np.linspace(.01,1,93)],
             width,fabric,torso)
    # Saddle stitches follow both faces of the turned edge. Leave room
    # at the front for the three enamel tabs and stop at the nape.
    for t in np.linspace(.207,.986,33):
        for lift in (-.046,.046):
            tube("Collar stitch",[facing(t+dt,.935,lift) for dt in (0,.008,.016)],
                 .0075,lapel_thread,torso,sides=5)
    for t in (.103,.136,.169):
        tube("Lapel tab",[facing(t,f,.041) for f in np.linspace(.85,1,9)],.036,violet,torso)

    # A continuous path across each shoulder from waist to back.
    # Dimensions are measured on the sculpt, in decimetres.
    def strap(t, f, lift=0):
        a = min(math.pi,max(0,t))
        rise = math.sin(a)
        y = 4.99+.86*rise+min(0,t,math.pi-t)
        x = .86+.18*smooth(3.55,5.25,y)+.31*rise
        x += .09*smooth(4.2,5.55,y)
        width = .77-.12*rise+.16*smooth(4.5,3.8,y)
        h = f-.5
        # Round both corners of the strap where it meets the rear hem.
        heel_roll = smooth(6.91,math.pi+4.46,t)
        y += heel_roll*(.088*(2*h)**4+.014*h)
        x += h*width*(1-.12*heel_roll)
        # Blend the chest taper across t=0 instead of stepping at the
        # shoulder. Slope the pad towards the outside of the deltoid.
        taper = smooth(.93,-.33,t)
        z = .17+(.99-.11*h)*math.cos(a)-taper*(h*h*.09+h*.27)
        y -= .18*rise*h
        if t < 0:
            z += np.interp(y,[.3,1.5,2.7,3.6,4.0,4.45,5],[.32,.28,.27,.25,.24,.135,0])
        if t > math.pi:
            z += np.interp(y,[.3,2,3.3,5],[-.13,.14,.21,0])
            # Match the back panel's transverse curvature. A single
            # depth for the whole strap buries its inner edge at the hip.
            width,front_z,back_z = vest_section(y)
            sin_a = (x/width)**1.25
            back = .5*(front_z+back_z)-.5*(front_z-back_z)*(1-sin_a*sin_a)**.36
            z += smooth(3.75,2.44,y)*(back-.073-z)
        pad = .036*math.cos(5*h) + .014*math.sin(13*y+3*f)+lift
        return (side*x,y+rise*pad,z+math.cos(a)*pad)

    def cut(t0,t1,f0,f1,lift,n=48,m=15):
        return [[strap(t,f,lift) for f in np.linspace(f0,f1,m)] for t in np.linspace(t0,t1,n)]

    heel = math.pi+4.46
    base = cut(-4.64,heel,0,1,0,151,23)
    panel("Yoke",base,leather,.011)
    shoulder_lining(side,strap)
    for f in (.036,.964):
        tube("Welt",[strap(t,f,.059) for t in np.linspace(-4.64,heel,158)],.023,web,torso)
    tube("Rear binding",[strap(heel,f,.052) for f in np.linspace(.035,.965,32)],.024,web,torso)
    for t in (heel-.09,heel-.15):
        tube("Rear seam",[strap(t,f,.063) for f in np.linspace(.09,.91,28)],.009,edge,torso)
    webbing = cut(-.61,4.41,.19,.81,.099,84)
    panel("Harness",webbing,web,.006)
    for f in (.23,.77):
        tube("Stitch",[strap(t,f,.132) for t in np.linspace(-.61,4.41,80)],.008,edge)
    harness_slider(side,strap)
    # Two short rows of contrasting lockstitch below each front slider.
    # Sink the thread at the needle holes and lift it over the woven tape.
    for t in (-.312, -.265):
        for i in range(9):
            tube("Slider stitch", [strap(t,.253+.055*(i+f),.119+.017*math.sin(math.pi*f))
                                   for f in (.04,.28,.5,.72,.96)],.006,lapel_thread,torso)
    # Reinforce the return of the webbing on the back of each shoulder.
    for a,b in [(.24,.76),(.76,.24)]:
        tube("Harness bartack",[strap(t,f,.134) for t,f in
             zip(np.linspace(3.92,4.35,20),np.linspace(a,b,20))],.012,edge,torso)
    for t in (3.92,4.35):
        tube("Harness bartack",[strap(t,f,.134) for f in np.linspace(.24,.76,19)],.012,edge,torso)
    shoulder_scales(strap)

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
        # A recessed dark mounting pad fills the space behind each plate.
        def backing(u,v,q):
            x,y,z = armour(u,v,-.043)
            return (x,y,z-q*.19)
        for edge_coord in (.03,.97):
            for vertical in [True,False]:
                wall = [[backing(edge_coord,s,q) if vertical else backing(s,edge_coord,q)
                         for s in np.linspace(.03,.97,24)] for q in np.linspace(0,1,6)]
                panel("Plate mount",wall,web,.004)
        rows = [[armour(u,v,0) for u in np.linspace(0,1,25)] for v in np.linspace(0,1,25)]
        panel("Breastplate",rows,plate,.012)
        if side > 0 and index == 0:
            # The Arcade portrait has a stepped clasp on the left chest.
            def shield(u,v,lift):
                width = .61-.15*smooth(.56,.81,v)-.11*smooth(.25,.04,v)
                return armour(.52+width*(u-.5),.107+.71*v,
                              lift+.12+.033*math.sin(math.pi*u))
            shield_rows = [[shield(u,v,0) for u in np.linspace(0,1,16)]
                           for v in np.linspace(0,1,23)]
            panel("Breastplate clasp",shield_rows,steel,.013)
            for h in (.18,.29,.40):
                tube("Clasp groove",[shield(u,h,.068) for u in np.linspace(.21,.79,9)],.012,web,torso)
            panel("Clasp tongue",[[armour(u,v,.12) for u in np.linspace(.42,.60,8)]
                                   for v in np.linspace(.76,1.04,9)],edge,.008)
        if side < 0 and index == 1:
            for off,mat in [(0,web),(.026,violet)]:
                tube("Harness insignia",[armour(u,v,.079+off) for u,v in
                     [(.38,.37),(.50,.55),(.62,.37)]],.039-off,mat,torso)
        for f in [0,1]:
            tube("Panel edge",[armour(f,v,.056) for v in np.linspace(0,1,25)],.022,edge,torso)
            tube("Panel edge",[armour(u,f,.056) for u in np.linspace(0,1,25)],.022,edge,torso)
        for u in [.12,.88]:
            for v in [.18,.82]:
                sphere("Stud",armour(u,v,.072),(.031,.031,.018),steel,torso)

# Hair cap and swept locks are attached to the same head joint.
hair = [material("Auburn", (.286*f, .044*f, .012*f), .50)
        for f in (.32, .62, .89, 1.13, 1.51)]
scalp = undercut(tree,hair,feather=True,close_sides=True)


def comb(path):
    # Relax the abrupt changes of tangent where the scalp rays converge
    # at the crown. Pin the hairline and the tucked end of the lock.
    points = np.array(path)
    for _ in range(3):
        points[1:-1] = .25*(points[:-2]+2*points[1:-1]+points[2:])
    # Sweep the exposed crown towards the long fringe. Keep the roots
    # at the scalp and compress the rear crest more than the front wave.
    for point in points:
        x, y, z = point
        crown = smooth(8.13, 8.55, y)
        front = smooth(.75, 1.21, z)
        point[0] -= (.073+.039*front)*crown
        point[1] -= (.106-.045*front+.031*math.sin(8*x+2*z))*crown
    return points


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
        arc = math.sin(math.pi*t)
        wave = math.sin(27*u+4*t)
        h = .07+.18*t+(.84-.52*spread+.049*wave)*arc
        a += (.1*wave+.069*math.sin(11*u-6*t))*arc
        thickness = .019+(rise+.034*math.cos(19*u+3*t))*arc**.86
        x,y,z = scalp(a,h,thickness)
        drift = .24*math.sin(1.75*math.pi*t)*arc*(1-spread**2)
        path.append((x+.10*(1-t)**3-drift,y+.12*(1-t)*arc,z))
    tube("Lock",comb(path),random.uniform(.005,.016),random.choice(hair),"Head",True)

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
    tube("Lock",comb(path),random.uniform(.004,.014),random.choice(hair),"Head",True)

# Bridge the part with continuous arcs. Keep the centre swept to the
# actor's right, then tuck the ends beneath the hair at the back.
rng = random.Random(4901)
for i in range(124):
    offset = rng.uniform(-.34,.30)
    rise = rng.uniform(.13,.25)-.60*offset**2+.023*math.cos(27*offset)
    wave = rng.uniform(.055,.13)
    path = []
    for t in np.linspace(0,1,33):
        arch = math.sin(math.pi*t)
        x,y,z = scalp(0,.12+1.62*t,.019+rise*arch)
        curve = .21*math.sin(1.78*math.pi*t+offset)*arch
        path.append((x+offset+.16*(1-t)-wave*arch-curve,y+.03*arch,z))
    tube("Lock",comb(path),rng.uniform(.003,.011),rng.choice(hair),"Head",True)

# Sweep out from an off-centre part. Vary crest height and length by bundle.
for side, count in ((-1, 255), (1, 135)):
    for i in range(count):
        u = random.random()
        left = side < 0
        high = random.uniform(-.04,.04)
        loose = i < 15
        crest = 8.25 + .265*u + high - (.23 if not left else 0)
        crest += .068*math.sin(18*u)+.11*u
        end = 7.04 + .36*u if loose else 7.29 + .55*u
        start = .15 + side*(.13*u + random.uniform(-.055,.055))
        curl = .072*math.sin(22*u+side)
        reach = (.57 if left else .71) + random.uniform(-.06,.06)
        depth = 1.45-.24*u+random.uniform(-.03,.03)
        controls = [
            (start,7.42+high+.11*u,1.204-.13*u),
            (start+.16*side*u+curl,crest,depth+.17+.055*math.cos(17*u)),
            (side*reach-curl,crest-.18+curl,depth),
            (side*(reach+.04)+curl,end+curl,depth-.03 if loose else .75-.46*u)]
        if loose and not left:
            # One fine curl separates from the short side of the part.
            # Only its tapered end crosses the outer edge of the brow.
            fan = (i - 7) / 7
            controls[1:] = [
                (.39+.035*fan, 8.32+.045*fan, 1.53),
                (.79+.022*fan, 8.03+.032*fan, 1.52+.03*fan),
                (.465+.011*fan+.026*fan*fan, 7.28+.17*abs(fan)+.029*math.sin(4*i), 1.39+.019*fan)]
        path = [tuple(sum(math.comb(3,k)*t**k*(1-t)**(3-k)*np.array(p)
                          for k,p in enumerate(controls))) for t in np.linspace(0,1,24)]
        if loose and left:
            flow = .74+.26*math.sin(1.7*i)
            for k,(x,y,z) in enumerate(path):
                t = k/(len(path)-1)
                bend = smooth(.52,.89,t)
                tip = smooth(.83,1.,t)
                x += side*(.037*bend-.092*tip)*flow
                z += (-.096*bend-(.045+.018*math.cos(i))*tip)*flow
                y += (.075*math.sin(i*2.7)+.072)*tip
                path[k] = (x,y,z)
        if loose:
            path = comb(path)
        strand = tube("Lock",path,random.uniform(.002,.006) if loose else random.uniform(.004,.011),
                      random.choice(hair[1:]),"Head",True)
        if loose:
            strand["motion"] = "Curl"

# Fine stray fibres follow a parent lock and separate near its crest.
fibres = random.Random(49051)
for lock in list(bpy.context.scene.objects):
    if not lock.name.startswith("Lock") or lock.get("motion") or fibres.random() > .31:
        continue
    size = lock["ring_size"]
    vertices = lock.data.vertices
    phase = fibres.uniform(0,math.tau)
    drift = fibres.uniform(-.041,.041)
    lift = fibres.uniform(.011,.042)
    path = []
    for j in range(0,len(vertices),size):
        x,z,y = sum((v.co for v in vertices[j:j+size]),Vector())*(10/size)
        t = j/(len(vertices)-size)
        spread = math.sin(math.pi*t)
        path.append((x+drift*spread,y-8.1676+lift*spread,
                     -z+.018*math.sin(phase+6*t)*spread))
    tube("Lock",path,fibres.uniform(.0015,.0035),fibres.choice(hair[1:]),"Head",True,sides=4)

shade_locks()
export_actor(hair)
