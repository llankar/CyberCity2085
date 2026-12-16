"""Shared sleeve construction and Rook's wraparound outer shell."""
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


def shoulder(x, y, z):
    # Soft sleeve root. Keep the collar anchored, with more freedom
    # at the underarm than along the taped shoulder line.
    arm = smooth(1.65, 2.76, abs(x)) * (.88-.46*smooth(4.23,5.75,y))
    return {"Chest": 1-arm, "ArmL" if x > 0 else "ArmR": arm}


def reach_shape(obj, side, folds, name="Reach"):
    # Solidify duplicates the pattern for the lining. Both faces need
    # identical displacements or they split when the arm swings.
    folds = np.asarray(folds).reshape(-1,3)
    assert len(obj.data.vertices) == 2*len(folds)
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
    reach = obj.shape_key_add(name=name+("L" if side > 0 else "R"), from_mix=False)
    for i, vertex in enumerate(reach.data):
        dx,dy,dz = folds[i % len(folds)]*.1
        vertex.co.x += dx
        vertex.co.y -= dz
        vertex.co.z += dy


def sleeve(side, fabric, lapel, ink, *, cut="leather"):
    root = np.array([1.90,5.25,.10])
    elbow = np.array([3.13,3.49,.13])
    wrist = np.array([4.31,2.45,1.76])
    upper, lower = elbow-root, wrist-elbow
    axis = (upper+lower)/np.linalg.norm(upper+lower)
    suffix = "L" if side > 0 else "R"

    def bend(x, y, z):
        # Blend across a plane bisecting the bent elbow, independent of
        # the sleeve radius. Chest influence fades at the sleeve head.
        d = np.dot((abs(x),y,z)-elbow,axis)
        forearm = smooth(-.78,.78,d)
        chest = (1-smooth(-2.04,-1.32,d))*.43
        return {"Chest": chest, "Arm"+suffix: 1-chest-forearm, "Forearm"+suffix: forearm}

    def ring(t, lift=0, reach=0):
        # Round the inside of the bend rather than intersecting two cylinders.
        k = smooth(.68,1.32,t)
        tangent = upper*(1-k)+lower*k
        tangent /= np.linalg.norm(tangent)
        u = np.cross(tangent,[0,0,1])
        u /= np.linalg.norm(u)
        v = np.cross(tangent,u)
        center = elbow+(t-1)*(upper if t<1 else lower)
        center += (lower-upper)*.06*max(0,1-abs(t-1)/.32)**2
        center -= .087*v*math.exp(-((t-1)/.35)**2)
        radius = np.interp(t,[.03,.22,.38,.72,1,1.26,1.65,1.88],
                           [.38,.64,.676,.62,.575,.56,.45,.36])
        if cut == "quilted":
            center[0] -= .16*smooth(.91,.18,t)
            radius *= .94+.06*smooth(.68,1.02,t)
        elif cut == "oilskin":
            radius += .047*math.sin(math.pi*t/1.88)
            # Keep the seam under the rain flap as the elbow swings forward.
            radius -= .102*math.exp(-((t-.285)/.148)**2)
            center[0] -= .046*smooth(.52,.12,t)
        points = []
        for a in np.linspace(0,math.tau,48,endpoint=False):
            wave = 33*t+2.35*math.sin(2*a+3*t)+side*.5
            stress = math.exp(-((t-1.11)/.34)**2)+.69*math.exp(-((t-1.6)/.13)**2)
            fold = .035*stress*(math.sin(wave)+.36*math.cos(1.7*wave))
            if cut == "quilted":
                fold *= .66
                fold += .037*abs(math.sin(4*a+11*t)*math.sin(4*a-11*t))**.62
            elif cut == "oilskin":
                fold += .034*stress*math.cos(20*t-3*a)+.019*math.sin(11*a+4*t)
                # Roll the sleeve head over the gusset on the outer arm.
                # Leave the inner seam flat where it passes the chest.
                fold += .082*math.exp(-((t-.23)/.17)**2)*max(0,-math.cos(a))**2
            elif cut == "leather":
                # Tuck the crown inside the yoke and roll the exposed
                # hide back over the armhole instead of a hard crossing.
                line = t-.49-.026*math.sin(2*a+.36*side)
                fold += max(0,-math.cos(a))**1.5 * (
                    .028*math.exp(-(line/.062)**2)
                    -.215*smooth(.01,.14,t)*smooth(.49,.32,t)
                    -.033*math.exp(-((line-.085)/.052)**2))
            if cut != "leather":
                fold *= smooth(1.81,1.63,t)
            if reach:
                # Pin the root, elbow patch and both longitudinal seams.
                # Draw fabric diagonally across the outside of the biceps.
                outside = smooth(.79,2.1,a)*smooth(6.14,4.55,a)
                gate = smooth(.29,.48,t)*smooth(1.03,.86,t)*outside
                bend_line = t-.59-.138*math.sin(a+.28*side)
                if reach < 0:
                    # The rear of Rook's sleeve bunches on the return.
                    # Taper before the outside seam and the elbow patch.
                    line = t-.626+.082*math.cos(a-.45)
                    relief = .044*math.exp(-(line/.087)**2)
                    relief -= .022*math.exp(-((line-.114)/.078)**2)
                    fold += gate*relief*smooth(4.41,2.38,a)*smooth(.88,.77,t)
                elif cut == "quilted":
                    # The batting compresses in broad, shallow rolls.
                    relief = .049*math.exp(-(bend_line/.103)**2)
                    relief -= .032*math.exp(-((bend_line-.138)/.073)**2)
                else:
                    relief = .078*math.exp(-(bend_line/.067)**2)
                    relief -= .042*math.exp(-((bend_line-.078)/.044)**2)
                    relief += .047*math.exp(-((t-.805+.084*math.cos(2*a))/.061)**2)
                if reach > 0:
                    fold += reach*gate*relief*(.72 if cut == "leather" else 1.)
            r = radius+lift+fold+.016*math.sin(7*a-4*t)
            p = center+r*(math.cos(a)*u+math.sin(a)*v)
            if cut == "leather":
                # The lowered saddle leaves less room for the sleeve head.
                # Tuck only the outer crown, clear of the armpit and elbow.
                p[0] -= .195*smooth(4.53,4.94,p[1])*smooth(1.86,2.25,p[0])
            points.append((side*p[0],p[1],p[2]))
        return points

    def wrap(name, rows, mat):
        # Duplicate the seam vertices to unwrap the entire circumference.
        panel = [row+[row[0]] for row in rows]
        if side < 0:
            panel = [row[::-1] for row in panel]
        obj = grid(name,panel,mat,bend)
        fabric_uv(obj,panel)
        apply(obj,"SOLIDIFY",thickness=.005,offset=0)
        return obj

    rows = [ring(t) for t in np.linspace(.03,1.87,96)]
    jacket_mesh = wrap("Jacket",rows,fabric)
    reached = [ring(t,reach=1) for t in np.linspace(.03,1.87,96)]
    folds = np.array(reached)-np.array(rows)
    folds = np.concatenate((folds,folds[:,:1]),axis=1)
    reach_shape(jacket_mesh,side,folds if side > 0 else folds[:,::-1])
    if cut == "leather":
        returned = [ring(t,reach=-1) for t in np.linspace(.03,1.87,96)]
        reverse = np.array(returned)-np.array(rows)
        reverse = np.concatenate((reverse,reverse[:,:1]),axis=1)
        reach_shape(jacket_mesh,side,reverse if side > 0 else reverse[:,::-1],"Backswing")
    for i in [3,5]:
        tube("Sleeve seam",[row[i] for row in rows],.019,lapel,bend)
    cuff = [ring(t,.038) for t in np.linspace(1.69,1.89,14)]
    wrap("Jacket cuff",cuff+[ring(1.89,-.026),ring(1.85,-.079)],ink)
    for edge in (cuff[0],cuff[-1]):
        tube("Cuff edge",edge+[edge[0]],.026,lapel,bend)
    sphere("Stud cuff",cuff[7][23],(.057,.057,.057),steel,bend)
    if cut == "leather":
        # A padded inset cut on the bias. Sample the same compressed leather
        # as the sleeve so the welt follows the creases and the bent wrist.
        patch = []
        for t in np.linspace(1.19,1.658,49):
            row = []
            base, raised = np.array(ring(t)), np.array(ring(t,1))
            for j in range(20,41):
                u = (j-20)/20
                v = (t-1.19)/.468
                d = 3.25*v+.47*u+.09*math.sin(math.pi*u)
                pillow = math.sin(math.pi*u)*math.sin(math.pi*v)
                lift = .052+pillow*(.025+.058*math.sin(math.pi*d)**2)
                row.append(tuple(base[j]+lift*(raised[j]-base[j])))
            patch.append(row if side > 0 else row[::-1])
        obj = grid("Jacket bracer",patch,lapel,bend)
        fabric_uv(obj,patch)
        apply(obj,"SOLIDIFY",thickness=.006,offset=0)
        for i in (0,-1):
            tube("Bracer welt",[row[i] for row in patch],.022,ink,bend)
            tube("Bracer welt",patch[i],.022,ink,bend)
        for i in (1,-2):
            tube("Bracer stitch",[row[i] for row in patch[2:-2]],.009,thread,bend)
    else:
        # A separate reinforcement with stitched edges wraps the forearm.
        patch = [ring(t,.052)[12:36] for t in np.linspace(1.17,1.68,27)]
        if side < 0:
            patch = [row[::-1] for row in patch]
        obj = grid("Sleeve reinforcement",patch,lapel,bend)
        fabric_uv(obj,patch)
        apply(obj,"SOLIDIFY",thickness=.006,offset=0)
        for i in (0,-1):
            tube("Sleeve binding",[row[i] for row in patch],.021,ink,bend)
            tube("Sleeve binding",patch[i],.021,ink,bend)


