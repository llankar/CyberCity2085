"""Shared human rig. Run through the actor-specific Blender entry points."""
import math
import random
import sys
from pathlib import Path

import bpy
from studio_cloth_detail import boot_front, boot_shaft, cover_fold, heel_counter, leg_finish, reinforce, shade_clothing, trouser_grain
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

studio = Path(sys.argv[sys.argv.index("--") + 1])
output = Path.cwd() / "godot/combat_missions_ui/cinematics"
bpy.ops.wm.read_factory_settings(use_empty=True)
entry = Path(sys.argv[sys.argv.index("--python")+1])
identity = entry.stem.split("_")[0].title()
# Reuse garment fitting and bone conventions independently of the face.
actor = {"Male47": "Oracle", "Male50": "Oracle", "Male48": "Oracle", "Male46": "Oracle", "Male45": "Oracle", "Male44": "Oracle", "Male43": "Oracle", "Male42": "Oracle", "Male41": "Oracle", "Male40": "Oracle", "Male39": "Oracle", "Male38": "Oracle", "Male37": "Oracle", "Male36": "Oracle", "Male35": "Oracle", "Male34": "Oracle", "Male33": "Oracle", "Male32": "Oracle", "Male31": "Oracle", "Male30": "Oracle", "Male29": "Oracle", "Male28": "Oracle", "Male27": "Oracle", "Male26": "Oracle", "Male24": "Oracle", "Male23": "Oracle", "Male22": "Oracle", "Male21": "Oracle", "Male19": "Oracle", "Male18": "Oracle", "Male17": "Oracle", "Male15": "Oracle", "Male13": "Oracle", "Male12": "Oracle", "Male11": "Oracle", "Male10": "Oracle", "Male09": "Oracle", "Male08": "Oracle", "Male06": "Oracle", "Male05": "Oracle", "Male04": "Oracle", "Male03": "Oracle", "Male02": "Oracle", "Male01": "Oracle", "Male07": "Oracle", "Male20": "Oracle", "Male25": "Oracle", "Female08": "Null", "Female29": "Null", "Female44": "Null", "Female39": "Null", "Female02": "Null", "Female07": "Null", "Female10": "Null", "Female01": "Null", "Female03": "Null", "Female05": "Null", "Female09": "Null", "Female11": "Null", "Female12": "Null", "Female13": "Null", "Female15": "Null", "Female16": "Null", "Female17": "Null", "Female18": "Null", "Female19": "Null", "Female21": "Null", "Female22": "Null", "Female23": "Null", "Female24": "Null", "Female25": "Null", "Female26": "Null", "Female27": "Null", "Female50": "Null", "Female49": "Null", "Female48": "Null", "Female47": "Null", "Female46": "Null", "Female45": "Null", "Female43": "Null", "Female42": "Null", "Female41": "Null", "Female40": "Null", "Female38": "Null", "Female37": "Null", "Female36": "Null", "Female35": "Null", "Female34": "Null", "Female33": "Null", "Female32": "Null", "Female31": "Null", "Female30": "Null", "Female28": "Null", "Female20": "Null", "Female14": "Null", "Female04": "Null"}.get(identity, identity)
random.seed({"Longshot":49, "Rook":14, "Oracle":16, "Null":6, "Male47":47, "Male50":50, "Male48":48, "Male46":46, "Male45":45, "Male44":44, "Male43":43, "Male42":42, "Male41":41, "Male40":40, "Male39":39, "Male38":38, "Male37":37, "Male36":36, "Male35":35, "Male34":34, "Male33":33, "Male32":32, "Male31":31, "Male30":30, "Male29":29, "Male28":28, "Male27":27, "Male26":26, "Male24":24, "Male23":23, "Male22":22, "Male21":21, "Male19":19, "Male18":18, "Male17":17, "Male15":15, "Male13":13, "Male12":12, "Male11":11, "Male10":10, "Male09":9, "Male08":8, "Male06":6, "Male05":5, "Male04":4, "Male03":3, "Male02":2, "Male01":1, "Male07":7, "Male20":20, "Male25":25, "Female08":8, "Female29":29, "Female44":44, "Female39":39, "Female02":2, "Female07":7, "Female10":10, "Female01":1, "Female03":3, "Female05":5, "Female09":9, "Female11":11, "Female12":12, "Female13":13, "Female15":15, "Female16":16, "Female17":17, "Female18":18, "Female19":19, "Female21":21, "Female22":22, "Female23":23, "Female24":24, "Female25":25, "Female26":26, "Female27":27, "Female50":50, "Female49":49, "Female48":48, "Female47":47, "Female46":46, "Female45":45, "Female43":43, "Female42":42, "Female41":41, "Female40":40, "Female38":38, "Female37":37, "Female36":36, "Female35":35, "Female34":34, "Female33":33, "Female32":32, "Female31":31, "Female30":30, "Female28":28, "Female20":20, "Female14":14, "Female04":4}[identity])


def position(x, y, z):
    return Vector((x, -z, y + 8.1676)) * 0.1


