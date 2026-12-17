"""Blender 4.5. Run from repository root with -- <editable output folder>."""
import math
import zlib
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

bpy.ops.wm.read_factory_settings(use_empty=True)
studio = Path(sys.argv[sys.argv.index("--") + 1])
variant = sys.argv[sys.argv.index("--") + 2:]
if variant and (len(variant) != 1 or variant[0] not in {"robot01","robot02","robot03","robot04","robot05","robot06","robot07","robot08","robot09","robot10","robot11","robot12","robot13"}):
    raise ValueError(variant)
studio.mkdir(parents=True, exist_ok=True)
output = Path.cwd() / "godot/combat_missions_ui/cinematics"
palette = {}


def finish(name, rgb, metal=.75, rough=.36):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = (*rgb, 1)
    inputs["Metallic"].default_value = metal
    inputs["Roughness"].default_value = rough
    palette[name] = mat


finish("Carbon", (.017,.012,.027), .22, .58)
finish("Titanium", (.24,.22,.33), .79, .29)
finish("Violet", (.14,.038,.21), .46, .28)
finish("Aubergine", (.048,.019,.081), .50, .41)
finish("Brass", (.70,.22,.022), .72, .32)
finish("Ochre enamel", (.86,.34,.026), .32, .44)
finish("Lens", (.92,.012,.25), .05)
finish("Reactor", (1,.45,.026), .05)
finish("Ceramic", (.039,.032,.053), .38, .32)
finish("Palladium", (.42,.415,.46), .81, .25)


def pivot(name, parent=None, height=0):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.parent = parent
    obj.location.z = height
    return obj


body = pivot("Chassis", height=1.5)
head = pivot("Helmet", body)
jaw = pivot("Mandible", head)


def point(x, y, z):
    return Vector((x,-z,y)) * .01


def mount(obj, name, mat, parent, bevel):
    obj.name = name
    obj.parent = parent
    obj.data.materials.append(palette[mat])
    if bevel:
        edge = obj.modifiers.new("Machined bevel", "BEVEL")
        edge.width = bevel * .01
        edge.segments = 3
        edge.harden_normals = True
        obj.modifiers.new("Panel normals", "WEIGHTED_NORMAL")
    return obj


def plate(name, outline, front, depth, mat, parent=head, bevel=.16, side=1):
    # Each facet follows a sloped plane, mirrored across the centre line.
    n = len(outline)
    verts = [point(side*x,y,front(x,y)-d) for d in (0,depth) for x,y in outline]
    faces = [list(range(n)), list(range(n,2*n))]
    for i in range(n):
        j = (i+1) % n
        faces.append((i,j,n+j,n+i))
    return solid(name, verts, faces, mat, parent, bevel)


def solid(name, verts, faces, mat, parent, bevel):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    return mount(obj,name,mat,parent,bevel)


def disc(name, pos, radius, depth, mat, parent=head, axis="front", bevel=.08):
    rotation = {"front":(math.pi/2,0,0), "up":(0,0,0), "side":(0,math.pi/2,0)}
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius*.01, depth=depth*.01,
                                        location=point(*pos), rotation=rotation[axis])
    return mount(bpy.context.object,name,mat,parent,bevel)


def conduit(name, points, radius, mat):
    path = bpy.data.curves.new(name, "CURVE")
    path.dimensions = "3D"
    path.resolution_u = 8
    path.bevel_depth = radius*.01
    path.bevel_resolution = 2
    spline = path.splines.new("BEZIER")
    spline.bezier_points.add(len(points)-1)
    for knot, pos in zip(spline.bezier_points, points):
        knot.co = point(*pos)
        knot.handle_left_type = knot.handle_right_type = "AUTO"
    obj = bpy.data.objects.new(name, path)
    bpy.context.collection.objects.link(obj)
    mount(obj, name, mat, body, 0)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.convert(target="MESH")
    obj.select_set(False)


def screw(x,y,z,parent=head):
    disc("Rivet",(x,y,z),.32,.15,"Titanium",parent,bevel=.04)
    disc("Socket",(x,y,z+.08),.17,.06,"Carbon",parent,bevel=.02)


# Flexible neck and recessed support structure.
disc("Neck spindle",(0,-11,0),4.6,13,"Carbon",body,"up")
for i in range(10):
    disc("Neck ring",(0,-16+i,0),6.1-.18*i,.96,
         "Carbon" if i%2 else "Titanium", body, "up",.16)
disc("Swivel",(0,-15,0),8.2,2,"Aubergine",body,"up")
plate("Skull",[(-9,-1),(-8,8),(-5,12),(5,12),(8,8),(9,-1),(6,-8),
               (3,-12),(-3,-12),(-6,-8)],lambda x,y:6,13,"Carbon",bevel=1.4)
plate("Spine",[(-1.5,12.4),(1.5,12.4),(1.1,2),(0,.2),(-1.1,2)],
      lambda x,y:10.5-.32*y,6,"Carbon")
for i in range(6):
    y = 11.6-i*1.52
    plate("Bridge vent",[(-1,y),(.98,y),(.98,y-.86),(-1,y-.86)],
          lambda x,y:10.7-.32*y,.65,"Titanium" if i%3==0 else "Aubergine",bevel=.09)

def crown_arch(side):
    # Cross sections from brow to occiput. Return the outside edge
    # down the temples so the profile also reads from above.
    stations = [(6.98,12.41,4.35),(5.8,12.92,4.68),(3.1,13.23,5.08),
                (-.6,13.19,5.27),(-4.3,12.64,5.16),(-6.5,11.73,4.83),
                (-7.68,9.12,4.07),(-7.93,6.7,3.8)]
    verts, faces = [], []
    for i,(z,h,width) in enumerate(stations):
        for x,y in [(1.48,h),(width-.53,h-.28),(width,h-.94),
                    (width,h-2.23),(1.48,h-2.23)]:
            depth = z-.36*(x-1.48)*max(0,1-i/2)
            verts.append(point(side*x,y,depth))
        if i:
            for k in range(5):
                a,b = 5*i+k,5*i+(k+1)%5
                faces.append((a-5,b-5,b,a))
    faces += [list(range(5)),list(range(len(verts)-5,len(verts)))]
    solid("Crown arch",verts,faces,"Palladium" if side > 0 else "Violet",head,.115)


for i,(z,h) in enumerate([(5.97,12.56),(4.34,12.84),(2.71,12.96),(1.08,13.0),
                          (-.55,12.97),(-2.18,12.8),(-3.81,12.51),(-5.44,12.18)]):
    plate("Dorsal vent",[(-1.36,h),(1.36,h),(1.36,h-1.45),(-1.36,h-1.45)],
          lambda x,y:z,1.34,"Titanium" if i%3==0 else "Ceramic",head,.13)

