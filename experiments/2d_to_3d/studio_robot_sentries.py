"""Interchangeable rigid armour for the six sentries in Arcade slots 14 to 19."""
import bpy


def fit_sentry(profile, side, head, jaw, body, panel, light, disc):
    arm = bpy.data.objects["ArmL" if side > 0 else "ArmR"]

    def shoulder(name, outline, paint, front=12.52, depth=1.64):
        panel(name,outline,paint,front,.23,.06,arm,depth)

    def chest(name, outline, paint, front=18.45, depth=2.3):
        panel(name,outline,paint,front,.23,-.017,body,depth)

    def brow(name, outline, paint, front=12.61):
        panel(name,outline,paint,front,.36,.30,depth=1.18)

    def chin(name, outline, paint, front=13.87):
        panel(name,outline,paint,front,.41,-.145,jaw,1.58)

    def hinge(x, y, z, radius):
        for size, offset, mat in [(1.,0.,"Carbon"),(.81,.25,"Brass"),(.53,.43,"Titanium")]:
            disc("Cheek pivot",(side*x,y,z+offset),radius*size,.44,mat,jaw)

    if profile == "robot14":
        brow("Gilt casque",[(.06,2.1),(2.18,1.83),(5.16,6.74),(4.27,11.98),
                           (1.42,12.72),(1.54,8.1),(.06,7.94)],"Violet")
        brow("Magenta seam",[(5.92,9.82),(7.81,10.64),(6.73,5.48),(4.25,2.23),
                             (3.4,2.17),(5.63,6.93)],"Palladium",13.06)
        panel("Sun visor",[(.52,1.26),(3.1,4.31),(7.08,5.39),(7.6,3.55),(2.02,.58)],
              "Brass",13.84,.46,.15,depth=1.8)
        panel("Crown horn",[(6.92,6.6),(8.43,6.74),(10.61,12.8),(10.13,15.54),
                            (9.21,12.12),(6.85,9.8)],"Brass",6.13,.14,.12,depth=2.37)
        light("Optic orchid",[(1.39,-.06),(3.78,.41),(5.61,1.08)],.52,13.61)
        chin("Gold muzzle",[(0,-1.34),(1.41,-.78),(2.73,-2.36),(1.72,-9.41),(0,-9.73)],"Violet",14.75)
        chin("Split grille",[(2.4,-2.62),(4.13,-1.91),(6.88,-3.07),(3.38,-6.79)],"Carbon")
        for i in range(4):
            x=2.62+i*.56
            chin("Grille vane",[(x,-2.83),(x+.28,-2.71),(x+.55,-5.7+i*.37),(x+.26,-5.86+i*.37)],"Titanium",14.31)
        for y in (-6.6,-8.23):
            chin("Gilt lip",[(0,y),(1.99,y+.13),(1.76,y-.62),(0,y-.81)],"Brass",15.19)
        hinge(5.43,-3.56,11.45,1.17)
        shoulder("Split epaulet",[(-6,4),(-1,11),(6,9),(11,4),(9,2),(4,6),(-2,6)],"Violet")
        chest("Gold sash",[(6,-29),(14,-16),(19,-14),(18,-19),(8,-32)],"Brass")
        chest("Sash spine",[(10,-26),(17,-16),(18,-17),(11,-27)],"Titanium",18.84,.8)
    elif profile == "robot15":
        brow("Ceramic mask",[(.01,2.46),(3.16,2.14),(5.93,8.47),(4.46,12.5),
                            (1.78,12.63),(2.2,8.2),(.01,7.91)],"Titanium")
        brow("Red flank",[(3.03,1.86),(6.33,10.2),(8.01,7.62),(6.84,3.64)],"Palladium",12.95)
        for y in (8.58,9.56,10.54,11.52):
            brow("Red louvre",[(0,y),(1.99,y+.1),(1.91,y+.52),(0,y+.42)],"Brass",13.01)
        # Recess the round sensor into a slanted armoured aperture.
        panel("Ocular brow",[(.16,.94),(1.72,1.44),(5.86,3.76),(6.69,3.32),
                             (5.51,2.19),(2.14,.65)],"Violet",13.85,.29,.19,depth=2.44)
        panel("Brow return",[(.06,1.36),(.58,3.09),(3.79,4.14),(6.14,6.52),
                             (5.81,3.66),(1.62,1.21)],"Violet",13.51,.34,.26,depth=1.86)
        panel("Socket sill",[(1.19,-.59),(3.99,-1.03),(6.64,.63),(5.4,-1.93),
                             (2.43,-2.31)],"Titanium",14.05,.29,-.18,depth=2.84)
        panel("Temple latch",[(5.49,1.46),(6.66,3.23),(7.01,2.64),(6.09,-.61),
                              (5.22,-.92)],"Titanium",13.55,.29,depth=2.23)
        for r,z,mat in [(2.11,10.94,"Carbon"),(1.69,11.31,"Titanium"),(1.31,11.61,"Carbon"),(.94,11.93,"Lens")]:
            eye = disc("Optic iris" if mat=="Lens" else "Red socket",(side*3.86,.28,z),r,.55,mat,head,"front")
            if mat=="Lens":
                for loop in eye.data.loops:
                    p=eye.data.vertices[loop.vertex_index].co
                    eye.data.uv_layers.active.data[loop.index].uv=(.5+p.x/.0188,.5+p.y/.0188)
        panel("Inverted bridge",[(0,1.72),(1.39,1.02),(1.91,-2.11),(.83,-5.55),(0,-5.87)],
              "Violet",13.64,.36,-.19,depth=1.34)
        chin("Ceramic jowl",[(.05,-6.23),(2.26,-1.72),(5.25,-2.34),(2.81,-7.76),(.05,-8.15)],"Violet")
        for y in (-6.14,-7.24):
            chin("Chin slat",[(0,y),(1.96,y+.16),(1.73,y-.31),(0,y-.48)],"Titanium",14.33)
        chin("Red notch",[(3.36,-5.12),(6.41,-2.72),(6.24,-3.85),(3.21,-6.45)],"Palladium",14.06)
        shoulder("Sentinel arc",[(-6,3),(-1,10),(5,11),(10,7),(12,1),(9,-3),(7,4),(1,7)],"Titanium")
        shoulder("Vermilion edge",[(0,7),(6,9),(10,6),(12,1),(10,0),(7,4)],"Palladium",12.99,.86)
        chest("Red crossbar",[(6,-20),(14,-15),(19,-17),(12,-23)],"Palladium")
        for i in range(2):
            x,y=7+i*2,-23-i*2.7
            chest("Signal lozenge",[(x,y),(x+3.1,y+1.41),(x+3.39,y+.61),(x+.18,y-.91)],"Brass",18.88,.8)
    elif profile == "robot16":
        brow("Ochre arch",[(1.09,1.52),(1.4,12.72),(4.22,12.4),(4.68,6.21),(3.52,2.19)],"Palladium")
        for y in (4.72,7.78,10.81):
            brow("Arch cleat",[(2.72,y),(4.74,y+.28),(4.66,y+.86),(2.81,y+.54)],"Titanium",13.16)
        light("Optic topaz",[(1.37,.46),(4.41,1.01),(5.66,1.43)],.51,13.27)
        chin("Breathing block",[(0,-1.02),(1.97,-.44),(3.13,-2.22),(1.72,-8.77),(0,-9.68)],"Carbon")
        for i in range(3):
            x=.32+i*.62
            chin("Breathing rib",[(x,-1.32),(x+.28,-1.19),(x+.13,-7.48),(x-.17,-7.77)],"Titanium",14.52)
        chin("Jaw flange",[(1.76,-7.96),(4.94,-2.18),(6.69,-2.08),(5.56,-6.16),(2.73,-8.48)],"Titanium",13.78)
        hinge(4.62,-5.4,11.24,.91)
        disc("Intake tube",(side*8.01,8.74,-4.21),1.04,10.32,"Carbon",head,"up")
        for y in range(7,14):
            disc("Intake flange",(side*8.01,y,-4.21),1.18,.39,"Titanium",head,"up")
        shoulder("Foundry shell",[(-7,1),(-4,8),(3,11),(9,9),(13,1),(7,4),(1,5)],"Titanium")
        shoulder("Ochre cap",[(-4,7),(3,11),(8,9),(7,6),(1,7)],"Palladium",13.1,.8)
        chest("Amber cuirass",[(3,-23),(9,-17),(19,-20),(15,-29),(7,-32)],"Palladium")
        chest("Cuirass gasket",[(9,-17),(16,-19),(15,-20),(8,-18)],"Carbon",18.94,.76)
    elif profile == "robot17":
        brow("Orchid crown",[(.7,1.19),(2.47,12.6),(5.24,11.97),(6.1,6.45),
                            (4.38,2.52)],"Violet")
        brow("Gilt temple",[(.39,1.49),(2.41,6.89),(6.66,8.52),(5.08,4.52),(2.25,1.48)],"Brass",13.28)
        brow("Central rail",[(.12,3.54),(.19,12.81),(1.08,12.67),(.96,4.57)],"Brass",13.33)
        for y in (5.16,8.21,11.19):
            brow("Rail clasp",[(.17,y),(1.72,y+.71),(1.55,y+1.23),(.22,y+.85)],"Carbon",13.84)
        light("Optic violet",[(1.36,.18),(4.17,.73),(5.68,1.58)],.33,13.43)
        panel("Short nasal",[(0,.94),(1.75,-.24),(2.03,-3.11),(.22,-4.21)],"Titanium",14.32,.56,-.11,depth=1.99)
        chin("Orchid ramus",[(.02,-4.05),(3.45,-2.14),(5.76,-2.87),(2.14,-7.41),(.02,-7.13)],"Violet")
        chin("Gilt mandible",[(0,-7.19),(1.81,-7.13),(5.91,-3.54),(4.33,-6.76),
                              (1.42,-9.22),(0,-9.41)],"Brass",14.37)
        hinge(4.53,-4.65,11.67,1.12)
        disc("Rear return",(side*6.92,8.36,-6.34),.68,8.91,"Carbon",head,"up")
        shoulder("Royal arch",[(-6,3),(-4,8),(2,10),(10,7),(12,2),(4,5),(-1,5)],"Brass")
        shoulder("Arch strut",[(1,9),(3,10),(6,2),(3,0)],"Violet",13.14,.91)
        chest("Purple baldric",[(4,-28),(13,-15),(19,-14),(13,-26),(8,-31)],"Palladium")
        chest("Gilt edging",[(7,-30),(16,-17),(18,-17),(10,-31)],"Brass",18.98,.83)
    elif profile == "robot18":
        brow("Polar crest",[(0,1.31),(1.56,1.09),(4.87,8.11),(4.64,12.59),
                            (1.79,12.76),(0,5.31)],"Palladium",13.05)
        brow("Polar spline",[(.19,2.26),(1.12,5.33),(2.69,11.92),(2.14,12.57),(.38,6.77)],"Brass",13.58)
        panel("Bicolour shield",[(.21,.17),(6.62,4.76),(6.09,-1.62),(1.27,-2.26)],
              "Carbon",12.73,.42,.13,depth=1.32)
        light("Optic polar",[(.27,.39),(2.43,1.54),(5.84,3.45)],.46,13.35,.42,.13)
        for y in (-.43,-1.24):
            light("Optic ruby",[(2.03,y),(4.48,y+.62),(5.49,y+1.26)],.2,13.59)
        panel("Polar bridge",[(0,.11),(1.17,-.53),(1.16,-4.79),(0,-5.27)],"Violet",13.66,.35,-.11,depth=1.6)
        chin("Frost jaw",[(0,-5.24),(2.11,-2.14),(4.54,-2.32),(2.06,-6.88),(0,-7.43)],"Titanium")
        chin("Ice claw",[(.09,-7.62),(3.31,-5.97),(2.38,-8.6),(.07,-9.41)],"Palladium",14.13)
        shoulder("Arctic shell",[(-6,2),(-2,10),(6,9),(11,6),(12,-1),(7,3),(1,5)],"Violet")
        shoulder("Arctic rim",[(1,6),(8,5),(11,2),(11,0),(7,3),(1,4)],"Brass",13.02,.68)
        chest("Polar breastplate",[(4,-24),(13,-17),(21,-17),(19,-24),(8,-31)],"Palladium")
        chest("Ice piping",[(6,-26),(14,-19),(16,-19),(8,-28)],"Brass",19.01,.71)
    elif profile == "robot19":
        brow("Jade scale",[(.04,1.38),(1.89,1.24),(4.4,8.1),(3.86,12.76),
                           (2.12,12.78),(.76,7.88)],"Palladium")
        brow("Lateral spine",[(4.12,12.34),(6.14,10.36),(7.64,6.33),(5.67,3.96)],"Brass",12.97)
        for i in range(4):
            x,y=1.96+i*.32,4.19+i*2.15
            brow("Crown socket inset",[(x,y),(x+.48,y+.13),(x+.47,y+.62),(x-.03,y+.59)],"Carbon",13.27)
        light("Optic acid",[(1.16,.27),(4.51,1.2),(6.23,1.98)],.39,13.33)
        panel("Jade prow",[(0,.08),(2.72,-.34),(1.38,-6.04),(0,-7.62)],
              "Palladium",14.48,.63,-.18,depth=1.69)
        chin("Prow brace",[(1.23,-6.19),(4.91,-1.86),(6.41,-2.26),(2.96,-6.92)],"Brass")
        chin("Lime chin",[(0,-7.23),(2.14,-6.64),(1.73,-8.71),(0,-8.81)],"Palladium",14.3)
        hinge(4.37,-4.31,11.72,.89)
        disc("Green cable",(side*7.2,8.94,-5.3),.4,10.06,"Titanium",head,"up")
        shoulder("Chartreuse guard",[(-6,2),(-2,9),(6,10),(12,3),(10,-2),(7,3),(1,5)],"Palladium")
        shoulder("Lime inset",[(0,6),(6,8),(8,5),(6,4)],"Carbon",13.04,.89)
        chest("Green harness",[(4,-24),(10,-16),(19,-19),(17,-25),(6,-32)],"Palladium")
        chest("Harness tab",[(8,-24),(11,-19),(15,-21),(11,-27)],"Violet",18.99,.84)
