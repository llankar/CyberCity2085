"""Fitted garment layers and hair curves shared by Oracle and Null."""
import math
import random

import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from studio_human import body, position, apply, cloth, grid, material, shell, sphere, steel, tube, smooth
from studio_tailoring import fabric_uv, torso, shoulder, sleeve

yellow = material("Ochre", (.84,.46,.023))
edge = material("Waxed trim", (.012,.017,.023))


thread = material("Waxed thread",(.13,.135,.12))
tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                            [p.vertices[:] for p in body.data.polygons])


def chest(x,y,lift):
    hit = tree.ray_cast(position(x,y,3),Vector((0,1,0)))[0]
    if hit is None:
        raise ValueError((x,y))
    return (x,y,-hit.y*10+lift)


def panel(name, rows, fabric, thickness=.006, bind=torso, reverse=False):
    item = grid(name,rows,fabric,bind)
    fabric_uv(item,rows)
    if reverse:
        item.data.flip_normals()
    apply(item,"SOLIDIFY",thickness=thickness,offset=0)
    return rows


def storm_roll(fold, side, fabric):
    """Turn the oilskin out from the throat and gather it at the shoulder."""
    def surface(u, v):
        # A bias-cut roll. The narrow end disappears into the nape binding.
        amount = smooth(.73,.38,u)*(.72+.28*smooth(0,.12,u))
        phase = u+.079*v+.012*math.sin(9*v+side)
        gather = 0.
        for root, amplitude in ((.075,.068),(.203,.09),(.315,.065),(.46,.052)):
            d = (phase-root-.012*side)/.036
            gather += amplitude*(math.exp(-d*d)-.63*math.exp(-(d-1.28)**2))
        arc = math.sin(math.pi*v)
        reach = amount*(.27+.042*side+.041*math.cos(17*u))
        t = .994-reach*v
        x,y,z = fold(u,t,.024+.055*v)
        a = .55+(math.pi-.55)*u
        # Pinch the exposed front into short, oblique creases rather
        # than inflating the entire rim uniformly.
        wrinkles = 0.
        for centre, slope, width in ((.044,.048,.013),(.108,-.038,.017),
                                     (.18,.086,.02),(.266,.042,.016)):
            s = (u-centre-slope*(v-.5)-.007*side)/width
            wrinkles += .046*math.exp(-s*s)-.071*math.exp(-((s-.95)/.64)**2)
        # The front of the rolled edge is crushed under the turned lapel.
        # Retain the creases and the stand behind the ear.
        crush = smooth(.015,.16,u)*smooth(.62,.31,u)
        bulge = amount*(.126-.049*crush+gather+wrinkles)*arc
        return (x+side*math.sin(a)*bulge,
                y+amount*arc*(.058+gather+.68*wrinkles+.03*math.sin(23*u)),
                z+math.cos(a)*bulge)

    rows = [[surface(u,v) for u in np.linspace(.002,.68,154)]
            for v in np.linspace(0,1,25)]
    panel("Rain roll",rows,fabric,.005,reverse=side > 0)
    tube("Rain roll piping",rows[-2],.021,edge,torso)
    tube("Rain roll stitch",rows[-3],.009,thread,torso)
    tube("Rain roll return",[row[0] for row in rows],.029,edge,torso)


def collar_guard(fold):
    """Null's left collar has a stepped graphite edge above the yellow webbing."""
    graphite = material("Brushed graphite",(.071,.098,.115))
    gasket = material("Compressed leather",(.019,.023,.032))
    for i,(start,end) in enumerate(((.009,.12),(.133,.256),(.269,.43))):
        # Clip the corners and roll the metal back towards the leather.
        def surface(u,v,lift,backing=False):
            corner = .19*smooth(.28,0,min(v,1-v))
            a = start+(end-start)*(corner+u*(1-2*corner))
            # Keep each tip under the turned lip, including the rear plate.
            h = .60+.085*i+(.35-.085*i)*v+.038*(u-.5)
            if backing:
                return fold(a,h,.096+lift)
            bevel = smooth(0,.14,min(u,v,1-u,1-v))
            return fold(a,h,.153+.057*bevel+lift)
        # A separate compressible layer bridges the facing and each plate.
        # Leave a narrow reveal at the bevel without a line of daylight.
        pad = [[surface(u,v,0,True) for u in np.linspace(.035,.965,17)]
               for v in np.linspace(.045,.955,19)]
        panel("Collar pad",pad,gasket,.012,"Chest")
        rows = [[surface(u,v,0) for u in np.linspace(0,1,18)]
                for v in np.linspace(0,1,19)]
        panel("Collar guard",rows,graphite,.012,"Chest")
        for v in (.23,.80):
            tube("Collar rebate",[surface(u,v,.058) for u in np.linspace(.19,.81,12)],.013,edge)
        sphere("Stud",surface(.30,.50,.065),(.029,.029,.029),steel,"Chest")