for s in (-1,1):
    def facet(label, points, z, slope, mat, tilt=0, thickness=.75, parent=head, bevel=.13):
        return plate(label,points,lambda x,y:z-slope*x-tilt*y,thickness,mat,parent,bevel,s)

    facet("Crown",[(1.48,12.5),(4.5,12.1),(7.7,8),(8.2,4.2),(6.1,1.9),
                   (1.1,.35)],11.25,.36,"Palladium" if s > 0 else "Violet",.30,6)
    crown_arch(s)
    for z in (4.72,-.45):
        disc("Crown socket",(s*3.86,12.99 if z < 0 else 12.82,z),.265,.23,"Carbon",head,"up",.035)
    facet("Inlay",[(1.72,12.5),(3,12.4),(2.3,3.8),(1.53,2.1)],
          11.41,.36,"Titanium",.30,.3,bevel=.055)
    facet("Brow insert",[(5.07,8.35),(5.5,8.13),(6.94,6.8),(6.5,4.3),(3.24,2.42)],
          11.46,.36,"Aubergine",.30,.3,bevel=.07)
    for i in range(3):
        y = 3.34+.66*i
        facet("Slat",[(3.94+.39*i,y),(6.04,y+1.07),(6.02,y+1.33),(3.94+.39*i,y+.28)],
              11.58,.36,"Violet",.30,.22,bevel=.05)
    facet("Temple",[(4.9,12.1),(8.1,10),(9.7,4.8),(8.1,2.1),(7.6,8.0)],
          10.1,.38,"Titanium",.29,6)
    facet("Visor gasket",[(.25,1.8),(7.2,4.3),(8.1,.4),(5,-4),(1,-3)],
          10.35,.41,"Carbon",0,6)
    facet("Eyebrow",[(.38,.83),(6.9,3.85),(7.8,2.6),(1,.07)],
          11.38,.41,"Aubergine")
    facet("Orbital rim",[(.38,.03),(6.73,2.79),(7.27,2.25),(5.78,-.13),
                         (1.72,-1.72),(.56,-.88)],11.92,.41,"Ceramic",thickness=1.35)
    eye = facet("Optic",[(1.32,-.24),(5.91,1.85),(5.75,1.04),(5.07,.27),(2.06,-1.09)],
                12.02,.41,"Lens",thickness=.4,bevel=.075)
    # Measure distance across the sloped slit for the luminous centre.
    slit = eye.data.uv_layers.new(name="Emitter")
    for loop in eye.data.loops:
        p = eye.data.vertices[loop.vertex_index].co
        slit.data[loop.index].uv = (abs(p.x)*15, .5+(p.z-.45*abs(p.x)+.0146)*67)
    facet("Lid",[(.66,.47),(6.89,3.33),(7.38,2.94),(6.92,2.45),(1.02,-.04)],
          12.19,.41,"Violet",thickness=.82)
    facet("Cheek",[(7.9,1.85),(8.05,-2.8),(4,-9.6),(3,-5.7)],
          10.72,.4,"Titanium",-.12,4)
    facet("Malar",[(6.71,.55),(5.2,-4.8),(2.8,-8.8),(2.1,-7.0),(.2,-6.6),(.2,-2.6)],
          11.62,.45,"Violet",-.14,4)
    # The outer mask stays with the skull. The recessed lower cheek
    # belongs to the moving mandible and passes behind the orbital rim.
    facet("Infraorbital",[(1.36,-1.54),(5.55,.02),(7.24,1.77),(7.53,.61),
                          (5.8,-1.18),(2.06,-3.13)],
          12.47,.43,"Palladium",-.13,1.13)
    facet("Cheek gasket",[(2,-3.14),(6.91,-.44),(6.31,-3.07),(3.13,-8.17),(1.88,-6.8)],
          12.44,.45,"Carbon",-.14,1.04,jaw)
    facet("Cheek tile",[(2.34,-3.73),(5.89,-1.68),(5.34,-3.46),(3.16,-6.95),(2.43,-6.31)],
          12.68,.45,"Ceramic",-.14,.58,jaw)
    facet("Cheek piping",[(1.91,-2.84),(6.65,-.37),(6.57,-.88),(2.19,-3.54)],
          12.73,.45,"Brass",-.14,.56,bevel=.055)
    facet("Nasal flange",[(.05,-1.08),(1.63,-1.61),(2.14,-3.69),(1.56,-6.91),(.05,-6.63)],
          12.7,.79,"Aubergine",-.14,1.46)
    facet("Bridge fillet",[(.14,-1.55),(.45,-1.86),(.57,-5.93),(.18,-6.31)],
          12.89,.79,"Violet",-.14,.51,bevel=.04)
    facet("Brow clasp",[(.02,.58),(1.61,.91),(1.19,-.38),(.03,-1.31)],
          12.83,.56,"Ceramic",-.14,1.65,bevel=.08)
    screw(s*.72,.14,12.46)
    facet("Chin brace",[(1.91,-6.44),(2.99,-7.08),(3.09,-8.45),(2.17,-10.7),(2.15,-8.14)],
          12.84,.37,"Titanium",-.16,1.2,jaw)
    facet("Jaw rail",[(6.95,-.8),(7.05,-2.5),(3.26,-9.7),(3.61,-6.5)],
          11.67,.43,"Brass",-.12,.6,jaw)
    for i in range(4):
        x,y = 5.85-.62*i,-1.9-1.11*i
        facet("Cheek vent",[(x,y),(x+.51,y-.27),(x+.24,y-.79),(x-.24,y-.48)],
              12.95,.43,"Titanium",-.12,.72,jaw,.04)
    for x,y in [(2.4,9.7),(6.2,6.6),(4.2,2.95)]:
        screw(x*s,y,11.44-.36*x-.30*y)
    for x,r,d,mat in [(8.6,5.1,2.2,"Aubergine"),(10,4.7,.9,"Titanium"),
                      (10.6,4,.8,"Carbon"),(11,3.2,.6,"Violet"),(11.45,1.7,.45,"Titanium")]:
        disc("Audio",(s*x,2.3,-.4),r,d,mat,head,"side")
    for i in range(8):
        a = i*math.tau/8
        disc("Audio socket",(s*11.31,2.3+2.55*math.cos(a),-.4+2.55*math.sin(a)),
             .247,.19,"Titanium" if i%2 else "Carbon",head,"side",.04)
    disc("Audio grille",(s*11.69,2.3,-.4),1.29,.21,"Carbon",head,"side")
    for i in range(-2,3):
        disc("Audio fin",(s*11.81,2.3,-.4+i*.39),.093,2.16-.19*i*i,"Titanium",head,"up",.04)
    disc("Aerial",(s*6,11.5,-2),.36,5.3,"Carbon",head,"up")
    for i in range(3):
        conduit("Collar loom", [(s*(12+i),-18,3),(s*(9+i),-12+i*.45,1),
                               (s*(6.3+i),-10+i*.52,3),(s*(5.3+i),-13,6),
                               (s*(4+i),-19,10)], .46, ("Carbon","Brass","Carbon")[i])
    # Collared torso with interlocking armour panels.
    facet("Shoulder",[(6,-23),(11,-13),(19,-9),(25,-11),(32,-20),(29,-26),
                      (23,-28),(17,-37),(4,-39)],10.6,.18,"Carbon",.08,18,body,.8)
    facet("Pauldron",[(14,-17),(18,-10),(24,-11),(31,-19),(27,-23),(20,-23)],
          11.8,.17,"Titanium",.06,9,body,.46)
    facet("Shoulder stripe",[(21,-11),(23,-11.3),(30,-19),(28,-20)],
          12.1,.17,"Brass",.06,1,body)
    # Terminate the fixed collar before the separate upper-arm shell.
    # The return of the plate exposes a ribbed insert below the clavicle.
    facet("Scapular frame",[(15.7,-16.2),(18.7,-11.6),(26.9,-19.2),
                            (26.1,-22.3),(19.9,-23.1),(16.4,-20.4)],
          12.34,.17,"Ceramic",.06,1.4,body,.19)
    facet("Clavicle ridge",[(16.1,-16.3),(18.8,-12.3),(25.9,-19.1),
                             (23.9,-19.6),(18.9,-15.4),(17.2,-17.1)],
          12.69,.17,"Violet" if s < 0 else "Palladium",.06,.76,body,.11)
    for i in range(4):
        x = 18.2+i*1.52
        y = -16.7-i*1.22
        facet("Clavicle fin",[(x,y),(x+.82,y-.67),(x-.2,-21.6),(x-1,-21.2)],
              12.66,.17,"Titanium",.06,.8,body,.09)
    for x,y in [(18.8,-13.6),(24.9,-20.9)]:
        screw(s*x,y,12.76-.17*x-.06*y,body)
    for i in range(3):
        x,y = 25.6-i*1.7,-23.1-i*2.85
        facet("Flank lamella",[(16,y-.2),(x,y),(x-1.6,y-2.85),(14.6,y-5)],
              13.82-i*.32,.19,"Aubergine",.035,3.8,body,.18)
        facet("Flank lip",[(16.5,y-.56),(x-.62,y-.35),(x-1.07,y-1.07),(16.5,y-1.48)],
              14.06-i*.32,.19,"Titanium",.035,.7,body,.07)
    for i in range(2):
        conduit("Thorax braid",[(s*(26+i),-19,7),(s*(26.3+i),-23.4,9),
                (s*(24.5+i),-27.6,8.5),(s*(20.2+i),-31.3,7.8),
                (s*17,-34.2+i,6.6)],.39 if i else .55,"Brass" if i else "Carbon")
    facet("Yoke",[(17,-11),(22,-9),(30,-12),(33,-17),(29,-21),(23,-15)],
          12.35,.17,"Aubergine",.06,15,body,.38)
    facet("Yoke trim",[(18,-11),(22,-9),(30,-12),(29,-13),(22,-10.7)],
          12.65,.17,"Titanium",.06,1,body,.14)
    for j in range(4):
        x = 25+j*1.35
        y = -12.8-j*.88
        facet("Yoke louvre",[(x,y),(x+.7,y-.42),(x-.45,y-2.1),(x-1.1,y-1.7)],
              12.85,.17,"Carbon",.06,1,body,.07)
    facet("Breastplate",[(.2,-17),(9,-15),(19,-18),(16,-32),(7,-40),(.2,-39)],
          14.1,.21,"Aubergine",.03,12,body,.45)
    facet("Chest tile",[(4.2,-17.4),(9,-16.3),(16,-19),(14,-25),(7,-27)],
          14.76,.21,"Titanium",.03,1,body,.25)
    facet("Chest enamel",[(11,-25),(16,-22),(15,-25),(10,-28)],
          15.1,.21,"Brass",.03,1,body,.13)
    facet("Chest reveal",[(12,-17.2),(16.4,-18.8),(18.1,-21.5),(16.7,-26.4),
                           (9.1,-28.3),(9.6,-24)],15.46,.21,"Carbon",.03,1.6,body)
    facet("Chest enamel inset",[(12.6,-17.9),(16.1,-19.2),(17.65,-21.7),
                               (16.15,-25.9),(10.1,-27.5),(10.3,-24.3)],
          15.79,.21,"Ochre enamel",.03,.86,body,.18)
    facet("Chest return",[(10,-28.1),(16.8,-26.36),(18.2,-23),(17.4,-28.8),
                          (9.45,-32.2)],15.9,.21,"Violet",.03,2,body,.21)
    for x,y in [(15.5,-20.3),(15.8,-24.8),(12.2,-26.1)]:
        screw(s*x,y,15.87-.21*x-.03*y,body)
    facet("Mantle",[(4,-25),(10,-16),(15.6,-14),(14,-20),(7,-29)],
          16.4,.28,"Titanium",.03,4,body,.33)
    facet("Mantle facing",[(8.42,-18.6),(10.3,-16.36),(15.12,-14.55),(14.1,-18.3),
                            (11.5,-20.1)],16.75,.28,"Palladium",.03,.74,body,.18)
    facet("Mantle clevis",[(4.2,-24.7),(8.05,-18.9),(10.14,-21.85),(7.7,-27.12),
                            (5.4,-27.7)],16.95,.28,"Ceramic",.03,1.3,body,.18)
    # Keep a dark reveal around the reactor. The upper faces lean out
    # towards the viewer, then the lower returns fold back into the chest.
    facet("Mantle seal",[(5.33,-23.24),(8.44,-19.35),(12.48,-20.4),
                         (9.17,-26.91),(5.48,-27.42)],
          18.21,.23,"Carbon",.05,3,body,.16)
    facet("Mantle shell",[(5.65,-23.52),(8.6,-19.89),(12.06,-20.76),
                          (9.03,-26.45),(5.79,-26.91)],
          14.67,.23,"Violet" if s < 0 else "Palladium",.24,2,body,.17)
    facet("Mantle fold",[(5.79,-26.91),(9.03,-26.45),(9.76,-28.76),
                         (6.34,-32.04),(5.86,-31.08)],
          36.30,.341,"Aubergine",-.54,3.8,body,.16)
    facet("Mantle border",[(6.02,-27.25),(8.92,-26.84),(9.06,-27.41),(6.1,-27.83)],
          36.49,.341,"Titanium",-.54,.55,body,.06)
    for x,y in [(7.01,-25.87),(9.37,-21.94)]:
        screw(s*x,y,14.74-.23*x-.24*y,body)
    for j in range(3):
        x,y = 12.72+.41*j,-24.79+.96*j
        facet("Mantle rib",[(x,y),(x+.2,y+.46),(x+1.94,y-.40),(x+1.71,y-.89)],
              16.03,.21,"Carbon",.03,.48,body,.06)
    facet("Strut",[(6,-15),(8,-11),(13,-13),(8,-22),(4,-22)],
          11.9,.22,"Carbon",.03,9,body)
    for i in range(6):
        x,y = 7.6+i*.42,-19+i*.97
        facet("Strut ribs",[(x-1.6,y+.31),(x+.72,y-.29),(x+.78,y-.78),(x-1.74,y-.21)],
              12.35,.22,"Titanium",.03,1,body,.08)
    facet("Gilding",[(7,-29),(13,-25),(12,-29),(6,-33)],
          16.4,.28,"Brass",.03,3,body)
    facet("Mantle seam",[(8,-19.6),(10.2,-16),(11,-16),(8.44,-20)],
          16.61,.28,"Carbon",.03,.4,body,.07)
    facet("Warning band",[(13,-16),(13.5,-15.7),(14.6,-16.5),(14.4,-17.08)],
          16.91,.28,"Brass",.03,.32,body,.05)
    for x,y in [(12,-16),(8,-23),(13,-19)]:
        screw(x*s,y,16.51-.28*x-.03*y,body)
    disc("Collar pivot",(s*10.6,-19.5,15.3),1.96,2.4,"Carbon",body)
    # Carry the pivot housing up and back over the neck looms. The
    # inboard edge clears the rotating helmet and the outer arm guard.
    facet("Collar rail",[(8.18,-18.8),(9.86,-9.6),(12.47,-5.7),(16.4,-5.8),
                         (16.15,-9.5),(12.86,-19.9),(9.4,-20.4)],
          7.89,.12,"Carbon",.47,7.9,body,.34)
    facet("Collar runner",[(8.55,-18.5),(10.17,-9.9),(12.7,-6.12),(15.92,-6.22),
                           (15.8,-9.4),(12.49,-19.6),(9.45,-19.9)],
          8.31,.12,"Titanium",.47,1.52,body,.21)
    facet("Collar ceramic",[(9.06,-17.5),(10.76,-9.9),(12.91,-6.77),
                            (15.36,-6.92),(15.27,-9.43),(12.39,-17.9)],
          8.59,.12,"Palladium" if s > 0 else "Violet",.47,.69,body,.14)
    for y in (-8.4,-9.58,-10.76):
        x = 12.06+.34*(y+10)
        facet("Collar recess",[(x,y),(x+2.36,y-.15),(x+2.18,y-.65),(x-.12,y-.49)],
              8.73,.12,"Carbon",.47,.45,body,.055)
    for x,y in [(13.61,-7.42),(10.02,-16.52),(11.93,-16.72)]:
        screw(s*x,y,8.69-.12*x-.47*y,body)
    facet("Collar index",[(10.59,-13.1),(13.71,-13.45),(13.46,-14.22),(10.42,-13.87)],
          8.73,.12,"Aubergine",.47,.37,body,.05)
    facet("Collar signal",[(11.08,-13.37),(12.64,-13.54),(12.55,-13.88),(11,-13.71)],
          8.80,.12,"Brass",.47,.21,body,.03)
    for r,z,mat in [(1.92,16.56,"Titanium"),(1.52,17.05,"Carbon"),
                    (.98,17.22,"Brass"),(.72,17.40,"Ceramic")]:
        disc("Collar cap",(s*10.6,-19.5,z),r,.55,mat,body)

