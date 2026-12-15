"""Blender 4.5. Run from repository root with -- <editable output folder>."""
import math
import sys
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
studio = Path(sys.argv[sys.argv.index("--") + 1])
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
finish("Lens", (.92,.012,.25), .05)
finish("Reactor", (1,.45,.026), .05)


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

for s in (-1,1):
    def facet(label, points, z, slope, mat, tilt=0, thickness=.75, parent=head, bevel=.13):
        return plate(label,points,lambda x,y:z-slope*x-tilt*y,thickness,mat,parent,bevel,s)

    facet("Crown",[(1.48,12.5),(4.5,12.1),(7.7,8),(8.2,4.2),(6.1,1.9),
                   (1.1,.35)],11.25,.36,"Violet",.30,6)
    facet("Inlay",[(1.72,12.5),(3,12.4),(2.3,3.8),(1.53,2.1)],
          11.41,.36,"Titanium",.30,.3,bevel=.055)
    facet("Brow insert",[(3.2,9.3),(4.33,9.32),(6.44,6.8),(6.5,4.3),(2.74,2.4)],
          11.46,.36,"Aubergine",.30,.3,bevel=.07)
    for i in range(3):
        y = 4.0+.73*i
        facet("Slat",[(3.1,y),(5.8,y+.88),(5.78,y+1.16),(3.1,y+.28)],
              11.58,.36,"Violet",.30,.22,bevel=.05)
    facet("Temple",[(4.9,12.1),(8.1,10),(9.7,4.8),(8.1,2.1),(7.6,8.0)],
          10.1,.38,"Titanium",.29,6)
    facet("Visor gasket",[(.25,1.8),(7.2,4.3),(8.1,.4),(5,-4),(1,-3)],
          10.35,.41,"Carbon",0,6)
    facet("Eyebrow",[(.38,.83),(6.9,3.85),(7.8,2.6),(1,.07)],
          11.38,.41,"Aubergine")
    facet("Optic",[(.82,-.18),(6.65,2.25),(5.45,.31),(1.85,-1.02)],
          11.42,.41,"Lens",thickness=.4,bevel=.09)
    facet("Cheek",[(7.9,1.85),(8.05,-2.8),(4,-9.6),(3,-5.7)],
          10.72,.4,"Titanium",-.12,4)
    facet("Malar",[(6.71,.55),(5.2,-4.8),(2.8,-8.8),(.2,-8.4),(.2,-2.6)],
          11.62,.45,"Violet",-.14,4)
    facet("Jaw rail",[(6.95,-.8),(7.05,-2.5),(3.26,-9.7),(3.61,-6.5)],
          11.67,.43,"Brass",-.12,.6,jaw)
    for i in range(4):
        x,y = 5.85-.62*i,-1.9-1.11*i
        facet("Cheek vent",[(x,y),(x+.51,y-.27),(x+.24,y-.79),(x-.24,y-.48)],
              12.25,.43,"Carbon",-.12,.4,jaw,.04)
    for x,y in [(2.4,9.7),(6.2,6.6),(4.2,2.95)]:
        screw(x*s,y,11.44-.36*x-.30*y)
    for x,r,d,mat in [(8.6,5.1,2.2,"Aubergine"),(10,4.7,.9,"Titanium"),
                      (10.6,4,.8,"Carbon"),(11,3.2,.6,"Violet"),(11.45,1.7,.45,"Titanium")]:
        disc("Audio",(s*x,2.3,-.4),r,d,mat,head,"side")
    disc("Aerial",(s*6,11.5,-2),.36,5.3,"Carbon",head,"up")
    for i in range(3):
        conduit("Collar loom", [(s*(12+i),-18,3),(s*(9+i),-12+i*.45,1),
                               (s*(6.3+i),-10+i*.52,3),(s*(5.3+i),-13,6),
                               (s*(4+i),-19,10)], .46, ("Carbon","Brass","Carbon")[i])
    # Collared torso with interlocking armour panels.
    facet("Shoulder",[(6,-23),(11,-13),(19,-9),(25,-11),(32,-20),(31,-38),
                      (4,-39)],10.6,.18,"Carbon",.08,18,body,.8)
    facet("Pauldron",[(14,-17),(18,-10),(24,-11),(31,-19),(27,-23),(20,-23)],
          11.8,.17,"Titanium",.06,9,body,.46)
    facet("Shoulder stripe",[(21,-11),(23,-11.3),(30,-19),(28,-20)],
          12.1,.17,"Brass",.06,1,body)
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
    for i in range(3):
        x = 1.05+i*.88
        facet("Collar slot",[(x,-18),(x+.54,-18),(x+.24,-21),(x-.3,-21)],
              15.4,0,"Brass",0,1,body,.08)
    facet("Mantle",[(4,-25),(11,-13),(18,-10),(14,-20),(7,-29)],
          16.4,.28,"Titanium",.03,4,body,.33)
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
    facet("Warning band",[(13,-14),(13.5,-13.7),(14.6,-14.5),(14.4,-15.08)],
          16.58,.28,"Brass",.03,.32,body,.05)
    for x,y in [(12,-16),(8,-23),(13,-19)]:
        screw(x*s,y,16.51-.28*x-.03*y,body)
    for r,z,mat in [(2,14,"Carbon"),(1.38,14.4,"Titanium"),(.94,14.7,"Carbon")]:
        disc("Collar pivot",(s*10.6,-19.5,z),r,.6,mat,body)