def quilt_seams(coat):
    # Follow the valleys of the two diagonal families on the padded shell.
    # Clip at the zipper facing and hem so the thread stays under the trim.
    for sign in (-1,1):
        for line in range(-5,13):
            low,high = sorted(((line-6*sign*.045)/7,(line-6*sign*.934)/7))
            low,high = max(.068,low),min(1,high)
            if high-low < .01:
                continue
            span = np.linspace(low,high,1+math.ceil((high-low)*168))
            path = [coat(u,(line-7*u)/(6*sign),.053) for u in span]
            tube("Jacket quilting",path,.009,edge,torso)


def quilt_pocket(coat, side, lining):
    # Bind the cut through the batting before turning back the welt.
    # The facing stays on the same pattern as the compressed diamonds.
    def point(u, offset, lift):
        return coat(u, .288+.35*u+offset, lift)

    def facing(name, profile, cloth, start=.092, end=.354):
        panel(name, [[point(u,d,h) for u in np.linspace(start,end,46)]
                     for d,h in profile],cloth,.003,reverse=side < 0)

    facing("Pocket facing", [(-.036,.058),(-.029,.081),(0,.084),
                             (.029,.081),(.036,.058)],edge)
    facing("Pocket welt", [(-.031,.083),(-.024,.118),(-.011,.124),
                           (-.007,.102)],lining,.097,.349)
    facing("Pocket welt", [(.007,.102),(.011,.124),(.024,.118),
                           (.031,.083)],lining,.097,.349)
    for sign in (-1,1):
        tube("Pocket topstitch",[point(u,sign*.025,.131)
             for u in np.linspace(.102,.344,52)],.007,thread,torso)
    for u in np.linspace(.115,.333,23):
        tube("Zip tooth",[point(u,-.008,.106),point(u,.008,.106)],.013,steel,torso)
    facing("Pocket slider",[(-.015,.147),(0,.164),(.015,.147)],steel,.103,.129)
    facing("Pocket pull",[(-.072,.152),(-.055,.186),(-.012,.194),
                          (.004,.169)],lining,.107,.125)
    tube("Pocket tab stitch",[point(u,-.058,.206) for u in np.linspace(.107,.125,7)],
         .013,yellow,torso)


def scoop_neck():
    # Keep one grain direction from the bound edge to the waistband.
    def row(drop):
        points = []
        for x in np.linspace(-1.16,1.16,85):
            y = 4.29+.32*x*x-drop
            ease = smooth(.13,.5,drop)*smooth(-.1,.61,y)
            fold = .0
            for h,slope,amplitude in [(3.54,.18,.029),(3.25,.25,.037),
                                      (2.31,-.42,.045),(1.54,.18,.062),(.88,-.22,.051)]:
                q = (y-h-slope*x+.084*math.cos(3*x+h))/.14
                fold += amplitude*(math.exp(-q*q)-.46*math.exp(-((q+1.3)**2)))
            points.append(chest(x,y,.09+ease*(fold+.015*math.cos(8*x+y))))
        return points

    knit = grid("Neck knit",[row(d) for d in np.linspace(0,4.52,98)],cloth,torso)
    knit.data.flip_normals()
    apply(knit,"SOLIDIFY",thickness=.004,offset=-1)
    band = [[(x,y,z+.025+.021*math.sin(math.pi*t)) for x,y,z in row(.119*t)]
            for t in np.linspace(0,1,12)]
    panel("Neck binding",band,cloth,.003,reverse=True)
    tube("Roll",band[0],.021,edge,torso)
    tube("Neck seam",band[-1],.012,edge,torso)
    for i in range(0,84,2):
        tube("Ribbing stitch",[(x,y,z+.018) for x,y,z in band[8][i:i+2]],
             .005,thread,torso)