# Recess the central backing behind both sloped flanges.
plate("Nose",[(-1.6,-1.6),(0,.4),(1.6,-1.6),(.98,-6),(-.98,-6)],
      lambda x,y:11.21+.14*y,2,"Ceramic")
plate("Chin",[(-2.8,-6.1),(2.8,-6.1),(2.31,-11.2),(0,-12.1),(-2.31,-11.2)],
      lambda x,y:13+.35*y,5,"Carbon",jaw)
for y in (-7.45,-8.68,-9.91):
    plate("Jaw grille",[(-2,y),(2,y),(1.72,y-.61),(-1.72,y-.61)],
          lambda x,y:13.21+.35*y,.5,"Titanium",jaw,.08)
plate("Sternum",[(-4,-17),(4,-17),(6,-24),(4,-33),(-4,-33),(-6,-24)],
      lambda x,y:15,15,"Carbon",body,.5)
plate("Sternal bridge",[(-4.2,-17.2),(4.2,-17.2),(3.2,-20.1),(-3.2,-20.1)],
      lambda x,y:15.64,.95,"Brass",body,.16)
for x in (-2.85,2.85):
    screw(x,-18.46,15.7,body)
for r,z,mat in [(5.2,15,"Ceramic"),(4.5,15.7,"Carbon"),(3.9,16.2,"Titanium"),
                (3.3,16.7,"Carbon"),(2.65,17,"Brass"),(1.82,17.35,"Reactor")]:
    ring = disc("Core",(0,-25,z),r,.85,mat,body)
    if mat == "Reactor":
        disk = ring.data.uv_layers.active
        for loop in ring.data.loops:
            p = ring.data.vertices[loop.vertex_index].co
            disk.data[loop.index].uv = (.5+p.x*50/r,.5+p.y*50/r)
