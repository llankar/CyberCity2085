"""Fit interlocking links to a skinned bust in Blender rest coordinates."""
import math

import numpy as np
from mathutils import Vector
from studio_human import position, smooth, tube


def necklace(tree, metal, *, label, height, width, rise_amount, clearance, scale=1,
             shoulder_gap=None):
    def gap_at(y):
        if shoulder_gap is None:
            return clearance
        # Preserve the bail contact at the sternum. Let the narrower
        # links rest directly on the clavicles as they wrap behind the neck.
        return clearance+(shoulder_gap-clearance)*smooth(height+.12,height+.55,y)

    # Project a closed loop onto the clavicles from above and in front
    # instead of sinking a straight return through the trapezius.
    def chain_contact(angle):
        sn, cs = math.sin(angle), math.cos(angle)
        x = width*sn
        rise = smooth(.0,.86,abs(sn))
        y = height+rise_amount*abs(sn)**1.4+.19*(1-cs)
        direction = Vector((.16*sn,-cs,.64*rise)).normalized()
        start = position(x,y,.23)+direction*.26
        hit,normal,_,_ = tree.ray_cast(start,-direction)
        if hit is None:
            raise ValueError(("Missing clavicle contact",angle))
        p = (hit+gap_at(hit.z*10-8.1676)*normal)*10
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
            minimum = gap_at(hit.z*10-8.1676)-.0001
            if gap < minimum:
                p += normal*(minimum-gap)
            loop[i] = p.x*10,p.z*10-8.1676,-p.y*10
    loop = np.vstack([loop,loop[0]])
    arc = np.r_[0,np.cumsum(np.linalg.norm(np.diff(loop,axis=0),axis=1))]
    count = 2*round(arc[-1]/(.071*scale))
    samples = np.linspace(0,arc[-1],count*4+1)
    chain = np.column_stack([np.interp(samples,arc,axis) for axis in loop.T])
    tube(label,chain,.0065*scale,metal,None)
    for i in range(0,len(chain)-1,4):
        p = Vector(chain[i])
        along = (Vector(chain[i+2])-Vector(chain[(i-2)%(len(chain)-1)])).normalized()
        across = along.cross(Vector((0,0,1))).normalized()
        if i%8 == 0:
            across = across*.32+along.cross(across)*.947
        link = [tuple(p+.025*scale*math.cos(a)*along+.014*scale*math.sin(a)*across)
                for a in np.linspace(0,math.tau,13)]
        tube(label+" link",link,.0055*scale,metal,None)