def smooth(a, b, x):
    t = min(1, max(0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def bell(t):
    return math.exp(-t*t)


def material(name, color, roughness=0.65, metal=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    node = mat.node_tree.nodes.get("Principled BSDF")
    node.inputs["Base Color"].default_value = (*color, 1)
    node.inputs["Roughness"].default_value = roughness
    node.inputs["Metallic"].default_value = metal
    return mat


skin = material("Portrait", (0.50, 0.21, 0.12))
cloth = material("Ribbed knit", (0.026, 0.035, 0.052))
leather = material("Graphite", (0.034, 0.041, 0.056), 0.45)
plum = material("Oxblood", (0.106, 0.036, 0.046), 0.52)
trim = material("Antique copper", (0.42, 0.17, 0.076), 0.38, 0.69)
steel = material("Brushed titanium", (0.12, 0.15, 0.18), 0.38, 0.72)
drill, facing, braid = leg_finish(actor, material)
teal = material("Enamel", (0.08, 0.58, 0.61), 0.33)
eye = material("Eye", (0.18, 0.135, 0.117), 0.22)
iris = material("Iris", (0.072, 0.148, 0.165), 0.28)
black = material("Pupil", (0.004, 0.002, 0.002), 0.2)

verts, faces = [], []
for line in (studio / "base.obj").read_text().splitlines():
    if line.startswith("v "):
        verts.append(tuple(map(float, line.split()[1:4])))
    elif line.startswith("g "):
        group = line.split()[1]
    elif line.startswith("f ") and group == "body":
        faces.append([int(token.split("/")[0])-1 for token in line.split()[1:]])
verts = verts[:max(map(max, faces))+1]

# Shape the adult jaw, neck, brow and shoulders before fitting garments.
def sculpt(x, y, z):
    shoulder = bell((y - 5.12) / 1.06)
    jaw = bell((y - 6.56) / 0.36) * smooth(0.55, 1.1, z)
    x *= 1 + 0.14 * shoulder + 0.105 * jaw + 0.07 * bell((y-5.95)/0.31)
    z += 0.055 * bell((y - 7.43) / 0.09) * smooth(1.0, 1.39, z)
    z -= 0.32 * bell((y - 4.45)/0.55) * smooth(0.75, 1.27, z)
    if actor == "Longshot":
        # Follow the upper arm in its diagonal rest pose. Preserve the
        # elbow and blend the shoulder into the clavicle at the armhole.
        side = 1 if x > 0 else -1
        u = abs(x)
        along = .57*(u-1.9)-.82*(y-5.25)
        across = .82*(u-1.9)+.57*(y-5.25)
        sleeve = smooth(1.63,2.13,u)*smooth(2.26,1.58,along)
        delta = sleeve*(.29*bell((along-.15)/.62)+.27*bell((along-1.23)/.55))
        x += side*(.82*across*delta+.11*sleeve)
        y += .57*across*delta+.135*bell((u-1.89)/.56)*bell((y-5.6)/.49)
        z += (z-.14)*(delta+.18*sleeve*bell((along-1.18)/.55))
        # Taper the outer deltoid into its insertion, letting the biceps
        # peak further down the front. Keep the armpit and cuff fixed.
        outer = smooth(-.12,.36,across)
        anterior = smooth(.08,.47,z)
        # The central fibres reach farther down the arm than the front
        # and rear heads. A transverse groove here reads as a ball joint.
        depth = z-.14
        central = bell((depth+.035)/.265)
        tip = .68+.36*central-.12*depth
        cap = bell((along-.32)/.48)*outer
        insertion = bell((along-tip)/.24)*outer
        ridge = bell((along-.44)/.53)*central*outer
        # Round the flat lateral shelf. The anterior bundle sweeps
        # diagonally back to the insertion above the biceps.
        anterior_head = bell((depth-.31+.19*along)/.19)
        sweep = bell((along-.32)/.38)*outer
        offset = sleeve*(-.031*cap+.072*ridge-.027*insertion
                         +sweep*(.029+.019*anterior_head))
        x += side*.82*offset
        y += .57*offset
        z += sleeve*(anterior*(.064*bell((along-1.27)/.44)
                               -.035*bell((along-.77+.27*across)/.21))
                     -.13*depth*cap
                     +.048*depth*bell((along-.86)/.38))
        # Carry the middle fibres past the cap before blending into the
        # insertion. Use the shaped arm axis so the crest stays in place.
        axial = .57*(abs(x)-1.9)-.82*(y-5.25)
        extension = (.023*outer*bell((z-.16)/.27)
                     *smooth(.70,.845,axial)*smooth(1.16,.90,axial))
        x += side*.82*extension
        # Carry the axillary fold down between the upper arm and chest.
        # Preserve the outer deltoid and the front contour of the harness.
        fold = bell((abs(x)-1.84)/.31)*bell((y-4.52)/.36)
        y -= .18*fold*bell((z-.055)/.39)
        y += .57*extension
        # Build out the proximal forearm along its own axis. Taper
        # before the wrist band, keeping the wrist and hand unchanged.
        if u > 2.45:
            axis = Vector((1.18,-1.04,1.63)).normalized()
            local = Vector((abs(x)-3.13,y-3.49,z-.13))
            distance = local.dot(axis)
            radial = local-axis*distance
            gain = (.235*bell((distance-.56)/.65)*smooth(-.36,.27,distance)
                    *smooth(1.48,.96,distance)*smooth(.82,.46,radial.length))
            x += side*radial.x*gain
            y += radial.y*gain
            z += radial.z*gain
        # Smooth the base mesh's lower chest bulge into the rib cage.
        trunk = smooth(1.98,1.42,u)
        front = smooth(.35,.94,z)
        pec = bell((u-.74)/.68)*bell((y-4.47)/.54)
        x += side*.14*bell((y-3.63)/1.31)*smooth(.45,1.46,u)*trunk
        z += front*trunk*(.193*pec-.245*bell((y-3.45)/.7)
                          -.046*bell(u/.1)*bell((y-4.61)/.82))
    elif actor == "Rook":
        # Fit the sloping deltoid beneath the tailored shoulder. Feather
        # towards the clavicle and along the arm without moving the neck.
        cap = smooth(1.38,1.99,abs(x))*smooth(4.44,5.36,y)
        y -= .174*cap
        x *= 1-.048*cap
        # Athletic rib cage, softer transition from obliques to the pelvis.
        trunk = 1-smooth(1.86, 2.22, abs(x))
        x *= 1 + trunk*(.095*bell((y-3.15)/1.21)-.084*bell((y-.06)/1.25))
        z -= trunk*.17*bell((y-2.0)/1.64)*smooth(.3,1.3,z)
        # The open tank exposes the upper pectorals and sternal notch.
        # Sculpt before draping the knit and projecting the necklace.
        u = abs(x)
        front = smooth(.35,.91,z)*smooth(1.42,.84,u)
        ridge = 5.19+.27*math.sin(1.82*u)
        z += front*(.102*bell((u-.61)/.51)*bell((y-4.68)/.41)
                    -.061*bell(u/.135)*bell((y-4.77)/.49)
                    -.046*bell((y-ridge+.14)/.115)*smooth(.14,.39,u)
                    -.052*bell(u/.19)*bell((y-5.22)/.17))
        x *= 1 - .073*jaw + .044*bell((y-7.03)/.17)
        z += .052*bell((y-6.28)/.16)*smooth(.9,1.3,z)
    elif identity == "Male48":
        outer = smooth(.19,.62,abs(x))*smooth(.37,.91,z)
        front = smooth(.75,1.22,z)
        x *= 1 - outer*(.091*jaw+.048*bell((y-6.78)/.19))
        z += front*(.058*bell((y-6.22)/.17)-.046*outer*bell((y-6.84)/.14))
        bridge = bell((y-7.06)/.22)*smooth(1.47,1.61,z)
        z += .067*bridge
        x *= 1-.09*bridge
        y -= .072*front*bell((y-6.16)/.18)
    elif identity == "Male50":
        outer = smooth(.19,.62,abs(x))*smooth(.37,.91,z)
        front = smooth(.75,1.22,z)
        x *= 1 + outer*(.061*jaw+.026*bell((y-7.03)/.18))
        z += front*(.041*bell((y-6.25)/.17)+.038*bell((y-7.47)/.134))
        z -= .034*bell((y-7.02)/.19)*smooth(1.47,1.61,z)
        x *= 1+.08*bell((y-6.93)/.14)*smooth(1.45,1.62,z)
    elif identity == "Male46":
        # Warden has a deep brow and a full chin below flat cheek planes.
        outer = smooth(.19,.62,abs(x))*smooth(.37,.91,z)
        front = smooth(.75,1.22,z)
        x *= 1 + outer*(.051*jaw-.035*bell((y-6.82)/.17))
        z += front*(.062*bell((y-6.22)/.17)+.055*bell((y-7.43)/.094))
        z += .041*bell((y-7.05)/.22)*smooth(1.47,1.61,z)
        y -= .032*front*bell((y-6.16)/.18)
    elif identity == "Male45":
        # Angular jaw, high orbital ridge and a short straight bridge.
        outer = smooth(.23,.59,abs(x))*smooth(.32,.88,z)
        x *= 1 + outer*(.026*jaw-.054*bell((y-6.73)/.21))
        front = smooth(.91,1.31,z)
        z += front*(.046*bell((y-6.27)/.19)+.029*bell((y-7.44)/.11))
        z -= .028*bell((y-7.04)/.21)*smooth(1.47,1.64,z)
    elif identity == "Male44":
        # Long tapered chin, high cheeks, hollow below the zygoma.
        side = smooth(.18,.58,abs(x))*smooth(.32,.92,z)
        x *= 1-side*(.103*bell((y-6.40)/.38)+.042*bell((y-6.79)/.24))
        front = smooth(.69,1.21,z)
        z += front*(.052*bell((y-6.23)/.17)-.046*side*bell((y-6.79)/.19))
        nose = smooth(1.46,1.67,z)*bell((y-7.02)/.23)
        z += .052*nose*bell(x/.115)
        x *= 1-.054*nose
        y -= .087*front*bell((y-6.18)/.21)
    elif identity == "Male43":
        # Lean cheeks and a longer, squared chin below a level brow.
        outer = smooth(.24,.56,abs(x))*smooth(.32,.89,z)
        x *= 1 - outer*(.058*jaw + .054*bell((y-6.94)/.30))
        # Straight bridge, broad alae and a stronger inner brow. Fade
        # before the eyelid and lip margins so their contacts survive.
        nose = bell((y-6.98)/.146)*smooth(1.48,1.64,z)
        x *= 1 + .132*nose
        z += .061*nose*bell(x/.135)
        z += .042*bell((y-7.47)/.092)*bell((abs(x)-.19)/.22)*smooth(1.1,1.4,z)
        z -= .036*outer*bell((y-6.78)/.19)
        z += .056*bell((y-6.24)/.16)*smooth(.9,1.3,z)
        y -= .074*bell((y-6.19)/.19)*smooth(.72,1.19,z)
    elif identity == "Male42":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male41":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male40":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male39":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male38":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male37":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male36":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male35":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male34":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male33":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male32":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male31":
        x *= 1 + .032*jaw + .029*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male30":
        x *= 1 + .086*jaw + .017*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male29":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male28":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male27":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male26":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male24":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male23":
        x *= 1 + .057*jaw + .033*bell((y-6.92)/.17)
        z += .069*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male22":
        x *= 1 + .091*jaw + .041*bell((y-6.92)/.17)
        z += .060*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male21":
        x *= 1 + .071*jaw + .012*shoulder + .023*bell((y-6.92)/.17)
        z += .057*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male19":
        x *= 1 + .044*jaw + .012*shoulder + .028*bell((y-6.92)/.17)
        # Straight bridge, broad alae and a stronger inner brow. Fade
        # before the eyelid and lip margins so their contacts survive.
        nose = bell((y-6.98)/.146)*smooth(1.48,1.64,z)
        x *= 1 + .132*nose
        z += .061*nose*bell(x/.135)
        z += .042*bell((y-7.47)/.092)*bell((abs(x)-.19)/.22)*smooth(1.1,1.4,z)
        z -= .036*outer*bell((y-6.78)/.19)
        z += .056*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male18":
        x *= 1 + .079*jaw + .012*shoulder + .017*bell((y-6.92)/.17)
        z += .052*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male17":
        x *= 1 + .058*jaw + .014*shoulder - .029*bell((y-6.89)/.18)
        z += .064*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male15":
        x *= 1 + .064*jaw + .012*shoulder + .031*bell((y-6.92)/.17)
        z += .041*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male13":
        x *= 1 + .057*jaw + .012*shoulder + .031*bell((y-6.92)/.17)
        z += .047*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male12":
        x *= 1 + .098*jaw + .012*shoulder + .023*bell((y-6.92)/.17)
        z += .058*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male11":
        x *= 1 + .083*jaw + .019*shoulder + .023*bell((y-6.92)/.17)
        z += .052*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male10":
        x *= 1 + .067*jaw + .029*shoulder + .038*bell((y-6.92)/.17)
        z += .041*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male09":
        x *= 1 + .058*jaw + .012*shoulder - .019*bell((y-6.92)/.17)
        z += .046*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male08":
        x *= 1 + .099*jaw + .029*shoulder
        z += .062*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male06":
        x *= 1 + .083*jaw + .012*shoulder + .026*bell((y-6.92)/.17)
        z += .057*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male05":
        x *= 1 + .091*jaw + .012*shoulder + .018*bell((y-6.89)/.18)
        z += .034*bell((y-6.24)/.16)*smooth(.9,1.3,z)
    elif identity == "Male04":
        x *= 1 + .051*jaw + .012*shoulder - .016*bell((y-6.92)/.17)
        z += .061*bell((y-6.22)/.17)*smooth(.9,1.3,z)
    elif identity == "Male03":
        x *= 1 + .058*jaw + .013*shoulder
        z += .047*bell((y-6.24)/.19)*smooth(.9,1.3,z)
    elif identity == "Male02":
        x *= 1 + .071*jaw + .013*shoulder + .024*bell((y-6.92)/.20)
        z += .051*bell((y-6.22)/.23)*smooth(.9,1.3,z)
    elif identity == "Male01":
        x *= 1 + .098*jaw + .027*shoulder - .025*bell((y-6.83)/.18)
        z += .051*bell((y-6.21)/.23)*smooth(.9,1.3,z)
    elif identity == "Male25":
        x *= 1 + .085*jaw - .024*bell((y-6.84)/.23)
        z += .039*bell((y-6.17)/.23)*smooth(.9,1.3,z)
    elif identity == "Male20":
        x *= 1 - .028*jaw + .051*bell((y-6.83)/.18)
        z += .047*bell((y-6.23)/.25)*smooth(.9,1.3,z)
    elif identity == "Male07":
        x *= 1 + .069*jaw - .040*bell((y-6.64)/.27)
        z += .076*bell((y-6.17)/.24)*smooth(.9,1.3,z)
    elif identity == "Male47":
        x *= 1 - .053*jaw + .025*shoulder
        z += .059*bell((y-6.12)/.19)*smooth(.9,1.3,z)
        z += .024*bell((y-7.39)/.14)*smooth(.9,1.3,z)
    elif actor == "Oracle":
        x *= 1 + .046*jaw + .025*shoulder
        z += .047*bell((y-6.30)/.17)*smooth(.9,1.3,z)
    elif actor == "Null":
        x *= 1 - .16*jaw - .095*shoulder - .071*bell((y-6.12)/.37)
        z -= .065*bell((y-7.44)/.13)*smooth(.9,1.3,z)
        z -= .043*bell((y-6.94)/.13)*smooth(1.47,1.62,z)
        if identity == "Female04":
            x *= 1 + .041*jaw + .038*bell((y-6.89)/.18)
            z += .032*bell((y-6.26)/.19)*smooth(.9,1.3,z)
        if identity == "Female14":
            x *= 1 + .051*bell((y-6.89)/.18) - .032*jaw
            z += .059*bell((y-6.21)/.2)*smooth(.9,1.3,z)
        if identity == "Female20":
            x *= 1 + .071*bell((y-6.89)/.18) - .037*jaw
            z += .039*bell((y-6.24)/.19)*smooth(.9,1.3,z)
        if identity == "Female50":
            x *= 1 + .064*bell((y-6.92)/.17) - .068*jaw
            z += .047*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female49":
            x *= 1 + .051*bell((y-6.92)/.17) - .087*jaw
            z += .039*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female48":
            x *= 1 + .079*bell((y-6.92)/.17) - .077*jaw
            z += .044*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female47":
            x *= 1 + .051*bell((y-6.92)/.17) - .019*jaw
            z += .050*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female46":
            x *= 1 + .064*bell((y-6.92)/.17) - .056*jaw
            z += .047*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female45":
            x *= 1 + .057*bell((y-6.92)/.21) - .069*jaw
            z += .038*bell((y-6.24)/.16)*smooth(.9,1.3,z)
        if identity == "Female43":
            x *= 1 + .067*bell((y-6.93)/.20) - .056*jaw
            z += .047*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female42":
            x *= 1 + .057*bell((y-6.92)/.21) - .065*jaw
            z += .039*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female41":
            x *= 1 + .044*bell((y-6.92)/.21) - .052*jaw
            z += .052*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female40":
            x *= 1 + .051*bell((y-6.89)/.18) - .081*jaw
            z += .041*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female38":
            x *= 1 + .060*bell((y-6.93)/.19) - .057*jaw
            z += .041*bell((y-6.24)/.16)*smooth(.9,1.3,z)
        if identity == "Female37":
            x *= 1 + .083*bell((y-6.92)/.17) - .064*jaw
            z += .047*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female36":
            x *= 1 + .072*bell((y-6.92)/.17) - .056*jaw
            z += .049*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female35":
            x *= 1 + .057*bell((y-6.92)/.17) - .072*jaw
            z += .041*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female34":
            x *= 1 + .068*bell((y-6.88)/.22) + .008*jaw
            z += .034*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female33":
            x *= 1 + .057*bell((y-6.86)/.20) - .047*jaw
            z += .041*bell((y-6.22)/.19)*smooth(.9,1.3,z)
        if identity == "Female32":
            x *= 1 + .048*bell((y-6.92)/.22) - .035*jaw
            z += .052*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female31":
            x *= 1 + .051*bell((y-6.92)/.21) - .087*jaw
            z += .034*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female30":
            x *= 1 + .071*bell((y-6.92)/.21) - .073*jaw
            z += .044*bell((y-6.23)/.17)*smooth(.9,1.3,z)
        if identity == "Female28":
            x *= 1 + .057*bell((y-6.86)/.20) - .021*jaw
            z += .041*bell((y-6.22)/.19)*smooth(.9,1.3,z)
        if identity == "Female27":
            x *= 1 + .040*bell((y-6.90)/.18) - .056*jaw
            z += .041*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female26":
            x *= 1 + .051*bell((y-6.86)/.20) + .023*jaw
            z += .040*bell((y-6.20)/.19)*smooth(.9,1.3,z)
        if identity == "Female25":
            x *= 1 + .058*bell((y-6.92)/.18) + .019*jaw
            z += .032*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female24":
            x *= 1 + .058*bell((y-6.89)/.18) - .026*jaw
            z += .034*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female23":
            x *= 1 + .051*bell((y-6.89)/.18) + .037*jaw
            z += .049*bell((y-6.22)/.19)*smooth(.9,1.3,z)
        if identity == "Female22":
            x *= 1 + .058*bell((y-6.89)/.18) - .051*jaw
            z += .041*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female21":
            x *= 1 + .057*bell((y-6.89)/.18) + .033*jaw
            z += .042*bell((y-6.19)/.19)*smooth(.9,1.3,z)
        if identity == "Female19":
            x *= 1 + .069*bell((y-6.89)/.18) - .031*jaw
            z += .041*bell((y-6.24)/.19)*smooth(.9,1.3,z)
        if identity == "Female18":
            x *= 1 + .057*bell((y-6.89)/.18) - .021*jaw
            z += .046*bell((y-6.26)/.2)*smooth(.9,1.3,z)
        if identity == "Female17":
            x *= 1 + .057*bell((y-6.89)/.18) - .036*jaw
            z += .044*bell((y-6.19)/.2)*smooth(.9,1.3,z)
        if identity == "Female16":
            x *= 1 + .058*bell((y-6.90)/.18) - .025*jaw
            z += .041*bell((y-6.21)/.2)*smooth(.9,1.3,z)
        if identity == "Female15":
            x *= 1 + .066*bell((y-6.89)/.18) + .032*jaw
            z += .041*bell((y-6.21)/.2)*smooth(.9,1.3,z)
        if identity == "Female13":
            x *= 1 + .051*bell((y-6.89)/.18) - .043*jaw
            z += .039*bell((y-6.21)/.2)*smooth(.9,1.3,z)
        if identity == "Female12":
            x *= 1 + .061*bell((y-6.92)/.17) - .047*jaw
            z += .035*bell((y-6.19)/.19)*smooth(.9,1.3,z)
        if identity == "Female11":
            x *= 1 + .051*bell((y-6.86)/.20) + .022*jaw
            z += .047*bell((y-6.27)/.19)*smooth(.9,1.3,z)
        if identity == "Female09":
            x *= 1 + .064*bell((y-6.92)/.17) - .042*jaw
            z += .035*bell((y-6.18)/.21)*smooth(.9,1.3,z)
        if identity == "Female05":
            x *= 1 + .057*bell((y-6.92)/.17) - .035*jaw
            z += .044*bell((y-6.17)/.21)*smooth(.9,1.3,z)
        if identity == "Female03":
            x *= 1 + .071*bell((y-6.89)/.18) + .028*jaw
            z += .032*bell((y-6.17)/.21)*smooth(.9,1.3,z)
        if identity == "Female01":
            x *= 1 + .064*bell((y-6.92)/.17) - .021*jaw
            z += .046*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female10":
            x *= 1 - .036*jaw + .041*bell((y-6.92)/.17)
            z += .039*bell((y-6.21)/.2)*smooth(.9,1.3,z)
        if identity == "Female07":
            x *= 1 + .051*bell((y-6.89)/.18)
            z += .041*bell((y-6.23)/.19)*smooth(.9,1.3,z)
        if identity == "Female02":
            x *= 1 - .039*jaw + .054*bell((y-6.92)/.17)
            z += .048*bell((y-6.18)/.21)*smooth(.9,1.3,z)
        if identity == "Female39":
            x *= 1 + .057*jaw + .034*bell((y-6.92)/.18)
            z += .039*bell((y-6.19)/.19)*smooth(.9,1.3,z)
        if identity == "Female44":
            x *= 1 + .058*bell((y-6.83)/.18) - .04*bell((y-6.25)/.25)
            z += .034*bell((y-6.20)/.22)*smooth(.9,1.3,z)
        if identity == "Female29":
            x *= 1 - .029*jaw + .071*bell((y-6.92)/.18)
            z += .047*bell((y-6.16)/.22)*smooth(.9,1.3,z)
        if identity == "Female08":
            x *= 1 + .042*jaw - .035*bell((y-6.02)/.23)
            z += .038*bell((y-6.25)/.17)*smooth(.9,1.3,z)
    # The clavicle arcs into the shoulder and the two sternomastoid
    # tendons narrow towards the hollow above the sternum.
    front = smooth(.18,.67,z)
    clavicle = 5.19 + .27*math.sin(1.82*abs(x))
    tendon = .17+.46*(y-5.22)
    z += front*(.108*bell((y-clavicle)/.14)*smooth(.04,.44,abs(x))*smooth(1.8,1.3,abs(x))
                + .087*bell((abs(x)-tendon)/.12)*bell((y-5.76)/.63)
                - .078*bell(x/.19)*bell((y-5.3)/.23))
    # Leave space for the outsole and padded toe box inside the boot.
    if y < -7.1:
        inset = smooth(-7.1, -7.78, y)
        x += ((2.22 if x > 0 else -2.22) - x) * .24 * inset
        z += (.57-z)*.16*inset
        y += .22*inset
    return (x, y - .29 * smooth(5.42, 6.15, y), z)


verts = [sculpt(*v) for v in verts]
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = identity
bones = rig.data.edit_bones
bones.remove(bones[0])


def bone(name, start, end, parent=None):
    item = bones.new(name)
    item.head, item.tail = position(*start), position(*end)
    if parent:
        item.parent = bones[parent]


bone("Pelvis", (0,0,0), (0,1,0))
bone("Spine", (0,1,0), (0,3.3,0), "Pelvis")
bone("Chest", (0,3.3,0), (0,5.55,0.12), "Spine")
bone("Neck", (0,5.55,0.12), (0,6.52,0.41), "Chest")
bone("Head", (0,6.52,0.41), (0,8.35,0.44), "Neck")
for sign, side in ((-1,"R"),(1,"L")):
    bone("Eye"+side, (sign*.31,6.994,1.245), (sign*.31,6.994,1.39), "Head")
    bone("Arm"+side, (sign*1.9,5.25,.1), (sign*3.13,3.49,.13), "Chest")
    bone("Forearm"+side, (sign*3.13,3.49,.13), (sign*4.31,2.45,1.76), "Arm"+side)
    bone("Thigh"+side, (sign*.84,.64,0), (sign*1.58,-3.69,.32), "Pelvis")
    bone("Shin"+side, (sign*1.58,-3.69,.32), (sign*2.19,-7.45,0), "Thigh"+side)
    bone("Foot"+side, (sign*2.19,-7.45,0), (sign*2.19,-7.88,1.53), "Shin"+side)
bpy.ops.object.mode_set(mode="OBJECT")


def weights(x, y, z):
    side = "R" if x < 0 else "L"
    # Spread the bend over the seat, where a sharp thigh boundary pinches
    # the silhouette in cover. Keep the front crease and pocket anchors.
    seat = smooth(.06, -.92, z)*smooth(2.0, 1.3, abs(x)) if y < .35 else 0.
    if y < .32*seat:
        knee = smooth(-3.3, -4.1, y)
        thigh = smooth(.32*seat, -1.0-.98*seat, y)
        ankle = smooth(-6.83, -7.52, y)
        return {"Pelvis": 1-thigh, "Thigh"+side: thigh-knee,
                "Shin"+side: knee-ankle, "Foot"+side: ankle}
    # The outer hip extends beyond the armpit line. Keep it with the
    # pelvis and spine when the arm swings past the coat hem.
    waist = abs(x) < 2.22 and y < 3.38
    if abs(x) > 1.6 and not waist:
        arm = smooth(1.60, 2.48, abs(x))
        if actor == "Longshot":
            # Blend across the bisecting plane of the bent rest pose.
            # A vertical cut pulls the inside of the forearm up the biceps.
            bend = .59*(abs(x)-3.13)-.69*(y-3.49)+.41*(z-.13)
            elbow = arm*smooth(-.52,.52,bend)*smooth(2.45,2.88,abs(x))
        else:
            elbow = smooth(2.94, 3.43, abs(x))
        return {"Chest": 1-arm, "Arm"+side: arm-elbow, "Forearm"+side: elbow}
    spine = smooth(.35, 1.9, y)
    chest = smooth(2.3, 4.3, y)
    neck = smooth(5.22, 6.0, y) * (1-smooth(.4, 1.33, abs(x)))
    head = smooth(5.93, 6.76, y + max(z-.66,0)*.71)
    return {"Pelvis":1-spine, "Spine":spine-chest, "Chest":chest*(1-neck)*(1-head),
            "Neck":neck*(1-head), "Head":head}


def mesh(name, points, polygons, mat, bind=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata([position(*p) for p in points], [], polygons)
    data.update()
    if mat != skin:
        # Rest coordinates keep the weave fixed while the skeleton moves.
        layer = data.uv_layers.new(name="Grain")
        for loop in data.loops:
            x, y, z = points[loop.vertex_index]
            layer.data[loop.index].uv = (.1*x+.035*z, .1*y)
        if name.startswith("Sole"):
            for polygon in data.polygons:
                if abs(polygon.normal.z) > .6:
                    for i in polygon.loop_indices:
                        x, _, z = points[data.loops[i].vertex_index]
                        layer.data[i].uv = (.1*x, .1*z)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    for poly in data.polygons:
        poly.use_smooth = True
    groups = {}
    for i, point in enumerate(points):
        influences = bind(*point) if callable(bind) else ({bind:1} if bind else weights(*point))
        for label, weight in influences.items():
            if weight <= 0:
                continue
            if label not in groups:
                groups[label] = obj.vertex_groups.new(name=label)
            groups[label].add([i], weight, 'REPLACE')
    obj.parent = rig
    obj.modifiers.new("Skin", "ARMATURE").object = rig
    return obj


def apply(obj, kind, **settings):
    bpy.context.view_layer.objects.active = obj
    mod = obj.modifiers.new(kind, kind)
    for key, value in settings.items():
        setattr(mod, key, value)
    obj.modifiers.move(len(obj.modifiers)-1, 0)
    bpy.ops.object.modifier_apply(modifier=mod.name)


body = mesh(identity+"Body", verts, faces, skin)
apply(body, "SUBSURF", levels=1)
if actor == "Longshot":
    # Sculpt the angle of the mandible after subdivision, before the rig
    # captures its neutral pose. Preserve the throat, lips and ear roots.
    for vertex in body.data.vertices:
        x, depth, h = vertex.co
        u, front = abs(x), -depth
        if not (1.393 < h < 1.49 and front > .057 and u < .085):
            continue
        side = 1 if x > 0 else -1
        face = smooth(.057,.085,front)*smooth(.085,.074,u)
        face *= smooth(1.393,1.406,h)*smooth(1.49,1.47,h)
        angle = bell((h-1.433)/.020)*bell((front-.098)/.041)
        hollow = bell((h-1.464)/.014)*bell((front-.119)/.023)
        vertex.co.x += side*face*smooth(.036,.054,u)*(.0037*angle-.0018*hollow)
        # Broaden the chin pads on either side of the centre. Blend the
        # lower edge into the jaw, clear of the moving lip at 1.448 m.
        chin = face*smooth(.102,.14,front)*smooth(1.436,1.422,h)
        pad = bell((u-.019)/.014)
        vertex.co.z += chin*(.00045*bell(u/.012)-.00195*pad)*smooth(1.423,1.408,h)
        vertex.co.y -= chin*(.0028*pad-.0007*bell(u/.006))*bell((h-1.414)/.014)

if actor in ("Longshot", "Oracle"):
    # Subdivision softens the front of the clavicle. Restore its shallow
    # S curve and the hollow above it before fitting the vest to the skin.
    for vertex in body.data.vertices:
        x, depth, h = vertex.co
        u = abs(x)
        if not (1.29 < h < 1.395 and depth < -.041 and u < .14):
            continue
        crest = 1.333 + .020*math.sin(16*u) - .004*math.sin(41*u)
        falloff = smooth(.041,.078,-depth)*smooth(.14,.079,u)
        falloff *= smooth(1.29,1.31,h)*smooth(1.395,1.38,h)
        bone = .0056*bell((h-crest)/.009) - .0033*bell((h-crest-.015)/.012)
        sternum = .0038*bell((u-.021-.46*(h-1.339))/.009)*bell((h-1.362)/.029)
        chest = .0034*bell((h-1.313)/.019)*bell((u-.069)/.041)
        if actor == "Oracle":
            # Keep the shallow scoop of the crew neck clear below the ridge.
            chest *= smooth(1.315,1.335,h)
        vertex.co.y -= falloff*(bone*smooth(.005,.021,u) + sternum + chest)

if actor == "Oracle":
    # Carry the front tendon around the side towards the mastoid.
    # Work in rest space after subdivision so the head turn and the
    # clay pass share the same relief. Stop below the ear and jaw.
    for vertex in body.data.vertices:
        x, depth, h = vertex.co
        if not (1.354 < h < 1.455 and abs(x) > .027):
            continue
        along = (h-1.354)/.101
        offset = -depth-(.083-.062*along)
        weight = smooth(.027,.047,abs(x))*smooth(.096,.071,abs(x))
        weight *= smooth(0.,.29,along)*smooth(1.,.72,along)
        ridge = .0037*bell(offset/.013)-.0018*bell((offset+.019)/.014)
        vertex.co.x += math.copysign(1.,x)*weight*ridge

# The shared base mesh leaves just under a millimetre between the
# lips. Roll the lower margin up to meet the upper lip at rest. Keep
# the original coordinates for the portrait and speech landmarks.
lip_seal = {}
for v in body.data.vertices:
    x, z, y = v.co*10
    y -= 8.1676
    if abs(x) < .265 and 6.24 < y < 6.322 and -z > 1.365:
        # The seam curves back into the cheeks. Follow it past the
        # incisors, preserving the existing contact at the centre.
        height = .00105 + .00019*smooth(.025,.105,abs(x))
        lift = height*smooth(.265,.194,abs(x))*smooth(6.24,6.311,y)*smooth(1.365,1.425,-z)
        lip_seal[v.index] = lift
        v.co.z += lift
uv = body.data.uv_layers.new()
coverage = body.data.uv_layers.new(name="SkinMask")
uv = body.data.uv_layers[0]
body.shape_key_add(name="Basis")
blink = body.shape_key_add(name="Blink")
brow = body.shape_key_add(name="Concern")
round_lips = body.shape_key_add(name="Round")
speak = body.shape_key_add(name="Speak")
question = body.shape_key_add(name="Question")
focus = body.shape_key_add(name="Focus")
spread = body.shape_key_add(name="Spread")
if actor == "Longshot":
    press = body.shape_key_add(name="Press")
    labial = body.shape_key_add(name="Labial")
    rounded_open = body.shape_key_add(name="RoundedOpen")
coords = []
for i, v in enumerate(body.data.vertices):
    x, z, y = v.co * 10
    z = -z
    y -= 8.1676
    u = .5 + x * .406
    if i in lip_seal:
        y -= lip_seal[i]*10
        speak.data[i].co.z -= lip_seal[i]
    y += .29
    t = np.interp(y,[5.99,6.28,6.604,6.89,7.284,7.78,8.49],[.0,.14,.29,.403,.573,.789,1])
    if actor == "Rook":
        u = .512 + x * .49
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.077,.242,.371,.60,.857,1])
    elif identity == "Male48":
        u = .507 + x*.327
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.206,.253,.363,.432,.591,.776,.950])
    elif identity == "Male50":
        u = .505 + x*.351
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.189,.246,.363,.442,.606,.791,.950])
    elif identity == "Male46":
        u = .509 + x*.35
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.177,.235,.360,.433,.601,.789,.950])
    elif identity == "Male45":
        u = .502 + x*.335
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.251,.302,.402,.471,.627,.798,.950])
    elif identity == "Male44":
        u = .503 + x*.327
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.221,.275,.387,.469,.632,.805,.951])
    elif identity == "Male43":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.279,.309,.439,.542,.632,.805,.951])
    elif identity == "Male42":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.261,.287,.420,.520,.617,.786,.951])
    elif identity == "Male41":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.280,.304,.437,.542,.627,.783,.950])
    elif identity == "Male40":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.280,.306,.425,.540,.633,.776,.952])
    elif identity == "Male39":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.261,.286,.418,.511,.615,.785,.952])
    elif identity == "Male38":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.313,.345,.455,.561,.638,.798,.950])
    elif identity == "Male37":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.280,.309,.431,.531,.617,.786,.953])
    elif identity == "Male36":
        u = .504 + x*.349
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.306,.331,.442,.545,.633,.788,.953])
    elif identity == "Male35":
        u = .504 + x*.348
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.306,.332,.446,.542,.632,.779,.953])
    elif identity == "Male34":
        u = .503 + x*.337
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.313,.336,.465,.563,.642,.779,.953])
    elif identity == "Male33":
        u = .504 + x*.361
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.309,.338,.454,.567,.653,.806,.954])
    elif identity == "Male32":
        u = .504 + x*.343
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.299,.326,.451,.560,.641,.802,.953])
    elif identity == "Male31":
        u = .505 + x*.342
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.259,.286,.405,.502,.603,.776,.950])
    elif identity == "Male30":
        u = .502 + x*.362
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.242,.265,.404,.506,.612,.781,.951])
    elif identity == "Male29":
        u = .503 + x*.354
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.224,.246,.385,.491,.596,.795,.951])
    elif identity == "Male28":
        u = .503 + x*.354
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.257,.283,.418,.522,.619,.797,.950])
    elif identity == "Male27":
        u = .503 + x*.354
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.313,.345,.455,.561,.638,.798,.950])
    elif identity == "Male26":
        u = .502 + x*.334
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.244,.267,.397,.506,.612,.788,.951])
    elif identity == "Male24":
        u = .506 + x*.335
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.263,.290,.418,.526,.624,.811,.963])
    elif identity == "Male23":
        u = .503 + x*.352
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.215,.238,.355,.475,.583,.775,.950])
    elif identity == "Male22":
        u = .516 + x*.337
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.221,.240,.374,.454,.590,.783,.946])
    elif identity == "Male21":
        u = .502 + x*.374
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.215,.230,.346,.464,.579,.759,.946])
    elif identity == "Male19":
        u = .502 + x*.357
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.222,.247,.362,.486,.591,.788,.946])
    elif identity == "Male18":
        u = .502 + x*.352
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.230,.248,.373,.497,.601,.791,.945])
    elif identity == "Male17":
        u = .502 + x*.341
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.220,.233,.372,.482,.588,.771,.946])
    elif identity == "Male15":
        u = .502 + x*.338
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.222,.242,.356,.477,.586,.779,.946])
    elif identity == "Male13":
        u = .502 + x*.357
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.230,.248,.379,.500,.600,.792,.946])
    elif identity == "Male12":
        u = .502 + x*.373
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.206,.225,.338,.481,.581,.779,.946])
    elif identity == "Male11":
        u = .502 + x*.357
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.215,.229,.338,.458,.578,.752,.946])
    elif identity == "Male10":
        u = .502 + x*.352
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.222,.242,.350,.480,.589,.770,.946])
    elif identity == "Male09":
        u = .502 + x*.364
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.220,.233,.357,.482,.584,.789,.947])
    elif identity == "Male08":
        u = .502 + x*.357
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.199,.214,.350,.469,.580,.781,.946])
    elif identity == "Male06":
        u = .502 + x*.376
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.196,.212,.337,.472,.578,.782,.947])
    elif identity == "Male05":
        u = .502 + x*.328
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.251,.270,.381,.489,.588,.798,.946])
    elif identity == "Male04":
        u = .502 + x*.338
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.240,.250,.395,.511,.605,.805,.946])
    elif identity == "Male03":
        u = .502 + x*.356
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.222,.235,.369,.510,.603,.804,.946])
    elif identity == "Male02":
        u = .502 + x*.371
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.215,.229,.368,.495,.595,.799,.948])
    elif identity == "Male01":
        u = .502 + x*.381
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.166,.177,.310,.444,.552,.744,.948])
    elif identity == "Male25":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.235,.388,.63,.91,1])
    elif identity == "Male20":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.239,.39,.631,.91,1])
    elif identity == "Male07":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.236,.387,.625,.91,1])
    elif identity == "Male47":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.256,.396,.628,.91,1])
    elif actor == "Oracle":
        u = .5 + x*.505
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.087,.273,.412,.638,.916,1])
    elif identity == "Female04":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.068,.207,.35,.582,.864,1])
    elif identity == "Female14":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.068,.207,.35,.613,.90,1])
    elif identity == "Female20":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female50":
        u = .502 + x*.338
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.230,.252,.366,.472,.583,.782,.947])
    elif identity == "Female49":
        u = .502 + x*.376
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.251,.270,.366,.481,.597,.796,.947])
    elif identity == "Female48":
        u = .502 + x*.365
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.226,.245,.342,.466,.578,.791,.947])
    elif identity == "Female47":
        u = .502 + x*.352
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.215,.232,.349,.458,.574,.773,.947])
    elif identity == "Female46":
        u = .512 + x*.373
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.225,.241,.374,.504,.607,.799,.948])
    elif identity == "Female45":
        u = .502 + x*.408
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.191,.206,.332,.493,.590,.810,.947])
    elif identity == "Female43":
        u = .518 + x*.378
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.220,.236,.357,.471,.591,.788,.947])
    elif identity == "Female42":
        u = .502 + x*.398
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.166,.177,.303,.431,.553,.763,.942])
    elif identity == "Female41":
        u = .502 + x*.389
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.207,.228,.329,.449,.569,.781,.946])
    elif identity == "Female40":
        u = .502 + x*.376
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.206,.222,.329,.453,.570,.783,.946])
    elif identity == "Female38":
        u = .502 + x*.365
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.236,.249,.353,.474,.579,.787,.950])
    elif identity == "Female37":
        u = .502 + x*.363
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.251,.273,.369,.477,.595,.791,.945])
    elif identity == "Female36":
        u = .502 + x*.333
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.292,.310,.402,.506,.604,.795,.951])
    elif identity == "Female35":
        u = .502 + x*.375
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.234,.252,.346,.457,.58,.777,.942])
    elif identity == "Female34":
        u = .502 + x*.319
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.278,.300,.401,.499,.610,.821,.94])
    elif identity == "Female33":
        u = .502 + x*.414
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.09,.152,.30,.422,.573,.798,.950])
    elif identity == "Female32":
        u = .502 + x*.455
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.052,.107,.266,.401,.567,.787,.942])
    elif identity == "Female31":
        u = .5 + x*.43
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.09,.153,.306,.435,.577,.805,.96])
    elif identity == "Female30":
        u = .5 + x*.45
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[.06,.107,.261,.394,.55,.758,.91])
    elif identity == "Female28":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.071,.213,.366,.612,.90,1])
    elif identity == "Female27":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.071,.213,.366,.612,.90,1])
    elif identity == "Female26":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.071,.213,.366,.612,.90,1])
    elif identity == "Female25":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.071,.213,.366,.612,.90,1])
    elif identity == "Female24":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.071,.213,.366,.612,.90,1])
    elif identity == "Female23":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female22":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female21":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female19":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female18":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female17":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female16":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.221,.371,.613,.90,1])
    elif identity == "Female15":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female13":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female12":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.070,.217,.368,.613,.90,1])
    elif identity == "Female11":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female09":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.22,.37,.599,.882,1])
    elif identity == "Female05":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female03":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female01":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female10":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female07":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.068,.207,.35,.585,.864,1])
    elif identity == "Female02":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female39":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.237,.385,.625,.91,1])
    elif identity == "Female44":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.068,.207,.35,.582,.864,1])
    elif identity == "Female29":
        u = .5 + x*.53
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.075,.239,.382,.619,.91,1])
    elif identity == "Female08":
        u = .5 + x*.544
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.067,.232,.365,.617,.916,1])
    elif actor == "Null":
        u = .514 + x*.522
        t = np.interp(y,[6.06,6.28,6.604,6.89,7.284,7.78,8.49],[0,.06,.22,.355,.596,.91,1])
    coords.append((u,t))
    # Let the chin follow the lower lip. Feather the jaw rotation into
    # the cheeks and throat while the upper teeth stay on the skull.
    jaw = smooth(.52,1.42,z)*smooth(5.78,6.18,y)*smooth(6.586,6.407,y)
    jaw *= smooth(.78,.32,abs(x))
    speak.data[i].co.z -= .0062 * jaw
    speak.data[i].co.y += .0028 * jaw
    if z < 1.24 or y < 6.13:
        continue
    dx = abs(x)-.31
    # Move the eyelid margins over the globe, preserving the brow.
    # The upper lid travels further and closes below the iris centre.
    dy = y-7.284
    # The lid tapers towards the tear duct. The inner edge of the
    # eyebrow is closer to the eye there than it is at the centre.
    inner = smooth(-.015,-.125,dx)
    span = (.086-.045*inner) if dy > 0 else .094
    margin = (.046-.032*inner) if dy > 0 else .044
    lid = smooth(.152,.105,abs(dx))*smooth(span,margin,abs(dy))
    closure = -.016+.012*(dx/.15)**2
    blink.data[i].co.z += (closure-dy)*.103*lid
    blink.data[i].co.y -= .0017*lid
    brow.data[i].co.z += .004 * bell((y-7.46)/.115) * bell((abs(x)-.17)/.23)
    mouth = bell(x/.231) * bell((y-6.57)/.25)
    speak.data[i].co.z -= .0091 * mouth * smooth(6.616,6.604,y) * (1-jaw)
    speak.data[i].co.z += .0013 * mouth * smooth(6.60,6.642,y)
    round_lips.data[i].co.x -= .034 * x * mouth
    round_lips.data[i].co.y -= .004 * mouth
    # Lift one outer arch without pulling the lid.
    front = smooth(1.24,1.35,z)
    arch = bell((x-.321)/.275)*bell((y-7.456)/.166)*smooth(7.34,7.42,y)*front
    question.data[i].co.z += .0057*arch
    question.data[i].co.x += .0013*arch
    # Draw the inner brows in and raise the cheek under the lower lid.
    pinch = bell((abs(x)-.163)/.153)*bell((y-7.46)/.108)*smooth(7.35,7.41,y)*front
    cheek = bell((abs(x)-.349)/.204)*bell((y-7.107)/.122)*smooth(7.26,7.20,y)*front
    focus.data[i].co.x -= math.copysign(.0023*pinch*smooth(0,.085,abs(x)),x)
    focus.data[i].co.z += .0028*cheek-.0034*pinch
    focus.data[i].co.y -= .0016*cheek
    # Spread the corners for front vowels and gather them for rounded ones.
    corner = bell((abs(x)-.204)/.117)*bell((y-6.60)/.131)*front*smooth(.018,.11,abs(x))
    spread.data[i].co.x += math.copysign(.0036*corner,x)
    spread.data[i].co.z += .0019*corner
    round_lips.data[i].co.x -= math.copysign(.0032*corner,x)
    round_lips.data[i].co.y -= .0021*corner
    if actor == "Longshot":
        # Roll the lower lip in against the upper teeth for the V in
        # "ouvert". The jaw and upper lip stay independently animated.
        lower = (front*bell(x/.176)*bell((y-6.57)/.066)
                 *smooth(6.615,6.604,y))
        labial.data[i].co.y += .0028*lower
        labial.data[i].co.z += .00155*lower
        # Compress the entire vermilion evenly. A second pull just on
        # the corners folds the inner edge back across itself.
        gather = front*bell((y-6.60)/.19)*smooth(.43,.19,abs(x))
        round_lips.data[i].co.x = v.co.x*(1-.36*gather)
        round_lips.data[i].co.y = v.co.y-.0046*gather
        # Correct the open jaw only while the lips are rounded. Keep
        # the corners close together and let the middle open vertically.
        centre = bell(x/.12)
        margin = front*bell((y-6.605)/.084)
        lift = smooth(6.616,6.604,y)
        # Fade before the cheek. Extending the compression past the
        # lip corners creates a crease across the beard.
        corners = smooth(.075,.154,abs(x))*smooth(.252,.151,abs(x))
        aperture = .0032*centre - .0041*corners
        rounded_open.data[i].co.z += margin*aperture*(.35-lift)
        # Tighten one corner after the last word. Leave the lip seam
        # intact while drawing the lower cheek back against the jaw.
        side = smooth(-.06,.16,x)
        press.data[i].co.x += .0027*corner*side
        press.data[i].co.z -= .0021*corner*(.4+.6*side)
        press.data[i].co.y += .0023*front*bell((x-.27)/.16)*bell((y-6.64)/.16)