for i in range(12):
    sector = math.tau*i/12
    points = [(r*math.cos(sector+a),-25+r*math.sin(sector+a))
              for a,r in ((.02,3.55),(.09,4.52),(.42,4.52),(.50,3.55),(.29,3.31))]
    plate("Core bezel",points,lambda x,y:16.91,.96,
          "Brass" if i%3==1 else "Ceramic",body,.07)
    if i%3 != 1:
        screw(3.98*math.cos(sector+.26),-25+3.98*math.sin(sector+.26),16.96,body)

# Articulated lower chassis. Pivots remain editable and match the native
# combat clip channels, while the closeup keeps its original helmet pivot.
hips = pivot("Pelvis", height=.8)
disc("Spinal sleeve",(0,23,0),12.5,31,"Carbon",hips,"up",.54)
for i in range(6):
    disc("Spinal ring",(0,11+4*i,0),13.9-i*.24,4.2,
         "Carbon" if i%2 else "Titanium",hips,"up",.54)
plate("Waist",[(-20,10),(20,10),(17,-3),(7,-11),(-7,-11),(-17,-3)],
      lambda x,y:10,21,"Aubergine",hips,.9)
plate("Belt",[(-18,10),(18,10),(16,6),(4,2),(-4,2),(-16,6)],
      lambda x,y:11.2,3,"Titanium",hips,.5)
def casing(name, rings, mat, parent, bevel=.25):
    # Rounded octagonal profile. Each ring specifies height and two radii.
    profile = [(.43,1),(.85,.76),(1,.38),(1,-.38),(.85,-.76),(.43,-1),
               (-.43,-1),(-.85,-.76),(-1,-.38),(-1,.38),(-.85,.76),(-.43,1)]
    verts = [point(x*rx,y,z*rz) for y,rx,rz in rings for x,z in profile]
    n = len(profile)
    faces = [list(range(n)), list(range(len(verts)-n,len(verts)))]
    for start in range(0,len(verts)-n,n):
        for i in range(n):
            a,b = start+i,start+(i+1)%n
            faces.append((a,b,b+n,a+n))
    return solid(name,verts,faces,mat,parent,bevel)


for i in range(4):
    y = 11+6*i
    r = 14.3+.64*i
    casing("Abdominal wrap",[(y-1,r-1,12.5),(y+3,r,14),(y+5,r,13.7)],
           "Ceramic",hips)
    for sign in (-1,1):
        # A shallow front facet turns into a steep return over the obliques.
        def face(x,h):
            return 16.8-.18*x+.14*(h-y)
        def flank(x,h):
            return face(8,h)-.88*(x-8)
        plate("Abdominal shield",[(.3,y+3.8),(8,y+5),(8,y+.3),(2,y-1),(.3,y)],
              face,3,"Aubergine",hips,.23,sign)
        plate("Oblique scale",[(7.94,y+5),(r-2,y+5.5),(r-.75,y+4.4),(r-.9,y+2.7),(r-3,y+.9),(7.94,y+.3)],
              flank,3,"Ceramic",hips,.24,sign)
        plate("Waist piping",[(1,y+3.45),(7.4,y+4.43),(7.4,y+3.88),(2,y+2.91)],
              lambda x,h:face(x,h)+.22,.55,"Titanium",hips,.07,sign)
        plate("Flank inlay",[(8.6,y+4.5),(r-2,y+4.85),(r-2.6,y+3.9),(8.6,y+3.9)],
              lambda x,h:flank(x,h)+.3,.7,"Brass" if i==1 else "Titanium",hips,.08,sign)

for sign in (-1,1):
    plate("Hip guard",[(5,8),(17,9),(15,2),(7,-2),(4,1)],
          lambda x,h:14.8-.25*x,4,"Ceramic",hips,.36,sign)
    plate("Hip welt",[(6,7),(16,8),(15,6.6),(6,5.6)],
          lambda x,h:15.2-.25*x,1,"Violet",hips,.14,sign)
plate("Buckle surround",[(-6,8),(6,8),(6,2),(3,-1),(-3,-1),(-6,2)],
      lambda x,h:14+.13*h,5,"Carbon",hips,.48)
plate("Buckle face",[(-4.9,7),(4.9,7),(4.9,2.4),(2.4,.1),(-2.4,.1),(-4.9,2.4)],
      lambda x,h:14.8+.13*h,2,"Titanium",hips,.32)
plate("Buckle chevron",[(-3.6,5),(0,3.8),(3.6,5),(3.6,3.6),(0,2.1),(-3.6,3.6)],
      lambda x,h:15.15+.13*h,.8,"Brass",hips,.1)


