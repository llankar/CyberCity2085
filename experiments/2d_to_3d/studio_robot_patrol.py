"""Arcade 10-13. Patrol helmets, jaw plates and load-bearing armour."""
import bpy


def shape_skull(profile, head, jaw):
    # Width, height and sweep above the receiver. Leave the rig and grille fixed.
    width, height, sweep, chin = {
        "robot14": (1.12, .98, -.08, 1.12),
        "robot15": (.89, 1.13, .12, .82),
        "robot16": (1.08, 1.16, .025, 1.15),
        "robot17": (1.02, .94, .16, .924),
        "robot18": (.957, 1.12, -.125, .87),
        "robot19": (.91, 1.01, -.17, .831),
        "robot10": (1.11, 1.07, .04, 1.17),
        "robot11": (.96, .91, -.13, .85),
        "robot12": (1.02, 1.17, .095, .94),
        "robot13": (.92, .83, -.23, .89),
    }[profile]
    bpy.context.view_layer.update()
    for part in (*head.children, *jaw.children):
        if part.type != "MESH" or part.name.startswith(("Audio", "Acoustic", "Ear plate")):
            continue
        transform = part.matrix_local.copy()
        local = transform.inverted()
        for v in part.data.vertices:
            p = transform @ v.co
            rise = max(0., p.z - .032)
            p.x *= 1 + (width-1)*min(1., rise/.065) + (chin-1)*min(1., max(0., -p.z/.082))
            p.z += rise*(height-1)
            p.y += sweep*rise
            v.co = local @ p
        part.data.update()