def rain_harness(side, saddle, lining):
    """Asymmetric chest fittings on the oilskin jacket."""
    if side < 0:
        # A continuous ribbed sleeve wraps the strap above the slide.
        rows = []
        for t in np.linspace(.59,.819,121):
            phase = (t-.59)/.229
            ridge = .046*math.sin(11*math.pi*phase)**2
            rise = .103+(.068+ridge)*smooth(0,.07,phase)*smooth(1,.93,phase)
            rows.append([saddle(.324+.114*u,t,rise+.048*(1-u*u))
                         for u in np.linspace(-1,1,19)])
        panel("Harness sleeve",rows,edge,.006,shoulder)
        for i in (4,-5):
            tube("Sleeve lip",rows[i],.023,lining,shoulder)
        for u in (.213,.435):
            tube("Sleeve cord",[saddle(u,t,.146) for t in np.linspace(.59,.82,35)],
                 .026,edge,shoulder)
    else:
        # A folded tab carries the round seal on the other strap.
        def tab(u,t,lift=0):
            return saddle(.325+.132*u,.823+.163*t-.022*t**5*u**4,
                          .155+.05*(1-u*u)+.033*math.sin(4*math.pi*t)+lift)
        pad = [[tab(u,t) for u in np.linspace(-1,1,19)] for t in np.linspace(0,1,33)]
        panel("Harness tab",pad,lining,.009,shoulder,reverse=True)
        for t in (.08,.19,.96):
            tube("Tab return",[tab(u,t,.046) for u in np.linspace(-1,1,25)],.022,edge,shoulder)
        for u in (-.87,.87):
            tube("Tab stitch",[tab(u,t,.049) for t in np.linspace(.05,.96,31)],
                 .009,thread,shoulder)
        x,y,z = saddle(.325,.925,.264)
        sphere("Stud seal",(x,y,z),(.181,.181,.045),steel,torso)
        for radius,depth,mat in ((.172,.023,edge),(.127,.042,lining)):
            tube("Seal ring",[(x+radius*math.cos(a),y+radius*math.sin(a),z+depth)
                              for a in np.linspace(0,math.tau,45)],.016,mat,torso)
        for h in (-.04,.022):
            tube("Seal chevron",[(x+.085*u,y+h+.044*(1-abs(u)),z+.049)
                                 for u in np.linspace(-1,1,13)],.013,edge,torso)


def waist_tab(coat, side, lining):
    """Fold a pair of adjustment tabs into the gathered back waist."""
    def tab(s, v, lift=0):
        u = .548+.279*s-.016*s**5*abs(2*v-1)**3
        t = .293+.053*s+.074*v
        roll = .028*math.sin(math.pi*v)-.02*math.exp(-((s-.81)/.1)**2)
        return coat(u,t,.073+roll+lift)

    span = np.linspace(0,1,49)
    panel("Waist tab",[[tab(s,v) for s in span] for v in np.linspace(0,1,13)],
          lining,.006,reverse=side < 0)
    for v in (.14,.86):
        tube("Tab seam",[tab(s,v,.038) for s in span],.009,thread,torso)
    tube("Tab binding",[tab(1,v,.036) for v in np.linspace(0,1,21)],.018,edge,torso)
    sphere("Stud waist",tab(.805,.5,.056),(.056,.056,.046),steel,torso)


def rain_pocket(coat, side, fabric, lining):
    """Sloped bellows pocket tucked under a separate weather flap."""
    def bag(s, v, lift=0):
        u = .094+.253*s+.015*(1-v)*math.cos(math.pi*s)
        t = .068+.027*abs(2*s-1)**4+v*(.218+.35*u)
        loft = math.sin(math.pi*s)**.55*math.sin(math.pi*v)**.44
        gusset = .064*math.exp(-((s-.8)/.082)**2)
        crease = .031*math.sin(13*v+5*s+side*.4)*(1-v)
        return coat(u,t,.058+lift+loft*(.119+crease-gusset))

    def flap(s, v, lift=0):
        u = .086+.269*s
        t = .249+.35*u+.075*v+.017*(1-v)*abs(2*s-1)**4
        roll = .053*math.sin(math.pi*v)
        return coat(u,t,.081+.13*(1-v)+roll+lift)

    span = np.linspace(0,1,37)
    for label, surface, dye, rows in (("Rain pocket",bag,fabric,34),("Rain flap pocket",flap,lining,14)):
        panel(label,[[surface(s,v) for s in span] for v in np.linspace(0,1,rows)],
              dye,.007,reverse=side < 0)
    for s in (.035,.965):
        tube("Rain pocket seam",[bag(s,v,.041) for v in np.linspace(.035,.81,32)],.012,thread,torso)
    tube("Rain pocket seam",[bag(s,.039,.04) for s in span],.012,thread,torso)
    tube("Rain pocket lip",[flap(s,0,.026) for s in span],.026,edge,torso)
    tube("Rain pocket seam",[flap(s,.18,.043) for s in span],.01,thread,torso)
    sphere("Stud rain pocket",flap(.28,.48,.054),(.046,.046,.039),steel,torso)


def shoulder_tape(saddle, side):
    """Fold the edges of the ochre ribbon under the two stitch lines."""
    def tape(u, v, lift=0):
        margin = min(u, 1-u)
        crown = .016*math.sin(math.pi*u)**2
        ripple = .008*math.sin(49*v+side+5*u)*math.sin(math.pi*u)
        tuck = .027*math.exp(-(margin/.062)**2)
        trough = .014*math.exp(-((margin-.125)/.044)**2)
        return saddle(.46+.14*u, .34+.62*v, .098+crown+ripple-tuck-trough+lift)

    panel("Safety stripe", [[tape(u,v) for u in np.linspace(0,1,25)]
                            for v in np.linspace(0,1,89)], yellow,.003,shoulder,reverse=side > 0)
    for u in (.125,.875):
        tube("Tape seam", [tape(u,v,.018) for v in np.linspace(.012,.988,89)],
             .006,thread,shoulder)
    # Lock the free end with two short transverse bars.
    for v in (.953,.973):
        tube("Tape tack", [tape(u,v,.022) for u in np.linspace(.1,.9,21)],.009,thread,shoulder)