def segment(name, parent, x, y, length, radius, side):
    part = pivot(name+side,parent)
    part.location = point(x,y,0)
    w = radius
    # The shoulder shell descends along x+y=13. Keep the end of the
    # cylinder underneath that chamfer even when viewed from above.
    disc("Axle",(0,0,0),w*.8,(1.55 if name=="Arm" else 2)*w,"Carbon",part,"side",.45)
    disc("Bearing",(0,0,0),w*.58,2*w+.8,"Titanium",part,"side",.28)
    disc("Housing",(0,-length*.5,0),w*.74,length,"Carbon",part,"up",.6)
    if name in ("Arm","Forearm"):
        end = length-6
        casing("Vambrace" if name=="Forearm" else "Upper sleeve",
               [(-4,.85*w,.8*w),(-8,1.08*w,1.06*w),(-13,w,w),
                (-end,.78*w,.84*w)],"Aubergine",part,.42)
        casing("End seal",[(-end+2,.84*w,.9*w),(-end,.82*w,.87*w),
                           (-end-1,.76*w,.78*w)],"Titanium",part,.21)
        casing("Inlaid band",[(-9,1.09*w,1.08*w),(-10,1.08*w,1.07*w)],
               "Brass",part,.12)
        sign = 1 if side=="L" else -1
        for radius,offset,finish in [(.48, .55,"Ceramic"),(.32,.92,"Brass"),
                                      (.23,1.24,"Palladium")]:
            disc("Joint hub",(sign*(w+offset),0,0),radius*w,.55,finish,part,"side")
        for flank in (-1,1):
            panel = plate("Fluted rail",[(-3,-8),(0,-5),(3,-8),(2,-end+4),
                          (0,-end+1),(-2,-end+4)],lambda x,y:w+2.55+.136*y,
                          2.4,"Ceramic" if flank<0 else "Titanium",part,.32)
            panel.rotation_euler.z = flank*sign*math.pi/2
        for h in (12,14,16):
            vent = plate("Sleeve vent",[(-2,-h),(2,-h-1),(2,-h-2),(-2,-h-1)],
                         lambda x,y:w+2.88+.136*y,.64,"Carbon",part,.12)
            vent.rotation_euler.z = sign*math.pi/2
        plate("Bracer ridge",[(-3,-12),(0,-10),(3,-12),(2,-end+3),(0,-end+1),
              (-2,-end+3)],lambda x,y:w+1.93+.108*y,1.6,"Titanium",part,.24)
        return part
    # A tapered wrap leaves the knee free to rotate. The split front
    # follows the ridge, with a dark channel showing between the faces.
    upper = name == "Thigh"
    end = length-6
    casing("Leg wrap",[(-3,.77*w,.8*w),(-9,1.05*w,w),(-15,w,.96*w),
                       (-end,.79*w,.78*w)],"Aubergine",part,.38)
    casing("Leg seal",[(-end+2,.84*w,.84*w),(-end,.82*w,.81*w),
                       (-end-1,.76*w,.75*w)],"Ceramic",part,.18)
    for flank in (-1,1):
        plate("Leg facet",[(.24,-6),(.72*w,-9),(.54*w,3-end),(.24,-end)],
              lambda x,y:w+2.25+.068*y-.39*x,3.2,
              "Violet" if upper else "Titanium",part,.25,flank)
        plate("Inset rib",[(1.15,-16),(3.25,-17),(2.6,5-end),(1.15,4-end)],
              lambda x,y:w+2.56+.068*y-.39*x,.64,
              "Palladium" if upper else "Ceramic",part,.11,flank)
        rail = plate("Leg rail",[(-3,-10),(0,-7),(3,-10),(2,4-end),(0,1-end),(-2,4-end)],
                     lambda x,y:w+2.06+.106*y,2.4,"Ceramic",part,.26)
        rail.rotation_euler.z = flank*math.pi/2
    for h, mat in [(9,"Palladium"),(12,"Brass")]:
        for flank in (-1,1):
            plate("Leg chevron",[(.12,-h-2),(.8*w,-h),(.8*w,-h-1.42),(.12,-h-3.42)],
                  lambda x,y:w+2.54+.068*y-.39*x,1.6,mat,part,.14,flank)
    return part


def wrist_trim(forearm):
    # Keep the moving palm clear of the fixed, fluted cuff. A broken
    # brushed band catches the light as the hand rises to the receiver.
    disc("Cuff reveal",(0,-27.12,0),6.99,.74,"Carbon",forearm,"up",.08)
    disc("Cuff piping",(0,-27.09,0),7.04,.27,"Brass",forearm,"up",.05)
    disc("Cuff lip",(0,-30.03,0),6.97,.38,"Palladium",forearm,"up",.07)
    for i in range(12):
        scale = plate("Cuff scale",[(-1.54,-27.69),(1.05,-27.69),(1.54,-28.18),
                      (1.54,-29.64),(-1.06,-29.64),(-1.54,-29.16)],
                      lambda x,y:7.02,.52,"Violet" if i%3==0 else "Ceramic",forearm,.10)
        scale.rotation_euler.z = i*math.tau/12
    # Inset and twin slashes follow the existing tapered bracer ridge.
    plate("Bracer recess",[(-1.57,-13),(0,-11.9),(1.57,-13),(1.25,-20),
          (0,-21.5),(-1.25,-20)],lambda x,y:10.54+.108*y,.34,"Carbon",forearm,.10)
    for y in (-14,-16):
        plate("Bracer flash",[(-1.18,y),(1.18,y-.82),(1.18,y-1.6),(-1.18,y-.78)],
              lambda x,y:10.65+.108*y,.24,"Brass",forearm,.06)