# Pack a stable rest-space skin coordinate and soft neck occlusion in
# vertex colours. Hair and animated mouth keep their own portrait UVs.
anatomy = body.data.color_attributes.new(name="SkinDetail",type="FLOAT_COLOR",domain="POINT")
body.data.color_attributes.active_color = anatomy
head_tree = BVHTree.FromPolygons([v.co for v in body.data.vertices],
                                 [p.vertices[:] for p in body.data.polygons])
def skin_visibility(vertex, reach=.023, samples=32):
    # Short rays retain the concha and helix shadows without baking in
    # the collar or hair, which can move relative to the head.
    n = vertex.normal
    tangent = n.orthogonal().normalized()
    cross = n.cross(tangent)
    occlusion = 0.
    for j in range(samples):
        h = math.sqrt((j+.5)/samples)
        r = math.sqrt(1-h*h)
        ray = n*h + r*(tangent*math.cos(j*2.4)+cross*math.sin(j*2.4))
        d = head_tree.ray_cast(vertex.co+n*.00025,ray,reach)[3]
        if d is not None:
            occlusion += (1-d/reach)**.55
    return max(.34,1.-1.6*occlusion/samples)


for i, v in enumerate(body.data.vertices):
    x, z, y = v.co*10
    y -= 8.1676
    notch = bell(x/.22)*bell((y-5.24)/.28)
    neck_shadow = bell((y-5.99)/.46)*smooth(.35,.8,-z)
    falloff = .25*bell((abs(x)-1.12)/.51)*bell((y-5.0)/.71)
    value = 1-.22*notch-.39*neck_shadow-falloff
    side_skin = smooth(.44,.67,abs(x))*smooth(6.09,6.43,y)*smooth(7.84,7.44,y)
    if side_skin > 0:
        value *= 1-side_skin*(1-skin_visibility(v))
    if actor in ("Rook", "Oracle") and 4.9 < y < 5.96:
        # Catch the hollow above the clavicles and the underside of
        # the jaw. Fade before the moving chin and the portrait border.
        blend = smooth(4.9,5.25,y)*smooth(5.96,5.72,y)*smooth(.18,.58,-z)
        if blend > 0:
            value *= 1-blend*(1-skin_visibility(v,.078,96))
    if actor == "Rook":
        # Contact under the turned lapels and the ribbed neckline. Keep
        # the central ridge clear of the shadow cast by the two facings.
        u = abs(x)
        edge = .86+.29*smooth(4.91,5.62,y)
        collar = smooth(edge-.34,edge+.09,u)*smooth(5.85,5.33,y)
        shirt = bell((y-4.41-.51*u*u)/.104)
        hollow = bell((y-5.04-.27*math.sin(1.82*u))/.112)*smooth(.11,.38,u)
        value *= 1-smooth(.22,.71,-z)*smooth(4.08,4.36,y)*(
            .44*collar+.31*shirt+.17*hollow+.15*bell(x/.115)*bell((y-4.79)/.45))
    if actor == "Longshot":
        pec = bell((abs(x)-.79)/.63)*bell((y-4.52)/.51)
        # Soft contact at the harness edge follows the undeformed arm,
        # fading before the biceps. Leave the outer cap exposed.
        along = .57*(abs(x)-1.9)-.82*(y-5.25)
        across = .82*(abs(x)-1.9)+.57*(y-5.25)
        binding = bell((along+.21+.10*across)/.285)
        fold = bell((along-.64-.25*across)/.155)*smooth(.28,.65,-z)
        value *= 1-smooth(1.58,1.94,abs(x))*(.32*binding+.105*fold)
        value += (.19*pec-.12*bell(x/.1)*bell((y-4.65)/.63)
                  -.24*bell((abs(x)-1.81)/.33)*bell((y-4.44)/.55)
                  -.18*bell((y-5.10-.26*math.sin(1.82*abs(x)))/.097)
                  * smooth(.08,.38,abs(x))*smooth(1.7,.95,abs(x)))
    anatomy.data[i].color = (.5+.18*x, .20+.19*(y-4.3), value, 1)