def outfit(fabric, height, width, lining, *, quilted=False, signal_stripes=False, lapels=None):
    shell("Undersuit",lambda x,y,z: y<3.45 and abs(x)<1.86,cloth,.005)
    # Carry the oilskin underarm facing down into the sleeve. The outer
    # deltoid rolls beyond the short gusset during the backward stride.
    limit = 2.78 if quilted else 3.24
    shell("Jacket gusset",lambda x,y,z: 1.53<abs(x)<limit and 4.04<y<5.68,lining,.004)
    shell("Trousers",lambda x,y,z: y<.7,cloth,.007)
    if quilted:
        scoop_neck()
    else:
        # A continuous ribbed panel behind the open zip. The old hem
        # crossed the visible centre of the shirt just below the chest.
        neck = []
        for drop in np.linspace(0,5.48,83):
            row = []
            for x in np.linspace(-1.16,1.16,61):
                y = 5.18+.32*x*x-drop
                ease = smooth(.28,.92,drop)*smooth(.12,.75,y)
                ripple = math.sin(9*y+2.7*x)*math.exp(-((y-2.95)/1.07)**2)
                row.append(chest(x,y,.094+ease*(.017*ripple-.008)))
            neck.append(row)
        panel("Neck knit",neck,cloth,.004)
        tube("Roll",neck[0],.032,edge,None)
        tube("Neck seam",neck[1],.009,cloth,None)
    for side in (-1,1):
        sleeve(side,fabric,lining,edge,cut="quilted" if quilted else "oilskin")
        # Both halves go from the zipper to the centre back. The two
        # padded fabrics use different ease at the waist and shoulder.
        def coat(u,t,lift=0):
            opening = (.255 if quilted else .065)+(.22 if quilted else .34)*smooth(.38,1,t)
            if not quilted:
                # Pull the zip into a narrower V below the sternum. Fade
                # out before the harness so its attachment stays fixed.
                # The tape is almost straight while zipped. Transition
                # smoothly into the original cut at the shoulders.
                closed = .042+.025*smooth(.46,.65,t)
                taper = (1.-smooth(.61,.91,t))*smooth(.145,.026,u)
                opening += (closed-opening)*taper
            if lapels:
                opening += .26*smooth(.28,.65,t)*smooth(1,.75,t)
            a = opening+(math.pi-opening)*u
            s,c = math.sin(a),math.cos(a)
            y = .04+5.48*t-.47*t**6*s*s
            keys = [0,.9,2,3.54,4.27,5.55]
            w = np.interp(y,keys,[1.97,1.91,1.67,1.76,1.98,1.95])
            w += (0 if quilted else .155)*math.sin(t*math.pi)
            front = np.interp(y,keys,[1.56,1.61,1.61,1.79,1.54,1.23])
            back = np.interp(y,keys,[-1.16,-1.13,-.72,-.61,-.77,-.80])
            if quilted:
                x = 7*u
                # Align every diagonal with mesh vertices. Flatten the crown
                # and compress the padding where the thread pulls it down.
                loft = abs(math.sin(math.pi*(x+6*t))*math.sin(math.pi*(x-6*t)))
                fold = .097*(1-math.exp(-3.1*loft))
                fold *= smooth(.058,.096,u)
                pocket = smooth(.072,.103,u)*smooth(.375,.343,u)
                fold *= 1.-.91*pocket*smooth(.063,.031,abs(t-.288-.35*u))
            else:
                fold = .018*math.cos(18*a+1.6*y)+.009*math.sin(8*y+5*a)
                fold += .042*math.sin(8*y+1.8*math.sin(4*a))*math.exp(-((y-1.42)/.92)**2)
                # The straps draw the waxed shell up above the pocket corners.
                for root, slope, span, weight in ((.458,.52,.028,.096),(.53,-.57,.035,.084),(.62,.95,.021,.058)):
                    d = (t-root-slope*(u-.213)+.016*math.sin(13*u+side))/span
                    taper = math.exp(-((u-.223)/.119)**2)*smooth(.066,.123,u)
                    fold += weight*taper*(math.exp(-d*d)-.57*math.exp(-(d+1.36)**2))
                # Tension runs diagonally from the cinch into the back.
                # Fade out before the centre seam and the front pockets.
                rear = smooth(.46,.61,u)*smooth(1.,.89,u)
                waist = t-.33-.24*(u-.548)
                fold -= rear*.096*math.exp(-(waist/.087)**2)
                for slope, offset, amplitude in ((.49,.082,.107),(-.58,-.071,.085),(.87,.158,.068)):
                    d = (waist-offset-slope*(u-.735)+.013*math.sin(19*u+side))/.042
                    fold += rear*amplitude*(math.exp(-d*d)-.56*math.exp(-(d+1.23)**2))
            r = lift+fold*math.sin(math.pi*t)**.35
            z = (front+back)*.5+((front-back)*.5+r)*math.copysign(abs(c)**.79,c)
            if not quilted:
                # Sink the end of the zip under the folded facing.
                z -= .29*smooth(.85,1,t)*smooth(.12,0,u)
            return side*(w+r)*s**.86,y,z

        cols,rows = (113,97) if quilted else (90,94)
        panel("Jacket wrap",[[coat(u,t) for u in np.linspace(0,1,cols)]
                             for t in np.linspace(0,1,rows)],fabric,.009,reverse=side < 0)
        if quilted:
            quilt_seams(coat)
        panel("Lapel",[[coat(u,t,.075) for u in np.linspace(0,.068,10)]
                        for t in np.linspace(.015,1,77)],lining,reverse=side < 0)
        for u,r,mat in [(0,.028,steel),(.012,.017,edge),(.062,.009,thread)]:
            tube("Welt",[coat(u,t,.114) for t in np.linspace(.02,.995,90)],r,mat,torso)
        # Stop at the turn of the lapel, before the zip tape disappears
        # into the shoulder. Teeth beyond this point pierce the facing.
        for i in range(37 if quilted else 84):
            if quilted:
                t = .027+.0187*i
                points = [coat(u,t,.142) for u in (.001,.018)]
            else:
                # Stagger the short teeth by half a pitch across the tape.
                t = .027+.0086*(i+(.5 if side > 0 else 0))
                points = [coat(u,t,.142) for u in (.001,.009)]
            tube("Zip tooth",points,.014 if quilted else .011,steel,torso)
        for t in (.15,.38,.63,.84):
            sphere("Stud",coat(.044,t,.123),(.034,.034,.027),steel,torso)
        if quilted:
            quilt_pocket(coat,side,lining)
        else:
            rain_pocket(coat,side,fabric,lining)
            waist_tab(coat,side,lining)
        tube("Hem",[coat(u,.034,.065) for u in np.linspace(.064,1,78)],.032,edge,torso)

        # High collar with folded facing, a compressed hinge near the
        # jaw and a wider weatherproof lip across the back.
        def fold(u,t,lift=0):
            if lapels:
                # The open collar stands at the nape and folds out at the notch.
                a = .45 + (math.pi-.45)*u + .035*smooth(.90,1,u)
                flare = smooth(.2,1,t)*math.exp(-5*u)
                radius = 1.00 + width*t + lift + .38*flare
                y = 4.65 + height*t + .47*u - .55*t*math.exp(-5*u)
                y += .04*math.sin(11*u+side)*t*smooth(1,.80,u)
                return (side*(radius*math.sin(a)+.68*flare), y,
                        .22+radius*math.cos(a)+.48*math.exp(-10*u)*(1-t))
            a = .60+(math.pi-.60)*u
            crease = (.021*math.sin(31*u+4*t)*smooth(1,.82,u) if quilted else
                      .028*math.sin(13*u+2*t+side*.4)*smooth(1,.83,u))*t
            radius = 1.16+width*t+crease+lift
            y = 4.62+height*t+.43*u-.43*t*math.exp(-12*u)+crease
            if quilted:
                # The rolled inner edge stays inside the shoulder strap.
                throat = math.exp(-((u-.35)/.31)**2)
                radius -= throat*(.31+.12*math.sin(math.pi*t))
                y -= .08*throat*math.sin(math.pi*t)
                # Flare away from the earrings above the shoulder. The
                # armoured side stands higher, tapering to a common nape.
                turn = smooth(.36,.96,t)
                stand = smooth(.035,.57,u)
                y += turn*(.12+.365*stand+.078*side*smooth(.88,.31,u))
                radius += throat*.182*smooth(.57,.98,t)
                a -= .074*turn*math.exp(-u*7)
            else:
                # Compressed roll at the shoulder and a flared lip above
                # it. The two sides break at slightly different heights.
                throat = math.exp(-((u-.35)/.31)**2)
                bend = t-.53-.11*math.sin(9*u+.38*side)*smooth(1,.8,u)
                radius -= throat*(.30+.19*math.sin(math.pi*t))
                radius += throat*(.093*math.exp(-((bend-.11)/.081)**2)
                                  -.077*math.exp(-(bend/.064)**2))
                y -= .115*throat*math.sin(math.pi*t)
                y += .065*side*math.cos(5*u)*t*t*smooth(1,.70,u)
                # The wet shell gathers above the shoulder straps. Draw
                # the ends in and leave extra height behind the ears.
                a -= .166*smooth(.28,.92,t)*math.exp(-u*6)
                # Bring the zip ends together over the sternum, then
                # turn the padded rim out again below the jaw. Keep the
                # facing, piping and snaps on the same curved pattern.
                throat_dart = smooth(.16,.53,t)*(1-.83*smooth(.65,.97,t))
                dart = .012*math.exp(-((t-.665)/.095)**2)*smooth(.81,.71,t)
                a -= (.206+dart)*throat_dart*smooth(.28,0,u)
                y += .104*smooth(.45,1,t)*smooth(.32,.02,u)
                y += .29*smooth(.45,1,t)*smooth(.08,.58,u)
                # Break the continuous rim at the shoulder. Keep the
                # throat dart, ear clearance and high nape independently.
                turnback = smooth(.025,.20,u)*smooth(.61,.32,u)*smooth(.48,.97,t)
                y -= (.145+.038*side)*turnback
                radius -= .059*turnback
                tension = smooth(.39,.8,t)*smooth(.93,.41,u)
                line = u+.17*(1-t)+.025*math.sin(11*t+side)
                for root, amplitude in ((.118,.046),(.281,.072),(.468,.035)):
                    d = (line-root-.019*side)/.052
                    radius += tension*amplitude*(math.exp(-d*d)-.73*math.exp(-(d-1.08)**2))
                y += tension*.031*math.sin(31*line+side)
            target = (side*radius*math.sin(a),y,
                      .21+radius*math.cos(a)+.54*(1-.46*t)*math.exp(-8*u))
            blend = smooth(0,.64,t)*smooth(.28,0,u) + smooth(0,.28,u)
            if blend >= 1:
                return target
            foot = coat(.015+.72*u,.692+.19*t,.137+lift)
            return tuple(b+(a-b)*blend for a,b in zip(target,foot))
        def facing(name,t0,t1,lift,mat):
            if quilted and name == "Raised collar":
                # The lining faces the neck. Push its loft inward only,
                # leaving the outer guard, top cord and hinge in place.
                def lining_point(u,t):
                    border = smooth(.04,.12,min(u,1-u))*smooth(.32,.54,t)*smooth(.91,.82,t)
                    across, up = 5*u, 2*t
                    valley = abs(math.sin(math.pi*(across+up))*math.sin(math.pi*(across-up)))
                    loft = .056*border*(1-math.exp(-3.2*valley))
                    return fold(u,t,lift-loft)
                return panel(name,[[lining_point(u,t) for u in np.linspace(0,1,121)]
                             for t in np.linspace(0,1,49)],mat,.007,reverse=side < 0)
            return panel(name,[[fold(u,t,lift) for u in np.linspace(0,1,72)]
                         for t in np.linspace(t0,t1,24)],mat,.007,reverse=side < 0)
        collar = facing("Raised collar",0,1,0,lining)
        outer = facing("Collar facing",.04,.98,.068,fabric)
        if quilted and side > 0:
            collar_guard(fold)
        if quilted:
            # Wrap the binding over both cut edges and tuck the seam below
            # the lip. The inside and outside have different tessellation.
            rim = []
            for f in np.linspace(0,1,11):
                row = []
                for u in np.linspace(0,1,121):
                    x,y,z = fold(u,1-.02*f,.068*f)
                    row.append((x,y+.063*math.sin(math.pi*f),z))
                rim.append(row)
            panel("Collar roll",rim,fabric,.004,reverse=side > 0)
            tube("Collar cord",[fold(u,.92,-.031) for u in np.linspace(.015,1,86)],.019,edge)
            tube("Collar lip",outer[-1],.046,fabric)
        if not quilted:
            # Bind both shells continuously from the zipper to the nape.
            if not lapels:
                storm_roll(fold,side,fabric)
            rim = []
            for q in np.linspace(0,1,9):
                rim.append([tuple(Vector(a).lerp(Vector(b),float(q))+
                                  Vector((0,.042*math.sin(math.pi*q),0)))
                            for a,b in zip(collar[-1],outer[-1])])
            panel("Rain binding",rim,edge,.004,reverse=side > 0)
            tube("Rain seam",rim[4],.011,thread)
            # Use the actual facing normals so the stitching stays on
            # the inside of the rolled lip even where the fabric doubles.
            lining_rows = []
            for i in range(9,22):
                row = []
                for j in range(2,len(collar[i])):
                    following = min(j+1,len(collar[i])-1)
                    tangent = Vector(collar[i][following])-Vector(collar[i][j-1])
                    rise = Vector(collar[i+1][j])-Vector(collar[i-1][j])
                    inward = tangent.cross(rise).normalized()*(-side)
                    puff = .044+.042*math.sin(math.pi*(i-9)/6)**2
                    row.append(tuple(Vector(collar[i][j])+inward*puff))
                lining_rows.append(row)
            panel("Rain liner",lining_rows,lining,.004,reverse=side > 0)
            for row in (lining_rows[6],lining_rows[-1]):
                tube("Rain seam",row,.024,edge)
            tube("Rain turnback",[row[0] for row in lining_rows],.024,lining)
        tube("Binding",collar[-1],.046,fabric)
        tube("Seam",collar[-3],.009,thread)
        tube("Closure",[r[0] for r in collar],.035,edge)
        if not quilted:
            # Join both front edges with a turned strip over the raw cut.
            turn = [[tuple(Vector(inner[0]).lerp(Vector(outside[0]),float(q))+
                           Vector((-side*.046,.0,.024))*math.sin(math.pi*q))
                     for q in np.linspace(0,1,11)] for inner,outside in zip(collar,outer)]
            panel("Rain facing tape",turn,edge,.004,reverse=side < 0)
            tube("Rain facing welt",turn[-1],.04,edge,torso)
            tube("Rain facing stitch",[r[6] for r in turn],.012,thread,torso)
        for t in (.15,.38,.60):
            sphere("Stud",fold(.035,t,.117),(.042,.042,.026),steel,"Chest")
        # One continuous saddle from the chest over the shoulder. Keep
        # the outer padded edge over the sleeve while the arm swings.
        def saddle(u,t,lift=0):
            a = -1.73+3.46*t
            roll = smooth(.40,1,u)
            x = .86+(1.77 if quilted else 1.94)*u-.15*math.sin(a)**2*u**3
            ridge = .019*math.sin(17*u+3*a)+.014*math.cos(31*u-4*a)
            r = lift+ridge
            if not quilted:
                # The flap and patch share the same shoulder ease.
                r += .075*smooth(.65,.94,u)
                x += .098*smooth(.77,.94,u)*math.exp(-((t-.56)/.17)**2)
            y = 4.87+(1.02+r)*math.cos(a)-.71*roll**2-.12*u**10-.18*roll
            inside = smooth(.25,0,u)
            x += (.235 if quilted else .265)*inside
            y -= (.235 if quilted else .22)*inside*math.cos(a)
            z = .20+(1.26-.64*roll**2-.20*u**8+r)*math.sin(a)
            return side*(x+lift*roll),y,z
        def strip(name,u0,u1,t0,t1,lift,mat,thick=.006):
            return panel(name,[[saddle(u,t,lift) for u in np.linspace(u0,u1,24)]
                         for t in np.linspace(t0,t1,45)],mat,thick,shoulder,reverse=side > 0)
        strip("Jacket saddle",.215 if lapels else 0,1,0,1,0,fabric,.012)
        for u in (.63,.992):
            if quilted and u > .98:
                # Roll the outer seam under the rigid guard where the
                # saddle flexes into the sleeve during the forward swing.
                path = [saddle(u-.083*smooth(.16,.33,min(t,1-t)),t,.064)
                        for t in np.linspace(0,1,58)]
                tube("Shoulder return",path,.025,edge,shoulder)
            elif u > .98:
                # Bind the actual flap edge instead of the narrower shell
                # beneath it. Follow the return down into the underarm.
                path = [saddle(.95,t,.125) for t in np.linspace(.30,.97,58)]
                tube("Welt",path,.029,edge,shoulder)
            else:
                tube("Welt",[saddle(u,t,.064) for t in np.linspace(0,1,58)],.029,edge,shoulder)
        if lapels:
            lapels(side, coat, saddle, fold)
            continue
        strip("Webbing",.22,.43,.12,.99,.085,edge)
        for u in (.25,.40):
            tube("Seam",[saddle(u,t,.12) for t in np.linspace(.15,.98,55)],.009,thread,shoulder)
        slider = (.846,.932) if quilted and side > 0 else (.73,.82)
        if not quilted:
            rain_harness(side,saddle,lining)
            slider = (.835,.942) if side < 0 else (.725,.815)
        for t in slider:
            tube("Buckle",[saddle(u,t,.148) for u in np.linspace(.196,.46,13)],.032,steel,shoulder)
        for u in (.196,.46):
            tube("Buckle",[saddle(u,t,.148) for t in np.linspace(*slider,13)],.032,steel,shoulder)
        if quilted:
            # Keep the whole hard shell on a common transform, including trim.
            mount = shoulder(side*2.15,5.25,.2)
            def plate(x,y,z):
                return mount
            shoulder_tape(saddle,side)
            strip("Safety inset",.49,.54,.75,.923,.149,edge,.003)
            # Faceted shell with clipped corners and a recessed centre.
            def guard(f,t,d):
                clip = max(0,abs(t-.5)-.33)*.46
                u = .60+clip+(.362-2*clip)*f
                y = .16+.69*t
                return saddle(u,y,d+.043*(1-abs(2*f-1)))
            for name,d,m,k in [("Shoulder shell",.099,steel,0),("Shoulder inset",.165,fabric,.10)]:
                rows = [[guard(f,t,d) for f in np.linspace(k,1-k,19)]
                        for t in np.linspace(k,1-k,37)]
                panel(name,rows,m,.008,plate,reverse=side > 0)
                for j in (0,-1):
                    tube("Panel edge",[row[j] for row in rows],.025,edge,plate)
                    tube("Panel edge",rows[j],.025,edge,plate)
            if side > 0:
                # Raised escutcheon on the same rigid mount as the shell.
                def crest(u,v,lift):
                    width = .54-.22*smooth(.55,1,v)
                    return guard(.50+width*(u-.5),.49+.43*v,
                                 .246+.038*math.sin(math.pi*u)+lift)
                panel("Shoulder crest",[[crest(u,v,0) for u in np.linspace(0,1,16)]
                      for v in np.linspace(0,1,21)],steel,.009,plate,reverse=True)
                for u in (.04,.96):
                    tube("Panel edge",[crest(u,v,.052) for v in np.linspace(.06,.94,16)],.016,edge,plate)
                # Inlaid border around the four gold bars, on the same
                # rigid mount as the shield so it cannot drift in a stride.
                for u in (.10,.90):
                    tube("Chevron fillet",[crest(u,v,.050) for v in np.linspace(.09,.87,22)],
                         .008,yellow,plate)
                for v in (.095,.865):
                    tube("Chevron fillet",[crest(u,v+.071*(1-abs(2*u-1)),.050)
                          for u in np.linspace(.10,.90,25)],.008,yellow,plate)
                for i in range(4):
                    tube("Chevron",[crest(u,.28+i*.16-.32*abs(u-.5),.066)
                                    for u in np.linspace(.15,.85,19)],.018,yellow,plate)
            else:
                for i in range(3):
                    tube("Chevron",[guard(f,.62+i*.079-.046*abs(2*f-1),.229)
                                    for f in np.linspace(.22,.78,15)],.022,yellow,plate)
        else:
            # Overlap the back shell and both shoulder returns. The low
            # edge sheds water outwards and the top hides under the collar.
            def vent(u,t):
                x = u*(1.72-.37*smooth(.44,.94,t))
                y = 4.12+.25*u*u+t*(1.64-.24*u*u)
                # Scoop the upper edge under the nape. The outer ends
                # still rise to meet the shoulder returns, but the centre
                # must stay below the visible inside of the raised collar.
                y -= .44*t*t*(1-smooth(.21,.80,u))
                z = -.99+.26*u*u+.14*t-.052*math.sin(4*u)*math.sin(4*t)
                z += .18*smooth(.78,1,t)+.135*smooth(.94,1,u)
                z -= .255*smooth(.61,1,t)*(1-smooth(.32,.89,u))
                return side*x,y,z
            rain = [[vent(u,t) for u in np.linspace(0,1,39)]
                    for t in np.linspace(0,1,25)]
            panel("Rain flap back",rain,fabric,.009,reverse=side > 0)
            tube("Vent piping",rain[0],.033,edge,torso)
            tube("Vent seam",rain[1],.011,thread,torso)
            for a,b in [(.25,.40),(.40,.25)]:
                tube("Vent tack",[saddle(u,t,.119) for t,u in
                     zip(np.linspace(.138,.205,16),np.linspace(a,b,16))],.011,thread,shoulder)
            strip("Rain flap",.40,.95,.30,.97,.072,lining)
            if signal_stripes:
                strip("Signal stripe",.52,.59,.39,.91,.154,yellow,.004)
            strip("Patch",.48,.79,.64,.92,.123,yellow)
            for u in (.51,.76):
                tube("Seam",[saddle(u,t,.159) for t in np.linspace(.66,.91,18)],.009,edge,shoulder)
            for i in range(3):
                tube("Rank",[saddle(u,.71+i*.048,.169) for u in np.linspace(.55,.72,12)],.021,edge,shoulder)
            sphere("Stud",saddle(.85,.76,.116),(.049,.046,.048),steel,shoulder)


def lock(points, radius, colors, *, motion=""):
    a,b,c,d = np.asarray(points)
    curve = [(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
             for t in np.linspace(0,1,24)]
    if motion in ("Veil","Fringe"):
        # A loose bend at the cheek and a smaller return at the tips.
        # Neighbours at the same depth follow the same curl.
        phase = 8*c[2]+4*c[0]
        for k,p in enumerate(curve):
            fall = max(0.,(k/(len(curve)-1)-.37)/.63)
            # Ease in at the part, then keep a free tangent at the ends.
            turn = math.pi*fall*fall*(2-fall)
            roll = math.sin(phase+2*d[1])
            p[0] -= (.043+.034*math.sin(phase))*math.sin(1.16*turn)
            p[2] += (.078+.045*roll)*math.sin(1.58*turn)
            # Reverse the outer tips after the cheek, away from the jaw.
            if motion == "Veil":
                p[2] += .076*math.sin(2.32*turn+.52*roll)*fall
            p[2] += (.062+.092*roll)*fall**4
    strand = tube("Lock",curve,radius,random.choice(colors),"Head",True)
    if motion:
        strand["motion"] = motion