def gauntlet(forearm, side):
    suffix = "L" if side > 0 else "R"
    original = set(forearm.children)

    def layer(name, outline, front, depth, material, bevel=.22):
        return plate(name,outline,lambda x,y:front,depth,material,forearm,bevel,side)

    def hinge(name, centre, part):
        joint = pivot(name+suffix,forearm)
        joint.location = centre
        part.parent = joint
        part.location -= centre
        return joint

    layer("Gauntlet",[(-3,-33),(3,-33),(5.5,-36),(5.4,-42),(3,-44),
                      (-2,-43),(-4,-39)],5.15,10.6,"Ceramic",.53)
    shell = plate("Hand shield",[(-4,-34),(3.8,-34),(5.5,-37),(5,-42),
                                 (0,-44),(-4.8,-42),(-5.3,-37)],
                  lambda x,y:6.11,2.4,"Aubergine",forearm,.48)
    shell.rotation_euler.z = side*math.pi/2
    for i in range(3):
        y = -36.1-i*1.94
        trim = plate("Hand rib",[(-3.9,y),(3.9,y),(3.4,y-1),(0,y-1.6),(-3.5,y-1)],
                     lambda x,y:6.39,.6,"Titanium" if i==0 else "Violet",forearm,.14)
        trim.rotation_euler.z = side*math.pi/2
    # Stagger the four knuckles, then fold the plated tips under the palm.
    for j,length in enumerate((.52,1.35,1.72,1.18)):
        z = -4.11+j*2.7
        y = -44.9-length
        layer("Proximal finger",[(1.7,-41),(4.86,-41),(5.26,y+.6),(3.4,y-.6),
                                (1.38,y+.8)],z+1.23,2.46,"Titanium",.35)
        disc("Knuckle",(side*3.13,y,z),1.46,2.56,"Carbon",forearm,"front",.16)
        digit = layer("Curled digit",[(3.65,y+.32),(3.57,y-1.61),(-.78,y-2.32),
                              (-2.14,y-.16),(-1.61,y+.86)],z+1.21,2.42,"Aubergine",.31)
        pad = layer("Finger pad",[(-.78,y-1.92),(-2.51,y-.89),(-3.31,y+2.64),
                            (-1.09,y+3.46),(.17,y+.66)],z+1.10,2.2,"Ceramic",.24)
        root = hinge(f"Digit{j}",point(side*3.13,y,z),digit)
        tip = hinge(f"Tip{j}",point(-side*1.14,y-.58,z),pad)
        tip.parent = root
        tip.location -= root.location
        # Accent the distal plates in joint space so the narrow inlays
        # fold with the fingers instead of sliding across the palm.
        inset = layer("Digit inlay",[(3.18,y-.52),(3.10,y-1.25),(-.58,y-1.88),
                      (-1.10,y-1.12)],z+1.29,.21,"Palladium",.065)
        inset.parent = root
        inset.location -= root.location
        # The exposed face runs from (.17,.66) to (-1.09,3.46)
        # in pad space. Leave the contact edge against the receiver bare.
        rim = [(.40,-.64),(1.98,-.64),(2.32,-.28),(2.32,.64),(.40,.64)]
        vertices = [point(side*(.17-.45*h+d),y+.66+h,z+w)
                    for d in (.10,-.18) for h,w in rim]
        faces = [list(range(5)),list(range(5,10))]
        faces.extend((k,(k+1)%5,(k+1)%5+5,k+5) for k in range(5))
        pad_trim = solid("Pad trim",vertices,faces,"Titanium",forearm,.075)
        pad_trim.parent = tip
        pad_trim.location -= root.location + tip.location
    layer("Thumb base",[(-.45,-35.8),(-4.54,-36.4),(-6.42,-40.46),
                        (-4.2,-42),(-.28,-39)],5.93,4.52,"Titanium",.51)
    disc("Thumb hinge",(-4.82*side,-40.56,4.1),1.6,3.8,"Carbon",forearm)
    thumb = layer("Thumb cap",[(-6.29,-40.31),(-3.63,-40.4),(-1.47,-44.12),
                       (-3.22,-45.63),(-5.76,-44.07)],6.26,3.23,"Violet",.38)
    hinge("Thumb",point(-4.82*side,-40.56,4.1),thumb)
    palm = pivot("Palm"+suffix,forearm,-.32)
    for piece in set(forearm.children) - original - {palm}:
        piece.parent = palm
        piece.location -= palm.location


for s, side in [(-1,"R"),(1,"L")]:
    thigh = segment("Thigh",hips,s*15,0,37.6,9.7,side)
    shin = segment("Shin",thigh,0,-37.6,36,8.8,side)
    disc("Kneecap",(0,0,7),7.2,6,"Titanium",shin,"front",.8)
    disc("Knee inset",(0,0,10),4.8,1,"Carbon",shin)
    plate("Patella guard",[(-5,2),(0,4),(5,2),(4,-2),(0,-5),(-4,-2)],
          lambda x,y:11.5+.09*y,2,"Aubergine",shin,.36)
    plate("Patella mark",[(-3,1),(0,0),(3,1),(3,-.25),(0,-1.45),(-3,-.25)],
          lambda x,y:11.86+.09*y,.86,"Brass",shin,.1)
    foot = pivot("Foot"+side,shin,-.36)
    plate("Tread",[(-10,-6.4),(10,-6.4),(10,-3),(-10,-3)],
          lambda x,y:18,27,"Carbon",foot,.58)
    plate("Boot shell",[(-10,-3),(10,-3),(7,4),(-7,4)],
          lambda x,y:16-.48*y,24,"Ceramic",foot,.76)
    for flank in (-1,1):
        plate("Toe guard",[(.2,-3),(9.7,-3),(8,1),(5,2),(.2,2)],
              lambda x,y:18-.48*y-.21*x,5,"Titanium",foot,.38,flank)
    for x in (-7.5,-2.5,2.5,7.5):
        plate("Sole tooth",[(x-2,-6.4),(x+2,-6.4),(x+2,-4),(x-2,-4)],
              lambda x,y:18.65,1.4,"Ceramic",foot,.18)
    arm = segment("Arm",body,s*34,-22,35,7.9,side)
    # Floating shoulder armour rotates with the upper arm around its axle.
    plate("Epaulette", [(-6,4),(-2,9),(5,8),(10,3),(9,-7),(4,-11),(-4,-7)],
          lambda x,y:10-.23*x-.06*y,17,"Aubergine",arm,.74,s)
    def cap(label, outline, lift, depth, mat):
        # Bend the facing onto the upper chamfer, in arm-local space.
        verts = [point(s*(7.5+(u+h)*.7071),5.5+(h-u)*.7071,v)
                 for h in (lift,lift-depth) for u,v in outline]
        n = len(outline)
        faces = [list(range(n)), list(range(n,2*n))]
        for i in range(n):
            j = (i+1)%n
            faces.append((i,j,n+j,n+i))
        solid(label,verts,faces,mat,arm,.105)

    cap("Cap seal",[(-2.6,-6.8),(2.6,-6.8),(2.6,4.6),(1.2,6.1),(-2.6,6.1)],.32,.68,"Carbon")
    cap("Cap facing",[(-2.31,-6.4),(2.27,-6.4),(2.27,4.4),(1,5.7),(-2.31,5.7)],.61,.62,"Ceramic")
    for z in (-4.8,-3.1,-1.4,.3):
        cap("Cap fin",[(-1.83,z),(1.76,z+.58),(1.76,z+1.23),(-1.83,z+.65)],.83,.41,"Titanium")
    cap("Cap accent",[(-1.86,3.8),(1.56,4.33),(.78,5.23),(-1.86,5.23)],.78,.44,"Brass")
    plate("Shoulder guard", [(-5,3),(-1,8),(5,7),(9,2),(8,-5),(3,-8),(-4,-5)],
          lambda x,y:11-.23*x-.06*y,2,"Brass",arm,.45,s)
    plate("Shoulder inset", [(-4,3),(-1,7),(3,6),(6,2),(4,1),(1,4)],
          lambda x,y:11.42-.23*x-.06*y,1,"Titanium",arm,.15,s)
    # Break the ochre shell into a service hatch and an outer return.
    for label, outline, front, mat in [
        ("Guard seal", [(-3.3,1.9),(1,3.2),(3.8,.18),(7,1.6),(6.7,-1.7),
                        (2.1,-3.18),(-3.1,-1.34)],11.24,"Carbon"),
        ("Guard hatch", [(-2.95,1.5),(.86,2.77),(3.7,-.31),(6.61,1),
                         (6.28,-1.39),(2.14,-2.74),(-2.78,-1.03)],11.53,"Aubergine"),
        ("Guard sill", [(-3.7,-3.6),(3,-5.85),(7.5,-4),(3.1,-7.12)],
         11.31,"Ceramic")]:
        plate(label,outline,lambda x,y:front-.23*x-.06*y,.72,mat,arm,.105,s)
    for j in range(3):
        x = -.96 + j*1.03
        plate("Guard tally",[(x,1.27),(x+.57,1.07),(x-.03,-.73),(x-.58,-.54)],
              lambda x,y:11.67-.23*x-.06*y,.28,"Brass" if j == 0 else "Titanium",arm,.052,s)
    for x,y in [(6,-3),(-2,-3)]:
        screw(x*s,y,11.06-.23*x-.06*y,arm)
    # Nested sleeves carry the elbow beyond the upper shell in a deep
    # fold. Each extends 51 mm and retains 9 mm of overlap at full travel.
    disc("Elbow seat",(0,-35,0),4.8,6.6,"Ceramic",arm)
    for i, mat in enumerate(["Carbon", "Titanium", "Brass"]):
        disc(f"Slide{i}{side}",(0,-35,0),4.25-.64*i,6,mat,arm)
    forearm = segment("Forearm",arm,0,-35,31,8.5,side)
    disc("Cuff",(0,-28,0),6.9,5,"Titanium",forearm,"up",.44)
    disc("Wrist",(0,-32,0),5,7,"Carbon",forearm,"up",.62)
    wrist_trim(forearm)
    gauntlet(forearm,s)