for loop in body.data.loops:
    uv.data[loop.index].uv = coords[loop.vertex_index]
    x, z, y = body.data.vertices[loop.vertex_index].co * 10
    if actor == "Longshot" and x < -1.42:
        # Project the ink around the right deltoid in rest space. The
        # primary UV's negative x excludes this region from the portrait.
        dy = y-8.1676-5.25
        along = .57*(-x-1.9)-.82*dy
        across = .82*(-x-1.9)+.57*dy
        u = .5-.69*(across-.22)+.27*(-z-.50)
        v = (along+.36)/1.68
        coverage.data[loop.index].uv = (u,1-v)
        uv.data[loop.index].uv = (coords[loop.vertex_index][0],-z)
    else:
        # glTF flips V. Retain the rest depth for projecting side skin
        # without stretching its grain across the ears when the head turns.
        coverage.data[loop.index].uv = (smooth(.79,1.15,-z), .5+.18*z)
node = skin.node_tree.nodes.new('ShaderNodeTexImage')
node.image = bpy.data.images.load(str(output/f"{identity.lower()}_face.png"))
node.image.pack()
skin.node_tree.links.new(node.outputs["Color"], skin.node_tree.nodes["Principled BSDF"].inputs["Base Color"])


def grid(name, rows, mat, bind=None, closed=False):
    width = len(rows[0])
    quads = []
    for r in range(len(rows)-1):
        for c in range(width if closed else width-1):
            a = r*width+c
            b = r*width+(c+1)%width
            quads.append((a,b,b+width,a+width))
    return mesh(name, [p for row in rows for p in row], quads, mat, bind)