def jacket(side, green, lapel, ink, amber):
    sleeve(side,green,lapel,ink)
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
        # Ease the hide into the rear armhole. Keep the centre back on
        # grain rather than carrying the periodic front ripples around it.
        rear = smooth(.46,.61,u)
        drape *= 1.-.86*rear
        back_tension = 0.
        for anchor, slope, span, height, centre, spread in (
                (.67,.48,.034,.084,.701,.137),
                (.52,.26,.025,.048,.66,.102),
                (.26,-.32,.052,.098,.78,.207),
                (.172,-.15,.027,.058,.727,.181)):
            line = anchor+slope*(.72-u)+.022*math.sin(13*u+side)+side*.012
            d = (t-line)/span
            back_tension += height*math.exp(-((u-centre)/spread)**2)*(
                math.exp(-d*d)-.57*math.exp(-((d-1.29)/.88)**2))
        # Two long darts shape the waist. End both above the hem band.
        dart = (u-.726-.043*smooth(.25,.78,t))/.029
        length = smooth(.077,.16,t)*smooth(.728,.49,t)
        back_tension += length*(.061*math.exp(-(dart+1.11)**2)-.046*math.exp(-dart*dart))
        drape += rear*back_tension*smooth(1.,.876,u)*smooth(.074,.131,t)
        # Tension fans out from the pocket ends. Taper each ridge before
        # reaching the storm flap, insignia or side seam.
        for origin, slope, span, strength in ((.196,.87,.023,.088),
                                              (.325,-.62,.032,.109),
                                              (.556,-.98,.024,.069)):
            line = origin+slope*(u-.168)+.014*side+.012*math.sin(18*u)
            d = (t-line)/span
            taper = math.exp(-((u-.203)/.104)**2)*smooth(.076,.13,u)
            drape += strength*taper*(math.exp(-d*d)-.56*math.exp(-(d-1.41)**2))
        r = drape*math.sin(math.pi*t)**.5 + lift
        s, c = math.sin(a), math.cos(a)
        x = side*(width+r)*s**.92
        z = (depth-back)*.5+((depth+back)*.5+r)*math.copysign(abs(c)**.81,c)
        # Tuck the upper tape beneath the shoulder piece so its piping
        # cannot appear through the leather as a sharp triangular edge.
        z -= .34*smooth(.762,.89,t)*smooth(.26,0,u)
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
    for offset, label, r, dye in [(0., "Back dart", .019, lapel), (.011, "Dart seam", .008, thread)]:
        path = [cut(t,.726+.043*smooth(.25,.78,t)+offset,.071) for t in np.linspace(.072,.813,89)]
        tube(label,path,r,dye,torso)
    panel("Wind flap",0,.071,.015,.729,.062,lapel,.006,86)
    panel("Ribbing hem",.072,.995,0,.074,.054,ink,.006,10,76)
    panel("Yoke",.064,.45,.837,.993,.062,green,.007,18,40)
    for u, radius, mat in [(0,.039,ink),(.064,.021,ink),(.079,.009,thread),(.346,.018,lapel)]:
        end = .73 if u < .1 else .99
        tube("Welt",[cut(t,u,.092) for t in np.linspace(.015,end,96)],radius,mat,torso)
    tube("Hem",[cut(.073,u,.081) for u in np.linspace(.076,.99,76)],.018,lapel,torso)
    tube("Shoulder seam", [cut(.838,u,.092) for u in np.linspace(.067,.45,45)],.023,ink,torso)
    tube("Shoulder stitch",[cut(.852,u,.096) for u in np.linspace(.07,.45,45)],.009,thread,torso)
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
        # Compress the crown under the saddle without pulling the armhole
        # or its welt away from the sleeve during an arm swing.
        tuck = .175*smooth(.06,1.18,h)
        row = []
        for a in np.arange(48)*math.tau/48:
            lateral = math.cos(h)*math.sin(a)
            # Keep the outer crown beneath the rolled shoulder in motion.
            inset = smooth(.53,.87,lateral)*smooth(-.41,-.04,h)
            # The diagonal seam crosses the front of the cap in backswing.
            seat = smooth(.08,.51,lateral)*smooth(-.36,.34,h)
            row.append((side*(1.85+.806*lateral-.079*inset),
                        5.09+.556*math.sin(h)-.27*lateral-tuck-.06*inset-.087*seat,
                        .17+.97*math.cos(a)*math.cos(h)))
        rows.append(row)
    cap = grid("Jacket sleeve cap",rows,green,shoulder,True)
    apply(cap,"SOLIDIFY",thickness=.006)
    tube("Sleeve welt",rows[3]+[rows[3][0]],.023,lapel,shoulder)

    # Wrap the sleeve cap in a padded yoke. Welt and topstitching are
    # lifted along the same surface normal as the padding.
    def saddle(f, t, lift=0):
        # Round the inner rear corner into the armhole. Offset both
        # pattern axes together, keeping the cap and top tab unchanged.
        corner = max(0.,1-f/.235-t/.109)**2
        f += .053*corner
        t += .024*corner
        a = -1.65+3.46*t
        roll = smooth(.44,1,f)
        # Tension lines radiate from the neck and settle into the armhole.
        front = smooth(.64,.73,t)*smooth(.988,.917,t)
        fold = (.026*math.sin(13*f+4*a)+.012*math.sin(25*f-2*a))*(1-.73*front)
        for start, slope, depth in ((.33,.24,.055),(.65,-.42,.043),(.92,-.31,.066)):
            d = (f-start-slope*(1-t)-.025*side)/.053
            fold += depth*(.65*math.exp(-(d+1.25)**2)-math.exp(-d*d))*smooth(.55,.94,t)
        # A compressed return under the tab, then a longer diagonal pull
        # from the armhole. Keep both out of the collar and outer piping.
        relief = front*smooth(.068,.21,f)*smooth(.677,.56,f)
        for root, slope, span, height in ((.708,.126,.024,.044),(.969,-.122,.021,.022)):
            d = (t-root-slope*f-.014*math.sin(8*f+side))/span
            fold += relief*height*(math.exp(-d*d)-.77*math.exp(-((d-1.17)/.71)**2))
        piping = .033*math.exp(-((f-.72)/.058)**2)
        r = lift+fold+piping
        x = .99+1.79*f-.17*f**3*math.sin(a)**2+lift*roll
        x += .23*smooth(.27,0,f)*smooth(.22,.74,math.cos(a))*smooth(.91,.42,t)
        y = 4.93+(.99+r)*math.cos(a)-.54*roll**2-.30*f**12-.28*f
        # Slope the leather over the deltoid instead of padding it level
        # with the collar. The tab and stitching use this same surface.
        y -= (.052+.187*f)*smooth(.07,.82,math.cos(a))
        z_relief = .13*smooth(.58,.88,t)*smooth(.86,.64,f)*smooth(.04,.31,f)
        y -= .115*(1-f)**3+.19*smooth(.69,1,t)*math.sin(math.pi*f)
        rear_edge = smooth(.22,0,t)
        y += rear_edge*(.238*smooth(.49,0,f)-.094*math.sin(math.pi*f))
        x += .138*rear_edge*smooth(.45,0,f)
        z = .17+(1.36-.61*roll**2-.21*f**12+r)*math.sin(a)
        z -= .19*(1-f)**2*smooth(.64,1,t)+z_relief
        # Carry the outer welt past the sleeve crown. Ease the extra
        # leather out before the tab and the front and back armholes.
        brim = smooth(.78,.97,f)*smooth(.06,.68,math.cos(a))
        x += .218*brim
        y += .055*brim
        # Turn the leather in behind the outer piping at f=.951.
        under = smooth(.951,1.,f)*smooth(.08,.72,math.cos(a))
        x -= .179*under
        y += .063*under
        return side*x,y,z
    # Gather the front leather diagonally as the elbow comes forward.
    # Pin the perimeter, the leather tab and all three taped seams.
    def gather(f, t):
        gate = smooth(.045,.22,f)*smooth(.665,.55,f)
        gate *= smooth(.635,.74,t)*smooth(.98,.89,t)
        amount = 0.
        # A long bias fold fans out from the collar. The two shorter
        # creases taper before meeting it instead of forming parallel ribs.
        for root, slope, width, height, centre, span in (
                (.659,.327,.041,.078,.38,.31),
                (.894,-.094,.027,.049,.245,.14),
                (.979,-.194,.021,.036,.51,.122)):
            u = (t-root-slope*f-.009*side-.011*math.sin(9*f+side))/width
            taper = math.exp(-((f-centre)/span)**2)
            amount += taper*height*(math.exp(-u*u)-.57*math.exp(-((u-.97)/.74)**2))
        a = -1.65+3.46*t
        return (0., amount*gate*math.cos(a), amount*gate*math.sin(a))

    def backswing(f, t):
        # The arm pulls the front taut and gathers the leather behind
        # the deltoid. Leave the epaulette, hem and piping stationary.
        gate = smooth(.105,.29,f)*smooth(.67,.54,f)
        gate *= smooth(.025,.11,t)*smooth(.38,.29,t)
        line = t-.105-.27*f-.013*math.sin(9*f+side)
        roll = .074*math.exp(-(line/.042)**2)-.041*math.exp(-((line+.05)/.029)**2)
        roll += .039*math.exp(-((t-.302+.09*f)/.031)**2)*smooth(.43,.2,f)
        a = -1.65+3.46*t
        return (0., gate*roll*math.cos(a), gate*roll*math.sin(a))

    pattern = [(f,t) for t in np.linspace(0,1,88) for f in np.linspace(0,1,55)]
    folds = np.array([gather(f,t) for f,t in pattern])
    reverse = np.array([backswing(f,t) for f,t in pattern])
    resting = np.array([saddle(f,t) for f,t in pattern])+.57*folds+.36*reverse
    cap = resting.reshape(88,55,3).tolist()
    obj = grid("Jacket saddle",cap,green,shoulder)
    fabric_uv(obj,cap)
    apply(obj,"SOLIDIFY",thickness=.009,offset=0)
    reach_shape(obj,side,folds)
    reach_shape(obj,side,reverse-.49*folds,"Backswing")
    # Bind the outer piping to the broad face, clear of the return.
    for f, r, mat in [(.72,.035,ink),(.68,.009,thread),(.76,.009,thread),(.951,.031,lapel)]:
        tube("Yoke piping",[saddle(f,t,.052) for t in np.linspace(.02,.995,64)],r,mat,shoulder)
    # Run the thread directly through the outer layer of the solidified
    # panel. Offsetting the pattern in X and Y left a loop in silhouette.
    seam = []
    width = len(cap[0])
    column = round(.926*(width-1))
    for row in range(2,len(cap)-1):
        i = row*width+column
        faces = [obj.data.vertices[j].co for j in (i,i+len(pattern))]
        # The two mirrored panels have opposite winding.
        x, z, y = max(faces,key=lambda p: side*p.x)
        seam.append((x*10,y*10-8.1676,-z*10))
    tube("Yoke topstitch",seam,.008,thread,shoulder)
    tube("Shoulder seam",[saddle(f,1,.053) for f in np.linspace(0,1,48)],.033,ink,shoulder)
    tube("Shoulder stitch",[saddle(f,.984,.058) for f in np.linspace(0,1,48)],.011,thread,shoulder)
    # Bind the curved edge where the two shoulder pieces overlap the
    # centre back. End the welt under the longitudinal piping.
    for inset, radius, label, finish in (
            (.0,.023,"Rear welt",ink),(.014,.007,"Rear stitch",thread)):
        edge = [saddle(inset,t,.024) for t in np.linspace(.212,inset*.48,24)]
        edge += [saddle(f,inset*.48,.024) for f in np.linspace(inset,.72,46)[1:]]
        tube(label,edge,radius,finish,shoulder)
    strap = [[saddle(f,t,.087) for f in np.linspace(.21,.83,26)] for t in np.linspace(.39,.63,14)]
    obj = grid("Jacket epaulette",strap,lapel,shoulder)
    fabric_uv(obj,strap)
    apply(obj,"SOLIDIFY",thickness=.006,offset=0)
    for t in [.39,.63]:
        tube("Piping",[saddle(f,t,.122) for f in np.linspace(.21,.83,26)],.021,ink,shoulder)
    # Short saddle stitches return across the free end of the leather tab.
    for t in (.414,.606):
        for f in np.linspace(.239,.766,16):
            tube("Shoulder stitch",[saddle(u,t,.125) for u in (f,f+.021)],.008,thread,shoulder)
    for t in np.linspace(.417,.587,9):
        tube("Shoulder stitch",[saddle(.795,v,.125) for v in (t,t+.012)],.008,thread,shoulder)
    sphere("Stud",saddle(.69,.58,.124),(.075,.053,.075),steel,shoulder)
    return cut, saddle
