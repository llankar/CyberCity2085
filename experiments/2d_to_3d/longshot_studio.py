"""Blender 4.5: rebuild the standalone Longshot cinematic character."""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

studio = Path(sys.argv[sys.argv.index("--") + 1])
output = Path.cwd() / "godot/combat_missions_ui/cinematics"
bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(49)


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
teal = material("Enamel", (0.08, 0.58, 0.61), 0.33)
hair = [material("Auburn", (0.147 * f, 0.029 * f, 0.010 * f), 0.50)
        for f in (0.38, 0.71, 0.94, 1.32, 1.88)]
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
    return (x, y - .29 * smooth(5.42, 6.15, y), z)


verts = [sculpt(*v) for v in verts]
bpy.ops.object.armature_add(enter_editmode=True)
rig = bpy.context.object
rig.name = "Longshot"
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
bpy.ops.object.mode_set(mode="OBJECT")


def weights(x, y, z):
    side = "R" if x < 0 else "L"
    if y < 0:
        knee = smooth(-3.3, -4.1, y)
        thigh = smooth(0, -1.0, y)
        return {"Pelvis": 1-thigh, "Thigh"+side: thigh-knee, "Shin"+side: knee}
    if abs(x) > 1.6:
        arm = smooth(1.60, 2.48, abs(x))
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
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    data.materials.append(mat)
    for poly in data.polygons:
        poly.use_smooth = True
    groups = {}
    for i, point in enumerate(points):
        for label, weight in ({bind:1} if bind else weights(*point)).items():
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


body = mesh("LongshotBody", verts, faces, skin)
apply(body, "SUBSURF", levels=1)
uv = body.data.uv_layers.new()
coverage = body.data.uv_layers.new(name="SkinMask")
uv = body.data.uv_layers[0]
body.shape_key_add(name="Basis")
blink = body.shape_key_add(name="Blink")
brow = body.shape_key_add(name="Concern")
round_lips = body.shape_key_add(name="Round")
speak = body.shape_key_add(name="Speak")
coords = []
for i, v in enumerate(body.data.vertices):
    x, z, y = v.co * 10
    z = -z
    y -= 8.1676
    u = .5 + x * .406
    y += .29
    t = np.interp(y,[5.99,6.28,6.604,6.89,7.284,7.78,8.49],[.0,.14,.29,.403,.573,.789,1])
    coords.append((u,t))
    if z < 1.24 or y < 6.13:
        continue
    dx = abs(x)-.31
    lid = math.exp(-(dx/.16)**4) * math.exp(-((y-7.284)/.108)**4)
    blink.data[i].co.z += (7.269-y) * .121 * lid
    blink.data[i].co.y -= .0023 * lid
    brow.data[i].co.z += .004 * bell((y-7.46)/.115) * bell((abs(x)-.17)/.23)
    mouth = bell(x/.231) * bell((y-6.57)/.25)
    speak.data[i].co.z -= .0086 * mouth * smooth(6.616,6.604,y)
    round_lips.data[i].co.x -= .046 * x * mouth
    round_lips.data[i].co.y -= .004 * mouth
for loop in body.data.loops:
    uv.data[loop.index].uv = coords[loop.vertex_index]
    x, z, y = body.data.vertices[loop.vertex_index].co * 10
    coverage.data[loop.index].uv = (smooth(.79,1.15,-z), smooth(5.42,5.83,y-8.1676))
node = skin.node_tree.nodes.new('ShaderNodeTexImage')
node.image = bpy.data.images.load(str(output/'longshot_face.png'))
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
        sphere(label+side,(sign*.31,6.994,depth),(width,width,thick),mat,"Eye"+side)

# A recessed curve occludes the far side of the open mouth.
grid("Mouth", [[(x, y+.21*x*x, 1.475-.78*x*x)
                for x in np.linspace(-.28,.28,42)] for y in [6.221,6.372]],
     material("Oral shadow",(.028,.005,.009)), "Head")