def sphere(name, center, radii, mat, bind):
    x,y,z = center
    a,b,c = radii
    return grid(name, [[(x+a*math.cos(t)*math.sin(u), y+b*math.sin(t), z+c*math.cos(t)*math.cos(u))
                        for u in np.arange(48)*math.tau/48] for t in np.linspace(-1.57,1.57,27)], mat, bind, True)


for sign, side in ((-1,"R"),(1,"L")):
    for label, depth, width, thick, mat in [('Globe',1.245,.151,.146,eye),('Iris',1.380,.068,.014,iris),('Pupil',1.393,.028,.003,black)]:
        part = sphere(label+side,(sign*.31,6.994,depth),(width,width,thick),mat,"Eye"+side)
        # Shared iris-plane coordinates keep the pupil and limbal ring
        # concentric as the eye joint rotates. glTF flips V on export.
        layer = part.data.uv_layers[0]
        for loop in part.data.loops:
            x, _, y = part.data.vertices[loop.vertex_index].co*10
            layer.data[loop.index].uv = (.5+(x-sign*.31)/.136, .5+(y-8.1676-6.994)/.136)

# A recessed curve occludes the far side of the open mouth.
mouth_span = .295
curvature = {"Null":1.89, "Rook":1.31, "Oracle":.88, "Longshot":1.04}[actor]
cavity = grid("Mouth", [[(x, y+.21*x*x, 1.469-curvature*x*x)
                for x in np.linspace(-mouth_span,mouth_span,42)] for y in np.linspace(6.188,6.382,18)],
     material("Oral shadow",(.028,.005,.009)), "Head")