def dorsal_armour():
    # Reverse the extrusion so the exposed face is on the back of the
    # local chassis. All dimensions below are in centimetres.
    def back(label, shape, z, depth, mat, parent, side=1, bevel=.16, slope=0):
        plate(label,shape,lambda x,y:-z+slope*x+depth,depth,mat,parent,bevel,side)

    back("Dorsal keel",[(-5,-17),(5,-17),(7,-23),(4,-33),(0,-35),(-4,-33),(-7,-23)],
         13.9,14.4,"Carbon",body,bevel=.58)
    for i in range(4):
        y = -17.3-3.98*i
        w = 4.45-.36*i
        back("Keel scale",[(-w,y),(w,y),(w-.6,y-2.7),(0,y-3.8),(.6-w,y-2.7)],
             15.1-.19*i,1.8,"Titanium",body,bevel=.25)
        back("Keel inlay",[(-w+.55,y-.5),(w-.55,y-.5),(0,y-2.54)],
             15.34-.19*i,.58,"Brass" if i==0 else "Ceramic",body,bevel=.09)
    for s in (-1,1):
        # A stepped intake follows the trapezius, clear of the arm swing.
        back("Scapula gasket",[(5,-19),(11,-13),(19,-10),(24,-13),(26,-19),
             (20,-23),(15,-32),(7,-34)],15.8,9.4,"Carbon",body,s,.46,.115)
        back("Scapula shell",[(6,-19),(11,-13.6),(18.7,-10.8),(23.6,-13.6),
             (25,-18.5),(19,-22.3),(14.6,-31.2),(8,-33)],16.65,2.1,"Aubergine",body,s,.38,.115)
        back("Scapula rim",[(7,-19),(11.6,-14),(18.8,-11.3),(23,-14),
             (24,-17),(18.7,-14.5),(12,-17),(8,-23)],17.3,1.35,
             "Violet" if s<0 else "Palladium",body,s,.2,.115)
        back("Dorsal recess",[(9,-21),(12,-17.8),(18.8,-15.3),(21,-17.2),
             (14,-27.5),(9,-29)],17.12,1.1,"Carbon",body,s,.19,.115)
        for i in range(5):
            x,y = 19.8-1.42*i,-16.3-2.1*i
            back("Dorsal louvre",[(10,y-4),(x,y),(x-.8,y-1.48),(10,y-5.22)],
                 17.86,1.28,"Titanium" if i != 3 else "Brass",body,s,.13,.115)
        for x,y in [(18.4,-12.86),(11.7,-15.7),(11.6,-30)]:
            disc("Dorsal bolt",(s*x,y,-17.36+.115*x),.57,.55,"Ceramic",body)
            disc("Dorsal stud",(s*x,y,-17.68+.115*x),.28,.21,"Palladium",body)
        back("Occipital panel",[(.36,8.2),(4,7.8),(7.7,5.3),(7.8,-.4),
             (4,-7.2),(.36,-8.7)],9,2.9,"Ceramic",head,s,.31,.12)
        back("Occipital stripe",[(1.26,7.3),(3.75,7.3),(3.36,.1),(1.2,-2.5)],
             9.43,1.3,"Violet" if s<0 else "Palladium",head,s,.12,.12)
        for i in range(3):
            y = -2.7-1.27*i
            back("Nape slot",[(1,y),(5.4-.54*i,y+1.6),(5-.54*i,y+.67),(1,y-.74)],
                 9.32,.71,"Carbon",head,s,.075,.12)
        # Back of the moving shoulder. Follow the same oblique plane
        # as the epaulette so the rim remains seated at both ends.
        arm = bpy.data.objects["ArmL" if s>0 else "ArmR"]
        def shoulder(label, outline, lift, mat):
            plate(label,outline,lambda x,y:-7-.23*x-.06*y-lift+1.23,
                  1.23,mat,arm,.145,s)
        shoulder("Rear shoulder seal",[(-4,3),(-1,7.8),(4.5,6.8),(9,2.4),
                 (8.4,-5.7),(4.8,-7),(-2.2,-4)],.78,"Carbon")
        shoulder("Rear shoulder plate",[(-3.3,2.9),(-.7,7),(4.3,6.1),(8.3,2.1),
                 (7.7,-5.2),(5,-6.2),(-1.6,-3.6)],1.35,"Violet")
        shoulder("Rear shoulder chevron",[(-1,4.7),(.1,6.1),(4.1,5.3),(7.7,1.8),
                 (7.5,-.4),(3.4,3.8)],1.81,"Brass")
        shoulder("Rear shoulder recess",[(.16,2.1),(3.2,2.7),(6.56,-.63),
                 (6.14,-4.59),(.41,-2.36)],1.62,"Ceramic")
        for i in range(3):
            x = 1.03+1.52*i
            shoulder("Rear shoulder rib",[(x,1.3-.45*i),(x+.84,.96-.45*i),
                     (x+1.33,-2.15-.48*i),(x+.53,-1.85-.48*i)],1.94,"Titanium")
        for parent, stop in [(arm,28),(bpy.data.objects["ForearmL" if s>0 else "ForearmR"],24)]:
            for label, width, reach, mat in [("Rear sleeve",3.3,10.48,"Ceramic"),
                                             ("Rear tendon",1.24,10.93,"Titanium")]:
                plate(label,[(-width,-13),(0,-11),(width,-13),(.65*width,-stop+2),
                             (0,-stop),(-.65*width,-stop+2)],
                      lambda x,y:-reach-.104*y+2.25,2.25,mat,parent,.21,s)
        forearm = bpy.data.objects["ForearmL" if s>0 else "ForearmR"]
        for y in (-15,-17,-19):
            plate("Tendon mark",[(-.68,y),(.68,y-.52),(.68,y-1.19),(-.68,y-.67)],
                  lambda x,y:-11.06-.104*y+.32,.32,"Brass",forearm,.058,s)
        for j in range(4):
            h = 11+6*j
            back("Lumbar lamella",[(.38,h+4.9),(14+.43*j,h+4.9),(12,h+1.6),(.38,h-.42)],
                 16.4,5.6,"Aubergine",hips,s,.25,.23)
            back("Lumbar edge",[(.9,h+1.55),(12,h+3.1),(11.45,h+2.2),(.9,h+.5)],
                 16.83,1,"Titanium",hips,s,.1,.23)
        back("Sacral plate",[(.4,8.9),(17,8.9),(15,-2),(6,-9),(.4,-8)],
             14.6,4.3,"Ceramic",hips,s,.43,.135)
        back("Sacral return",[(1.2,6.6),(15,6.6),(13.2,1.2),(6.1,-5.7),(1.2,-4.7)],
             15.18,1.45,"Violet",hips,s,.21,.135)
        back("Belt clasp",[(2,5),(12,5),(10,3),(2,3)],15.64,.95,"Brass",hips,s,.12,.135)


dorsal_armour()