# Separate, rounded upper teeth recede into shadow towards the commissures.
for i, x in enumerate((.036,-.036,.102,-.102,.157,-.157)):
    width = (.036,.030,.025)[i//2]
    ivory = material("Ivory",tuple(c * (1-.32*(i//2)) for c in (.23,.18,.15)))
    grid("Incisors", [[(x+width*u,6.297+.042*t+.004*u**4+.32*x*x,
                      1.497-1.8*(x+width*u)**2-.005*u**4-.007*(1-t)**3)
                      for u in np.linspace(-1,1,11)] for t in np.linspace(0,1,6)],ivory,"Head")

# Fit separate cloth shells to the body, preserving the underlying joint weights.
def shell(name, condition, mat, thickness):
    selected = [f for f in faces if all(condition(*verts[i]) for i in f)]
    ids = sorted({i for face in selected for i in face})
    mapping = {old:new for new,old in enumerate(ids)}
    obj = mesh(name, [verts[i] for i in ids], [[mapping[i] for i in f] for f in selected], mat)
    apply(obj, "SOLIDIFY", thickness=thickness, offset=1.0)
    apply(obj, "SUBSURF", levels=1)
    return obj


shell("Undersuit", lambda x,y,z: -7.9 < y < 5.53 - .35*(1-smooth(.64,1.05,abs(x))) and abs(x)<4.4, cloth, .004)
shell("Jacket", lambda x,y,z: 0.1 < y < 5.44 and abs(x)<4.2 and (abs(x)>.83 or z<0), leather, .010)
# Form a padded sleeve head independent of the tactical body topology.
for side in [-1, 1]:
    rows = []
    for t in np.linspace(-.46, math.pi/2-.001, 26):
        w = .84*math.cos(t)
        rows.append([(side*(1.85 + w*math.sin(a)), 5.12+.70*math.sin(t)-.27*w*math.sin(a),
                      .20+.93*math.cos(t)*math.cos(a)) for a in np.arange(64)*math.tau/64])
    pad = grid("Shoulder panels",rows,leather,"Chest",True)
    apply(pad,"SOLIDIFY",thickness=.008)
shell("Trousers", lambda x,y,z: y<.66, leather, .008)


def tube(name, path, width, mat, bind="Chest", taper=False):
    rings = []
    for i, point in enumerate(path):
        tangent = (Vector(path[min(i+1,len(path)-1)]) - Vector(path[max(i-1,0)])).normalized()
        normal = tangent.cross(Vector((0,0,1))).normalized()
        cross = tangent.cross(normal)
        radius = width * (max(.02,math.sin(math.pi*i/(len(path)-1)))**.52 if taper else 1)
        rings.append([tuple(Vector(point)+radius*(math.cos(a)*normal+math.sin(a)*cross))
                      for a in np.arange(8)*math.tau/8])
    strand = grid(name,rings,mat,bind,True)
    if name == "Lock":
        # Longitude and distance from the root follow each curved lock.
        layer = strand.data.uv_layers[0]
        for loop in strand.data.loops:
            row, col = divmod(loop.vertex_index, 8)
            layer.data[loop.index].uv = (col / 8, row / (len(path)-1))
    return strand


for side in [-1,1]:
    def lapel(t, f):
        angle = .82 + t*2.32
        return (side*(1.0+.27*f)*math.sin(angle), 4.72+1.36*f+.32*t-.31*f*math.exp(-t*16),
                .15+(1.06+.19*f)*math.cos(angle)+(.62-.25*f)*math.exp(-t*7))
    rows = [[lapel(t,f) for t in np.linspace(0,1,55)] for f in np.linspace(0,1,18)]
    collar = grid("Raised lapel",rows,leather,"Chest")
    apply(collar,"SOLIDIFY",thickness=.004)
    tube("Edge",rows[-1],.017,trim)
    tube("Inner piping",rows[-3],.012,plum)
    tube("Front seam",[r[0] for r in rows],.025,trim)
    strap = [[(side*(.70+.39*f+.27*t), 3.64+2.01*t, 1.77-.55*max(t,0)**2-.16*f)
              for f in np.linspace(0,1,7)] for t in np.linspace(-.77,1,49)]
    panel = grid("Harness",strap,leather,"Chest")
    apply(panel,"SOLIDIFY",thickness=.007)
    for i in [0,-1]:
        tube("Welt",[r[i] for r in strap],.018,plum)
    for y in (4.38,5.25):
        sphere("Stud",(side*(.82+.13*(y-3.64)),y,1.80-.14*(y-3.64)**2),(.05,.05,.035),steel,"Chest")

    # Buckle and double rows of inset stitching, fitted to the strap.
    def strap_point(t, f):
        return (side*(.70+.39*f+.27*t),3.64+2.01*t,1.83-.55*max(t,0)**2-.16*f)
    for t in (.49,.56,.67):
        tube("Buckle",[strap_point(t,f) for f in np.linspace(.035,.965,9)],.026,steel)
    for f in (.035,.965):
        tube("Buckle",[strap_point(t,f) for t in np.linspace(.49,.67,9)],.024,steel)
        tube("Stitch",[strap_point(t,f) for t in np.linspace(-.77,.49,32)],.007,trim)

# Sweater collar, fitted above the shoulders with a rolled upper edge.
rows = []
for t in np.linspace(0, 1, 25):
    radius = .755 + .83*(1-t)**1.55 + .025*math.cos(10*t)
    rows.append([(radius*math.sin(a), 4.87+.89*t-.084*math.cos(a),
                  .14+(radius+.075)*math.cos(a)) for a in np.arange(96)*math.tau/96])
knit = grid("Neck knit", rows, cloth, None, True)
apply(knit,"SOLIDIFY",thickness=.003)
tube("Roll",rows[-1]+[rows[-1][0]],.016,cloth,None)
for sign in [-1, 1]:
    # Curved shoulder yokes cover the armhole and terminate beneath the harness.
    rows = []
    for h in np.linspace(0,1,18):
        rows.append([(sign*(1.14+.38*h+.94*t), 5.69-.58*h-.29*t*t,
                      .86+.42*(1-t*t)+.22*h) for t in np.linspace(0,1,20)])
    panel = grid("Yoke", rows, plum, "Chest")
    apply(panel, "SOLIDIFY", thickness=.009)
    for row in [rows[0],rows[-1]]:
        tube("Shoulder welt", row, .015, trim)
    for h in [0.35,0.54]:
        tube("Chevron",[(sign*(1.14+.38*h+.94*t),5.69-.58*h-.29*t*t-.07*(1-abs(2*t-1)),1.14+.42*(1-t*t)+.22*h)
                         for t in np.linspace(.24,.62,15)],.024,teal)
for i in range(3):
    y = 5.12-i*.46
    panel = grid("Breastplate", [[(x,y-f*.425-.15*(1-abs(x)),1.59+i*.085-.17*x*x)
                                 for x in np.linspace(-.9,.9,31)] for f in [0,1]], leather,"Chest")
    apply(panel,"SOLIDIFY",thickness=.005)
    tube("Panel edge",[(x,y-.15*(1-abs(x)),1.60+i*.085-.17*x*x) for x in np.linspace(-.9,.9,31)],.014,steel)

# Hair cap and swept locks are attached to the same head joint.
cap = shell("Undercut", lambda x,y,z: y>6.97+.80*smooth(.25,1.41,z), hair[0],.004)
# A dense hairline follows the forehead and flows towards the crown.
for i in range(280):
    u = random.uniform(-1,1)
    x = .645*u
    rise = random.uniform(-.06,.08)
    path = []
    for t in np.linspace(0,1,23):
        arch = math.sin(math.pi*t)
        path.append((x*(1-.16*t)+.22*math.sin(math.tau*t)*arch-.22*t+.055*math.sin(5*t+u*3),7.31+.12*(1-abs(u))+.57*rise+(.69+rise-.14*u*u)*math.sin(t*math.pi)**.8+.11*t,
                     1.285-.40*u*u-1.55*t+.423*math.sin(math.tau*t)))
    tube("Lock",path,random.uniform(.008,.022),random.choice(hair),"Head",True)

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

# Keep swept locks together for skinning and draw submission.
bpy.ops.object.select_all(action="DESELECT")
for mat in hair:
    parts = [o for o in bpy.context.scene.objects if o.name.startswith(("Lock", "Fringe")) and o.active_material == mat]
    for part in parts:
        part.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    bpy.ops.object.select_all(action="DESELECT")
bpy.context.view_layer.objects.active = rig
bpy.ops.wm.save_as_mainfile(filepath=str(studio/'Longshot.blend'))
bpy.ops.export_scene.gltf(filepath=str(output/'longshot_studio.glb'), export_animations=False,
                          export_morph=True, export_skins=True, export_yup=True)