plate("Nose",[(-1.6,-1.6),(0,.4),(1.6,-1.6),(.98,-6),(-.98,-6)],
      lambda x,y:11.83+.12*y,2,"Aubergine")
plate("Chin",[(-3.2,-7.2),(3.2,-7.2),(2.31,-11.2),(0,-12.1),(-2.31,-11.2)],
      lambda x,y:13+.35*y,5,"Carbon",jaw)
for y in (-7.7,-8.9,-10.1):
    plate("Jaw grille",[(-2,y),(2,y),(1.72,y-.61),(-1.72,y-.61)],
          lambda x,y:13.21+.35*y,.5,"Titanium",jaw,.08)
plate("Sternum",[(-4,-17),(4,-17),(6,-24),(4,-33),(-4,-33),(-6,-24)],
      lambda x,y:15,15,"Carbon",body,.5)
for r,z,mat in [(5.2,15,"Brass"),(4.5,15.7,"Carbon"),(3.9,16.2,"Titanium"),
                (3.3,16.7,"Carbon"),(2.65,17,"Brass"),(2.12,17.35,"Reactor")]:
    disc("Core",(0,-25,z),r,.85,mat,body)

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
for i in range(4):
    plate("Abdominal shield",[(-13,15+6*i),(13,15+6*i),(11,11+6*i),
          (0,8+6*i),(-11,11+6*i)],lambda x,y:14.3,6,"Aubergine",hips,.52)


def segment(name, parent, x, y, length, radius, side):
    part = pivot(name+side,parent)
    part.location = point(x,y,0)
    w = radius
    disc("Axle",(0,0,0),w*.8,2*w,"Carbon",part,"side",.45)
    disc("Bearing",(0,0,0),w*.58,2*w+.8,"Titanium",part,"side",.28)
    disc("Housing",(0,-length*.5,0),w*.74,length,"Carbon",part,"up",.6)
    plate("Shell",[(-w,-5),(-w*.68,-2),(w*.68,-2),(w,-5),
                   (.78*w,5-length),(0,2-length),(-.78*w,5-length)],
          lambda x,y:w+.045*y,w*1.6,"Aubergine",part,.71)
    plate("Chamfer",[(-w*.75,-7),(0,-4),(.75*w,-7),(.56*w,9-length),
                     (0,5-length),(-.56*w,9-length)],
          lambda x,y:w+.62+.045*y,1.8,"Violet" if name in ("Arm","Thigh") else "Titanium",part,.34)
    for h, mat in [(7,"Titanium"),(10,"Brass")]:
        plate("Chevron",[(-.8*w,-h),(0,-h-2),(.8*w,-h),(.8*w,-h-1.42),
                         (0,-h-3.42),(-.8*w,-h-1.42)],
              lambda x,y:w+1.04+.045*y,1.2,mat,part,.14)
    return part


for s, side in [(-1,"R"),(1,"L")]:
    thigh = segment("Thigh",hips,s*15,0,37.6,9.7,side)
    shin = segment("Shin",thigh,0,-37.6,36,8.8,side)
    disc("Kneecap",(0,0,7),7.2,6,"Titanium",shin,"front",.8)
    disc("Knee inset",(0,0,10),4.8,1,"Carbon",shin)
    foot = pivot("Foot"+side,shin,-.36)
    plate("Tread",[(-10,-6.4),(10,-6.4),(10,-3),(-10,-3)],
          lambda x,y:18,27,"Carbon",foot,.58)
    plate("Toe cap",[(-10,-3),(10,-3),(7,4),(-7,4)],
          lambda x,y:16-.48*y,24,"Titanium",foot,.76)
    arm = segment("Arm",body,s*34,-22,35,7.9,side)
    # Floating shoulder armour rotates with the upper arm around its axle.
    plate("Epaulette", [(-6,4),(-2,9),(5,8),(10,3),(9,-7),(4,-11),(-4,-7)],
          lambda x,y:10-.23*x-.06*y,17,"Aubergine",arm,.74,s)
    plate("Shoulder guard", [(-5,3),(-1,8),(5,7),(9,2),(8,-5),(3,-8),(-4,-5)],
          lambda x,y:11-.23*x-.06*y,2,"Brass",arm,.45,s)
    plate("Shoulder inset", [(-4,3),(-1,7),(3,6),(6,2),(4,1),(1,4)],
          lambda x,y:11.42-.23*x-.06*y,1,"Titanium",arm,.15,s)
    for x,y in [(6,-3),(-2,-3)]:
        screw(x*s,y,11.06-.23*x-.06*y,arm)
    forearm = segment("Forearm",arm,0,-35,31,8.5,side)
    disc("Cuff",(0,-28,0),8.6,5,"Titanium",forearm,"up",.44)
    disc("Wrist",(0,-32,0),5,7,"Carbon",forearm,"up",.62)
    plate("Gauntlet",[(-5,-33),(5,-33),(6,-42),(-5,-43)],
          lambda x,y:5,11,"Aubergine",forearm,.65)
    for j in range(4):
        disc("Knuckle",(0,-44,-4.2+2.8*j),1.32,7,"Titanium",forearm,"up",.34)

bpy.ops.wm.save_as_mainfile(filepath=str(studio/"Wraith-7.blend"))
bpy.ops.export_scene.gltf(filepath=str(output/"wraith_studio.glb"),export_apply=True,
                          export_animations=False,export_yup=True)