def fit_mask():
    # Apply the same temple width to the shell and the centres of the
    # circular fittings. Narrow the jaw further, keeping its sliding pivot.
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.parent not in (head, jaw):
            continue
        if obj.location.length > .00001:
            obj.location.x *= .92
            continue
        for vertex in obj.data.vertices:
            cheek = max(0., min(1., (-vertex.co.z-.015)/.08))
            vertex.co.x *= .92-.109*cheek*cheek*(3-2*cheek)


def foundry_shell():
    # Keep the actuator travel and the full limb hierarchy of the combat rig.
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        name = obj.name.split(".")[0]
        if name in {"Aerial", "Inlay", "Slat", "Brow insert"}:
            bpy.data.objects.remove(obj, do_unlink=True)
            continue
        if name in {"Clavicle ridge","Pauldron","Guard shell","Lid","Infraorbital","Crown arch","Chin brace"}:
            obj.data.materials[0] = palette["Ochre enamel"]
        if name == "Optic":
            bpy.data.objects.remove(obj, do_unlink=True)
        if name.startswith("Audio"):
            obj.location.x *= .953
            obj.location.z = .023 + (obj.location.z-.023)*.83
            obj.scale *= .83
            if name == "Audio":
                obj.data.materials[0] = palette["Brass"]
    for mat in ("Violet","Palladium","Aubergine","Titanium"):
        shade = {"Violet":.042,"Palladium":.071,"Aubergine":.019,"Titanium":.135}[mat]
        palette[mat].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (shade,shade*.95,shade*.86,1)
    for side in (-1,1):
        def panel(name, shape, front, material, parent=head):
            plate(name,shape,front,.46,material,parent,.085,side)
        # Elliptical inset with a small coaxial emitter inside a tinted lens.
        ring = [(3.68+2.01*math.cos(t), .08+.73*math.cos(t)+.84*math.sin(t))
                for t in (i*math.tau/32 for i in range(32))]
        plate("Lens housing",[(3.68+(x-3.68)*1.21,.08+(y-.08)*1.27) for x,y in ring],
              lambda x,y:12.33-.41*x,.58,"Carbon",head,.074,side)
        lens = plate("Optic",ring,lambda x,y:12.42-.41*x,.21,"Lens",head,.05,side)
        uv = lens.data.uv_layers.new(name="Emitter")
        for loop in lens.data.loops:
            pos = lens.data.vertices[loop.vertex_index].co
            dx = abs(pos.x)*100-3.68
            uv.data[loop.index].uv = (.5+dx/4.02,.5+(pos.z*100-.08-.363*dx)/1.68)
        panel("Amber crown rail",[(1.48,12.5),(3.48,12.24),(3.34,6.6),
              (2.37,1.26),(1.24,.88),(1.64,6.93)],
              lambda x,y:11.81-.36*x-.30*y,"Ochre enamel")
        panel("Temple blade",[(5.24,10.5),(6.1,9.9),(7.7,6.74),(7.3,3.8),(6.68,3.36)],
              lambda x,y:11.64-.36*x-.30*y,"Brass")
        for i in range(4):
            y=3.1+i*2.35
            disc("Rail rivet",(side*(2.18+.1*i),y,11.07-.3*y),.119,.16,"Carbon",head,"front",.025)
        panel("Muzzle strut",[(.25,-1.34),(.89,-1.71),(.75,-4.76),(.34,-5.47)],
              lambda x,y:13.12-.60*x+.14*y,"Brass")
        panel("Amber jaw",[(3.24,-4.05),(5.42,-2.36),(4.62,-4.93),(3.14,-6.79)],
              lambda x,y:13.13-.45*x+.14*y,"Ochre enamel",jaw)
        panel("Shoulder casing",[(17,-15),(19,-11.8),(26,-17),(24,-19.2)],
              lambda x,y:13.28-.17*x-.06*y,"Ochre enamel",body)
        for k in range(4):
            x=.32+k*.53
            panel("Grille tooth",[(x,-6.72),(x+.36,-6.68),(x+.32,-7.65),(x,-7.75)],
                  lambda x,y:12.81-.32*x+.13*y,"Titanium",jaw)
    plate("Amber chin",[(-1.51,-9.6),(1.51,-9.6),(1.35,-11.67),(-1.35,-11.67)],
          lambda x,y:13.1+.19*y,.84,"Ochre enamel",jaw,.21)


if variant == ["robot01"]:
    foundry_shell()
elif variant:
    sys.path.insert(0,str(Path(__file__).parent))
    from studio_robot_shells import build
    build(variant[0],head,jaw,body,palette,plate,disc)
fit_mask()


def bake_finish():
    # Work on the evaluated export only. Keep the bevel stacks editable
    # in the saved Blender source. A temporary second slot tags the bevels.
    groups = {}
    for obj in bpy.context.scene.objects:
        if obj.type != "MESH" or obj.data.materials[0].name in ("Reactor", "Lens"):
            continue
        edge = obj.modifiers.get("Machined bevel")
        if edge:
            obj.data.materials.append(palette["Carbon"])
            edge.material = 1
        groups.setdefault(obj.parent, []).append(obj)
    graph = bpy.context.evaluated_depsgraph_get()
    for pieces in groups.values():
        # Only siblings share a rigid transform. Never bake the moving
        # shadow of the jaw into the helmet, or the arm into the torso.
        points, polygons = [], []
        for obj in pieces:
            evaluated = obj.evaluated_get(graph)
            mesh = bpy.data.meshes.new_from_object(evaluated, depsgraph=graph)
            obj.modifiers.clear()
            obj.data = mesh
            offset = len(points)
            points.extend(obj.matrix_local @ v.co for v in mesh.vertices)
            polygons.extend(tuple(offset+i for i in p.vertices) for p in mesh.polygons)
        tree = BVHTree.FromPolygons(points, polygons)
        for obj in pieces:
            mesh = obj.data
            transform = obj.matrix_local
            rotation = transform.to_3x3()
            light = []
            for v in mesh.vertices:
                n = (rotation @ v.normal).normalized()
                u = n.orthogonal().normalized()
                w = n.cross(u)
                start = transform @ v.co + .00035*n
                blocked = 0.
                for i in range(8):
                    h = math.sqrt((i+.5)/8)
                    d = h*n + math.sqrt(1-h*h)*(math.cos(2.4*i)*u+math.sin(2.4*i)*w)
                    distance = tree.ray_cast(start,d,.024)[3]
                    if distance is not None:
                        blocked += 1-distance/.024
                light.append(1-.8*blocked/8)
            data = mesh.color_attributes.new(name="Exposure", type="BYTE_COLOR", domain="CORNER")
            mesh.color_attributes.active_color = data
            # Keep each piece's brushed grain and pitting attached to it
            # across animation, camera cuts and changes in draw order.
            grain = (zlib.crc32(obj.name.encode("utf8")) % 251 + 2)/255
            for poly in mesh.polygons:
                bevel = float(poly.material_index == 1)
                for i in poly.loop_indices:
                    data.data[i].color = (light[mesh.loops[i].vertex_index],bevel,grain,1)
                poly.material_index = 0
            if len(mesh.materials) > 1:
                mesh.materials.pop(index=1)


bpy.ops.wm.save_as_mainfile(filepath=str(studio/(variant[0].capitalize()+".blend" if variant else "Wraith-7.blend")))
bake_finish()
bpy.ops.export_scene.gltf(filepath=str(output/(variant[0]+"_studio.glb" if variant else "wraith_studio.glb")),export_apply=True,
                          export_vertex_color="ACTIVE",export_animations=False,export_yup=True)