# A faint warm bounce below the teeth fades into the corners.
shade = cavity.data.color_attributes.new(name="Depth",type="FLOAT_COLOR",domain="POINT")
cavity.data.color_attributes.active_color = shade
for i, vertex in enumerate(cavity.data.vertices):
    x, _, y = vertex.co*10
    bounce = bell(x/.161)*bell((y-8.1676-6.247)/.034)
    shade.data[i].color = (.083+.17*bounce,.026+.064*bounce,.042+.066*bounce,1)
# Separate, rounded upper teeth recede into shadow towards the commissures.
for i, x in enumerate((.036,-.036,.102,-.102,.157,-.157)):
    width = (.036,.030,.025)[i//2]
    ivory = material("Ivory",tuple(c * (1-.35*(i//2)) for c in (.157,.118,.101)))
    tooth = grid("Incisors", [[(x+width*u,6.293+.046*t+.005*u**4+.24*x*x,
                      1.502-(1.85 if actor=="Null" else 1.26)*(x+width*u)**2-.006*u**4-.007*(1-t)**3)
                      for u in np.linspace(-1,1,11)] for t in np.linspace(0,1,6)],ivory,"Head")
    if actor in ("Rook", "Oracle", "Longshot", "Null"):
        # Side light cannot reach the back of the dental arch. Bake
        # indirect light along the crown, with a warmer gum shadow.
        enamel = tooth.data.color_attributes.new(name="Depth",type="FLOAT_COLOR",domain="POINT")
        tooth.data.color_attributes.active_color = enamel
        for vertex in tooth.data.vertices:
            row, col = divmod(vertex.index, 11)
            shade = (1-.32*(i//2))*(1-.23*abs(col/5-1)**3)
            shade *= 1-.64*smooth(.28,1,row/5)
            enamel.data[vertex.index].color = (.49*shade,.418*shade,.39*shade,1)

# Fit separate cloth shells to the body, preserving the underlying joint weights.
def shell(name, condition, mat, thickness):
    def covered(x, y, z):
        # End the lining inside the boot shaft, above the ankle bend.
        if name == "Trousers" and y < -6.73:
            return False
        if name == "Undersuit" and y < -.32:
            return False
        if name in ("Jacket", "Undersuit") and abs(x) > 3.4 and z > 1.53:
            return False
        return condition(x, y, z)
    selected = [f for f in faces if all(covered(*verts[i]) for i in f)]
    ids = sorted({i for face in selected for i in face})
    mapping = {old:new for new,old in enumerate(ids)}
    obj = mesh(name, [verts[i] for i in ids], [[mapping[i] for i in f] for f in selected],
               drill if name == "Trousers" else mat)
    if name in ("Jacket", "Trousers"):
        # Model compression folds on the garment before adding the lining.
        apply(obj, "SUBSURF", levels=1)
        obj.data.update()
        shifts = []
        for v in obj.data.vertices:
            x, z, y = v.co*10
            y -= 8.1676
            if name == "Jacket":
                stress = bell((abs(x)-3.14)/.68)
                q = 10*(abs(x)-.53*y-.23*z)+1.68*math.sin(5*z+2*y)
                ease = smooth(1.75,2.4,abs(x))*(.008+.036*stress)
            else:
                stress = bell((y+3.83)/.71)+.64*bell((y+1.45)/.72)
                # Folds fan from the back of the knee and taper up the thigh.
                q = 13*y+5*abs(x)+3.6*z+1.52*math.sin(3*y+4*abs(x))+.45*x
                ease = smooth(-6,-4.8,y)*smooth(.6,-.6,y)*(.017+.078*stress)
                # The stitched pad stretches the front smooth. Blender's
                # depth axis is negative toward the front of the leg.
                ease *= 1-.93*smooth(.06,.61,-z)*bell(((y+3.86)/1.07)**2)
            shifts.append(v.normal.copy()*.1*ease*(1+.6*math.sin(q)+.21*math.cos(1.9*q)))
        for v, shift in zip(obj.data.vertices, shifts):
            v.co += shift
        obj.data.update()
    apply(obj, "SOLIDIFY", thickness=thickness, offset=1.0)
    if name not in ("Trousers","Jacket"):
        apply(obj, "SUBSURF", levels=1)
    if name == "Trousers":
        trouser_grain(obj)
        reinforce(obj,grid,tube,apply,material,position,actor,facing,braid)
    return obj


def tube(name, path, width, mat, bind="Chest", taper=False, *, sides=8):
    rings = []
    if actor == "Null" and name == "Lock":
        sides = 5 if width < .009 else 6
    for i, point in enumerate(path):
        tangent = (Vector(path[min(i+1,len(path)-1)]) - Vector(path[max(i-1,0)])).normalized()
        normal = tangent.cross(Vector((0,0,1))).normalized()
        cross = tangent.cross(normal)
        radius = width * (max(.02,math.sin(math.pi*i/(len(path)-1)))**.52 if taper else 1)
        rings.append([tuple(Vector(point)+radius*(math.cos(a)*normal+math.sin(a)*cross))
                      for a in np.arange(sides)*math.tau/sides])
    strand = grid(name,rings,mat,bind,True)
    if name == "Lock":
        strand["ring_size"] = sides
        # Longitude and distance from the root follow each curved lock.
        layer = strand.data.uv_layers[0]
        for loop in strand.data.loops:
            row, col = divmod(loop.vertex_index, sides)
            layer.data[loop.index].uv = (col / sides, row / (len(path)-1))
    return strand



def outsole(sign, side, mat):
    # Split chevrons, a recessed arch and a separate heel strike. The bevel
    # and road surface share the same ground plane as the original boot.
    points, faces = [], []
    for z, width in [(-.45,.41),(-.21,.52),(.03,.54),(.55,.54),(.79,.54),
                     (1.03,.54),(1.27,.52),(1.51,.49),(1.75,.39)]:
        pitch = -.24 if z < .3 else .24
        for half in (-1, 1):
            start = len(points)
            for y, inset in [(-8.09,0),(-8.145,.009),(-8.16,.024)]:
                left, right = sorted((half*(.035+inset), half*(width-inset)))
                for x, dz in [(left,-.09+inset),(right,-.09+inset),
                              (right,.09-inset),(left,.09-inset)]:
                    points.append((sign*2.23+x, y, z+dz+pitch*(abs(x)-.27)))
            for ring in (start, start+4):
                for j in range(4):
                    a, b = ring+j, ring+(j+1)%4
                    faces.append((a,b,b+4,a+4))
            faces.append(tuple(range(start+8,start+12)))
    tread = mesh("Sole tread"+side, points, faces, mat, "Foot"+side)
    for polygon in tread.data.polygons:
        polygon.use_smooth = False


def toe_cap(side, rings, toe):
    # Follow the same cross-sections as the vamp, with a folded return
    # along the top edge. The cap stops before the ankle blend.
    reach, height, bevel = {"Oracle": (8,.98,.046), "Null": (5,.30,.022),
                            "Longshot": (7,.51,.032), "Rook": (6,.74,.025)}[actor]
    def row(level, offset):
        points = []
        for i in range(-reach,reach+1):
            t = math.tau*i/32
            k = min(2,int(level))
            p = Vector(rings[k][i]).lerp(Vector(rings[k+1][i]),level-k)
            lip = offset*(1-.84*(abs(i)/reach)**6)
            p.x += lip*math.sin(t)
            p.z += lip*math.cos(t)
            p.y += lip*max(0,level-1)*.52
            points.append(tuple(p))
        return points
    top = 2+height
    rows = [row(level,offset) for level,offset in
            [(0,-.01),(.12,bevel), (1,bevel), (2,bevel),
             (top-.09,bevel), (top,.67*bevel), (top,-.012)]]
    cap = grid("Boot cap"+side,rows,toe,"Foot"+side)
    apply(cap,"SOLIDIFY",thickness=.0025,offset=-1)
    tube("Vamp welt"+side,row(top-.16,bevel+.005),.014,
         braid if actor in ("Rook","Oracle") else leather,"Foot"+side)


def boots():
    rubber = material("Vulcanised sole", (.009,.012,.017), .84)
    toe = material("Burnished toe", {"Oracle":(.032,.035,.026), "Rook":(.016,.039,.037),
                                    "Longshot":(.04,.023,.036), "Null":(.019,.028,.044)}[actor])
    for sign, side in ((-1,"R"),(1,"L")):
        def loft(name, sections, mat):
            rows = []
            for y, x, z, width, depth in sections:
                ring = []
                for t in np.arange(32)*math.tau/32:
                    u, v = math.sin(t), math.cos(t)
                    power = .62
                    if name == "Boot" and v > 0 and y < -7.4:
                        power = {"Oracle":.43, "Longshot":.64, "Null":.95, "Rook":.77}[actor]
                    ring.append((sign*x + width*math.copysign(abs(u)**power,u), y,
                                 z + depth*math.copysign(abs(v)**.62,v)))
                rows.append(ring)
            grid(name+side, rows, mat, None, True)
            if name == "Boot":
                toe_cap(side,rows,toe)
                heel_counter(actor,side,rows,grid,tube,apply,toe,leather)

        outsole(sign, side, rubber)
        loft("Sole", [(-8.11,2.23,.7,.001,.001),(-8.11,2.23,.7,.57,1.34),
                      (-8.08,2.23,.7,.61,1.38),(-8.00,2.23,.7,.61,1.38),
                      (-7.97,2.23,.7,.58,1.35)], rubber)
        loft("Boot", [(-8.00,2.23,.7,.58,1.34),(-7.76,2.23,.7,.58,1.33),
                      (-7.62,2.23,.68,.56,1.28),(-7.47,2.23,.39,.55,1.01),
                      (-7.14,2.21,.06,.49,.63),(-6.87,2.16,.0,.48,.56),
                      (-5.85,1.98,-.04,.59,.65),(-5.78,1.98,-.04,.48,.53)], leather)
        boot_shaft(actor,sign,side,grid,tube,apply,facing,braid,leather)
        if actor != "Rook":
            boot_front(actor,sign,side,grid,tube,apply,facing,braid,leather)


def glove_pose(obj):
    # A continuous bend through the knuckles, evaluated from the same
    # rest space on both the skin and its outer glove.
    if not obj.data.shape_keys:
        obj.shape_key_add(name="Basis")
    curl = obj.shape_key_add(name="Curl")
    relaxed = {s: obj.shape_key_add(name="Relax"+s) for s in ("L","R")}
    wrist = Vector((-4.12,2.60,1.56))
    axis = Vector((-.45,-.58,.68)).normalized()
    inward = Vector((.66665,-.72417,-.17651)).normalized()
    across = axis.cross(inward)
    if obj.name == "Gloves":
        # A second chart follows each hand from wrist to fingertips.
        # Split the angular seam on the palm, away from the back insert.
        chart = obj.data.uv_layers.new(name="Glove cut")
        coords = []
        for vertex in obj.data.vertices:
            x,z,y = vertex.co*10
            p = Vector((-abs(x),y-8.1676,-z))-wrist
            h,d,w = p.dot(axis),p.dot(inward),p.dot(across)
            angle = math.atan2(w,-d)
            coords.append((angle,h))
            edge = max(abs(angle-.08)/.98,abs(h-.59)/.34)
            loft = .036*smooth(1.13,.77,edge)
            loft *= 1-.39*bell((h-.69-.06*w)/.055)
            offset = position(*(-inward*loft))-position(0,0,0)
            if x > 0:
                offset.x *= -1
            vertex.co += offset
            for key in obj.data.shape_keys.key_blocks:
                key.data[vertex.index].co = vertex.co
        for face in obj.data.polygons:
            angles = [coords[i][0] for i in face.vertices]
            split = max(angles)-min(angles)>math.pi
            for i in face.loop_indices:
                angle,h = coords[obj.data.loops[i].vertex_index]
                if split and angle<0:
                    angle += math.tau
                chart.data[i].uv = (.03*angle,.1*h)
        obj.data.update()
    for vertex, key in zip(obj.data.vertices,curl.data):
        x,z,y = vertex.co*10
        if abs(x) < 3.55 or -z < 1.31:
            continue
        p = Vector((-abs(x),y-8.1676,-z))-wrist
        h, d, w = p.dot(axis), p.dot(inward), p.dot(across)
        thumb = smooth(.49,.69,w)*smooth(1.69,1.26,h)
        # A gentler arc at rest, increasing from index to little finger.
        # Keep the palm fixed and preserve the length of the fingers.
        radius = .80 + .32*smooth(-.52,.47,w)
        arc = max(0,h-.78)/radius
        tip = axis*(.78+(radius-d)*math.sin(arc))
        tip += inward*(radius-(radius-d)*math.cos(arc))+across*w
        rest = p.lerp(tip,smooth(.78,1.04,h)*(1-thumb))
        rest += thumb*smooth(.42,1.2,h)*(inward*.09-across*.12)
        point = position(*(rest+wrist))
        if x > 0:
            point.x *= -1
            relaxed["L"].data[vertex.index].co = point
            continue
        relaxed["R"].data[vertex.index].co = point
        angle = max(0,h-.84)*2.72
        radius = .354-(d-.12*max(0,h-1))
        bend = axis*(.84+radius*math.sin(angle))+inward*(.354-radius*math.cos(angle))
        curled = bend+across*(w-.12*max(0,h-1))
        q = p.lerp(curled,smooth(.83,1.15,h)*(1-thumb))
        # Spread the thumb displacement over the web. Moving 33 mm
        # across a 20 mm blend zone previously folded it inside out.
        web = smooth(.23,.89,w)*smooth(.49,1.18,h)*smooth(1.43,1.21,h)
        q += web*(inward*.17-across*.33)
        key.co = position(*(q+wrist))


def export_actor(locks):
    from studio_base_layer import fit_base_layer
    fit_base_layer(body,actor,cloth,smooth)
    boots()
    def inside_glove(x,y,z):
        if actor == "Longshot":
            # Cut across the forearm inside the projecting wrist guard.
            # A depth-only cut can pick up isolated faces near the elbow.
            along = .506*(abs(x)-4.12)-.455*(y-2.60)+.731*(z-1.56)
            return abs(x)>3.38 and y<3.6 and along>-.48
        return abs(x)>3.38 and z>1.09 and y<3.6

    glove = shell("Gloves", inside_glove, leather, .004)
    glove_pose(body)
    glove_pose(glove)
    # Keep swept locks together for skinning and draw submission.
    bpy.ops.object.select_all(action="DESELECT")
    batches = {}
    for obj in bpy.context.scene.objects:
        if obj.name.startswith(("Lock", "Fringe")) and obj.active_material in locks:
            batches.setdefault((obj.active_material, obj.get("motion", "")), []).append(obj)
    for (mat, motion), parts in batches.items():
        for part in parts:
            part.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.join()
        if motion:
            from studio_groom import fringe_motion
            parts[0].name = "Lock " + motion
            fringe_motion(parts[0])
        bpy.ops.object.select_all(action="DESELECT")
    # Repeated fasteners use a single skinned draw surface per material.
    for prefix in ("Chain link", "Stud necklace link", "Zip tooth", "Stud", "Rank", "Shoulder stitch",
                   "Collar stitch", "Ribbing stitch", "Slider stitch", "Jacket quilting", "Welt", "Plate mount"):
        # Pocket snaps need their own CoverFold keys, unlike rigid hardware.
        parts = [o for o in bpy.context.scene.objects if o.name.startswith(prefix)
                 and not o.name.startswith("Stud rain pocket")]
        if len(parts) < 2 or len({o.active_material for o in parts}) > 1:
            continue
        for part in parts:
            part.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        bpy.ops.object.join()
        bpy.ops.object.select_all(action="DESELECT")
    from studio_portrait_sculpt import apply_portrait
    apply_portrait(identity)
    cover_fold(bpy.context.scene)
    shade_clothing(bpy.context.scene)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.wm.save_as_mainfile(filepath=str(studio/f"{identity}.blend"))
    bpy.ops.export_scene.gltf(filepath=str(output/f"{identity.lower()}_studio.glb"), export_animations=False,
                              export_vertex_color="ACTIVE", export_morph=True, export_skins=True, export_yup=True)