def fit_patrol(profile, side, head, jaw, body, panel, light, disc):
    arm = bpy.data.objects["ArmL" if side > 0 else "ArmR"]

    def shoulder(name, outline, paint, front=12.52, depth=1.64):
        panel(name,outline,paint,front,.23,.06,arm,depth)

    def chest(name, outline, paint, front=18.45, depth=2.3):
        panel(name,outline,paint,front,.23,-.017,body,depth)

    def brow(name, outline, paint, front=12.61):
        panel(name,outline,paint,front,.36,.30,depth=1.18)

    if profile == "robot10":
        brow("Rampart wedge",[(.06,12.58),(2.21,12.43),(2.73,9.12),(1.51,2.1),
                               (.94,.48),(.06,.48)],"Titanium")
        brow("Crimson skirt",[(4.14,11.98),(6.42,10.45),(8.39,5.51),(6.08,2.09),
                              (3.4,1.08),(5.12,6.18)],"Brass")
        for i in range(2):
            x=2.74+1.53*i
            brow("Intake",[(x,3.39),(x+.52,6.2),(x+1.11,6.68),(x+.55,3.63)],"Carbon",13.1)
        panel("Socket guard",[(.62,.36),(6.32,2.34),(4.36,-.94),(2.21,-.8)],"Brass",12.73)
        light("Optic ember",[(1.9,-.08),(3.36,.26),(4.29,.85)],.44,13.3)
        panel("Nose lock",[(.04,.45),(1.65,-1.03),(1.02,-4.47),(.04,-4.82)],
              "Titanium",13.82,.52,-.12,depth=1.8)
        panel("Muzzle brace",[(.12,-6.76),(2.62,-5.7),(5.13,-2.62),(6.59,-3.36),
                             (3.34,-8.25),(.12,-8.92)],"Violet",13.89,.41,-.16,jaw,1.38)
        for k in range(3):
            y=-5.15-k*1.67
            panel("Jaw step",[(0,y),(1.69,y+.19),(1.28,y-.61),(0,y-.8)],
                  "Titanium",14.29,.4,-.14,jaw)
        disc("Antenna mast",(side*8.46,10.1,-3.23),.63,10.24,"Titanium",head,"up")
        for y in (10,12,14):
            disc("Antenna sleeve",(side*8.46,y,-3.23),.78,1.34,"Carbon",head,"up")
        shoulder("Red ramp", [(-5,5),(2,10),(10,7),(12,1),(4,5),(-3,1)],"Brass")
        chest("Red mantle",[(9,-26),(15,-15),(19,-14),(13,-29),(7,-32)],"Palladium")
    elif profile == "robot11":
        brow("Orange spar",[(.92,12.66),(4.05,12.48),(3.01,5.13),(2.25,1.12),
                            (0,.68),(0,2.32),(1.14,3.81)],"Brass")
        brow("Ivory arch",[(3.9,12.49),(6.45,10.05),(8.1,4.32),(5.31,1.64),
                           (2.49,1.25)],"Violet")
        panel("Orbital shell",[(.11,1.04),(6.4,2.17),(5.23,-.83),(2.4,-1.08)],
              "Carbon",13.03)
        light("Optic aqua",[(1.05,.26),(3.16,.52),(4.51,1.06)],.5,13.42)
        panel("Snout",[(.05,.22),(1.1,-.38),(1.85,-3.23),(.23,-4.15)],
              "Violet",14.27,.41,-.13,depth=2)
        panel("Ivory cheek",[(1.71,-1.17),(5.52,-.27),(7.7,1.34),(6.19,-2.11),
                             (3.82,-3.3),(2.48,-6.44),(1,-6.62)],"Violet",13.8,.4,-.14,jaw,1.34)
        panel("Orange chin",[(0,-7.12),(2.17,-6.99),(3.68,-5.84),(2.43,-9.41),
                            (0,-9.53)],"Brass",14.07,.38,-.16,jaw,2.38)
        panel("Bearing seat",[(1.84,-7.39),(3.86,-3.49),(6.48,-2.61),(6.39,-5.09),
                              (3.44,-7.77)],"Titanium",13.39,.42,-.16,jaw,2.1)
        for r,z,mat in [(1.02,10.94,"Brass"),(.71,11.11,"Carbon"),(.38,11.25,"Titanium")]:
            disc("Jaw bearing",(side*5.09,-4.47,z),r,.29,mat,jaw)
        shoulder("Amber dome",[(-6,2),(-3,8),(3,10),(10,7),(12,-1),(7,3),(-1,4)],"Palladium")
        chest("Orange sash",[(5,-28),(17,-15),(21,-16),(9,-31)],"Brass")
        for k in range(3):
            x,y=8+k*3,-26+k*3.25
            chest("Sash vent",[(x,y),(x+.69,y+.73),(x+2.32,y-.81),(x+1.6,y-1.42)],"Carbon",18.81,.68)
    elif profile == "robot12":
        brow("Lilac shell",[(1.38,12.73),(5.09,12.1),(7.44,8.2),(5.04,3.4),
                            (1.56,1.07),(.09,.89)],"Violet")
        brow("Temple band",[(7.21,8.55),(8.21,6.91),(6.22,2.05),(1.42,.84),
                            (5.31,3.19)],"Palladium",12.99)
        for k in range(4):
            y=9.11-k*.72
            brow("Louvre",[(0,y),(1.27,y+.04),(1.21,y-.39),(0,y-.43)],"Carbon",13.17)
        light("Optic fuchsia",[(1.13,.14),(3.51,.7),(5.41,1.49)],.38,13.01)
        panel("Amethyst mask",[(.03,.22),(1.22,-.13),(2.73,-1.75),(2.38,-5.46),
                               (.03,-6.7)],"Violet",13.87,.39,-.15,depth=1.64)
        panel("Mandible rail",[(.06,-6.91),(2.96,-5.94),(6.98,-2.74),(6.31,-4.99),
                               (1.93,-8.42),(.06,-8.58)],"Palladium",13.89,.44,-.15,jaw)
        disc("Rear conduit",(side*6.86,8.65,-6.12),.59,9.4,"Carbon",head,"up")
        shoulder("Iris plate",[(-6,3),(-1,10),(6,10),(11,6),(10,2),(4,5),(-2,3)],"Violet")
        chest("Lilac yoke",[(4,-24),(13,-17),(20,-16),(16,-23),(7,-30)],"Violet")
    else:
        brow("Teal hood",[(0,12.59),(4.73,12.36),(8.21,6.55),(6.89,2.11),
                          (1.51,.63),(0,.5)],"Violet",13.68)
        brow("Gold rim",[(.09,.61),(6.99,2.34),(7.68,4.31),(7.66,1.67),
                         (1.04,-.17),(0,-.08)],"Brass",13.92)
        light("Optic horizon",[(0,.08),(2.77,.57),(6.76,1.72)],.31,14.57)
        panel("Long filter",[(.03,-.43),(3.51,-1.16),(2.07,-8.87),(.03,-9.71)],
              "Violet",13.77,.43,-.11,depth=2.19)
        for k in range(4):
            y=-3.03-k*1.33
            panel("Filter slit",[(.41,y),(1.04,y-.13),(.98,y-.94),(.4,y-.91)],"Carbon",14.08,.43,-.11)
        for r,z,mat in [(1.73,11.22,"Carbon"),(1.34,11.52,"Palladium"),(.78,11.76,"Brass")]:
            disc("Breather",(side*5.22,-3.42,z),r,.49,mat,jaw)
        shoulder("Jade wing",[(-5,4),(-2,9),(5,11),(13,6),(13,-2),(8,2),(2,6)],"Palladium")
        chest("Teal breastplate",[(3,-22),(10,-17),(21,-20),(18,-27),(10,-32)],"Palladium")
        chest("Gold stripe",[(12,-19),(14,-19.58),(10,-30),(8,-28)],"Brass",18.9,.7)
