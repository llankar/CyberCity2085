"""Rook's wraparound outer shell, cut in the rest pose and bound to the torso."""
import math
import numpy as np
from studio_human import apply, grid, smooth, tube, sphere, steel, material

thread = material("Sage thread", (.13,.21,.154), .86)
zipper = material("Oxidized teeth", (.23,.18,.091), .4, .61)


def torso(x, y, z):
    spine = smooth(.35,1.9,y)
    chest = smooth(2.3,4.3,y)
    return {"Pelvis": 1-spine, "Spine": spine-chest, "Chest": chest}


def fabric_uv(obj, rows):
    # Use measured panel distances so the weave continues over the shoulder
    # instead of collapsing where the cloth turns towards the back.
    p = np.array(rows)
    def distance(axis):
        steps = np.linalg.norm(np.diff(p,axis=axis),axis=2).mean(axis=1-axis)
        return .1*np.r_[0,np.cumsum(steps)]
    u,v = distance(1),distance(0)
    layer = obj.data.uv_layers[0]
    for loop in obj.data.loops:
        r,c = divmod(loop.vertex_index,len(u))
        layer.data[loop.index].uv = (u[c],v[r])


def jacket(side, green, lapel, ink, amber):
    def cut(t, u, lift=0):
        # The opening gradually widens into the lapels. The outer edge
        # of each half meets the other half along the central back seam.
        front = .27+.23*t+.14*smooth(.68,1,t)
        a = front+(math.pi-front)*u
        y = -.12+5.73*t-.68*t**5*math.sin(a)**2+.068*math.sin(4*a)*(1-t)
        keys = [-.2,.65,2.1,3.55,4.13,4.96,5.62]
        width = np.interp(y,keys,[1.91,1.92,1.77,1.94,2.06,2.14,1.74])
        depth = np.interp(y,keys,[1.48,1.51,1.57,1.84,1.74,1.46,1.13])
        back = np.interp(y,keys,[1.17,1.2,.73,.61,.72,.81,.72])
        fold = math.sin(10*y+2*math.sin(4*a)+side*.4)
        drape = .036*math.sin(15*a+.65*math.sin(2*y))+.023*math.cos(27*a-2*y)
        drape += .059*fold*math.exp(-((y-1.19)/.96)**2)
        r = drape*math.sin(math.pi*t)**.5 + lift
        s, c = math.sin(a), math.cos(a)
        x = side*(width+r)*s**.92
        z = (depth-back)*.5+((depth+back)*.5+r)*math.copysign(abs(c)**.81,c)
        return x,y,z

    def panel(name, u0, u1, t0, t1, lift, mat, thick, rows=32, cols=15):
        surface = [[cut(t,u,lift) for u in np.linspace(u0,u1,cols)] for t in np.linspace(t0,t1,rows)]
        obj = grid(name,surface,mat,torso)
        # Follow the circumference, including the flanks, without stretching
        # the grain at the side seam.
        uv = obj.data.uv_layers[0]
        for loop in obj.data.loops:
            r,c = divmod(loop.vertex_index,cols)
            uv.data[loop.index].uv = (.50*(u0+(u1-u0)*c/(cols-1)),.57*(t0+(t1-t0)*r/(rows-1)))
        apply(obj,"SOLIDIFY",thickness=thick,offset=0)
        return surface

    main = panel("Jacket wrap",0,1,0,1,0,green,.009,92,86)
    panel("Wind flap",0,.071,.015,.998,.062,lapel,.006,86)
    panel("Ribbing hem",.072,.995,0,.074,.054,ink,.006,10,76)
    panel("Yoke",.064,.45,.837,.993,.062,green,.007,18,40)
    for u, radius, mat in [(0,.039,ink),(.064,.021,ink),(.079,.009,thread),(.346,.018,lapel)]:
        tube("Welt",[cut(t,u,.092) for t in np.linspace(.015,.99,96)],radius,mat,torso)
    tube("Hem",[cut(.073,u,.081) for u in np.linspace(.076,.99,76)],.018,lapel,torso)
    tube("Shoulder seam", [cut(.838,u,.092) for u in np.linspace(.067,.45,45)],.023,ink,torso)
    tube("Shoulder stitch",[cut(.852,u,.096) for u in np.linspace(.07,.45,45)],.009,thread,torso)
    for i in range(58):
        t = .042+i*.016
        tube("Zip tooth",[cut(t,u,.105) for u in [.002,.016]],.016,zipper,torso)
    for t in (.15,.38,.61,.83):
        sphere("Stud",cut(t,.042,.116),(.043,.043,.038),steel,torso)
    for t in (.22,.24):
        tube("Pocket welt",[cut(t+u*.36,u,.069) for u in np.linspace(.112,.29,28)],.046,ink,torso)
    tube("Pocket edge",[cut(.255+u*.36,u,.074) for u in np.linspace(.112,.29,28)],.011,thread,torso)
    panel("Insignia",.092,.177,.64,.809,.079,ink,.005)
    for i in range(6 if side < 0 else 2):
        t = .777-i*.022
        tube("Rank",[cut(t,u,.125) for u in np.linspace(.102,.166,14)],.026,amber,torso)
    # Saddle panel over the clavicle. Roll the outside down over the
    # sleeve cap. The front follows the chest, the back meets the collar.
    # Underlap keeps the sleeve root covered as the upper arm rotates.
    rows = []
    for h in np.linspace(-.71,1.56,24):
        rows.append([(side*(1.85+.806*math.cos(h)*math.sin(a)),
                      5.09+.694*math.sin(h)-.245*math.sin(a)*math.cos(h),
                      .17+.97*math.cos(a)*math.cos(h)) for a in np.arange(48)*math.tau/48])
    cap = grid("Jacket sleeve cap",rows,green,torso,True)
    apply(cap,"SOLIDIFY",thickness=.006)
    tube("Sleeve welt",rows[3]+[rows[3][0]],.023,lapel,torso)

    # Wrap the sleeve cap in a padded yoke. Welt and topstitching are
    # lifted along the same surface normal as the padding.
    def saddle(f, t, lift=0):
        a = -1.65+3.46*t
        roll = smooth(.44,1,f)
        fold = .019*math.sin(13*f+4*a)+.012*math.sin(25*f-2*a)
        piping = .033*math.exp(-((f-.72)/.058)**2)
        r = lift+fold+piping
        x = .87+1.91*f-.17*f**3*math.sin(a)**2+lift*roll
        y = 4.93+(.99+r)*math.cos(a)-.74*roll**2-.30*f**12-.09*f
        z = .17+(1.36-.61*roll**2-.21*f**12+r)*math.sin(a)
        return side*x,y,z
    cap = [[saddle(f,t) for f in np.linspace(0,1,55)] for t in np.linspace(0,1,62)]
    obj = grid("Jacket saddle",cap,green,torso)
    fabric_uv(obj,cap)
    apply(obj,"SOLIDIFY",thickness=.009,offset=0)
    for f, r, mat in [(.72,.035,ink),(.68,.009,thread),(.76,.009,thread),(.99,.035,lapel)]:
        tube("Yoke piping",[saddle(f,t,.052) for t in np.linspace(.02,.995,64)],r,mat,torso)
    tube("Shoulder seam",[saddle(f,1,.053) for f in np.linspace(0,1,48)],.033,ink,torso)
    tube("Shoulder stitch",[saddle(f,.984,.058) for f in np.linspace(0,1,48)],.011,thread,torso)
    strap = [[saddle(f,t,.087) for f in np.linspace(.21,.83,26)] for t in np.linspace(.39,.63,14)]
    obj = grid("Jacket epaulette",strap,lapel,torso)
    fabric_uv(obj,strap)
    apply(obj,"SOLIDIFY",thickness=.006,offset=0)
    for t in [.39,.63]:
        tube("Piping",[saddle(f,t,.122) for f in np.linspace(.21,.83,26)],.021,ink,torso)
    sphere("Stud",saddle(.69,.58,.124),(.075,.053,.075),steel,torso)
