"""Fitted shells for the amber, gold, slate and lime combat frames."""
import bpy


def fit_armour(profile, side, head, jaw, body, panel, light_strip, disc):
    arm = bpy.data.objects["ArmL" if side > 0 else "ArmR"]

    def shoulder(label, outline, paint, height=12.4, depth=1.36):
        panel(label,outline,paint,height,.23,.06,arm,depth)

    def breast(label, outline, paint, height=18.45, depth=2.3):
        panel(label,outline,paint,height,.23,-.017,body,depth)

    if profile == "robot06":
        panel("Amber rib",[(1.52,12.58),(2.47,12.26),(2.04,2.1),(1.51,.87)],
              "Brass",12.12,.36,.30)
        panel("Socket arch",[(.62,.35),(2.49,1.58),(6.44,2.36),(6.03,.14),
                            (3.4,-1.23),(1.48,-1.11)],"Brass",12.67)
        panel("Eye cup",[(1.05,.17),(2.5,1.10),(6.13,1.96),(5.59,.18),
                         (3.1,-.95),(1.65,-.79)],"Carbon",12.94)
        light_strip("Optic amber",[(1.62,-.09),(3.1,.07),(4.43,.48),(5.38,1.07)],.50,13.07)
        panel("Breather",[(0,.31),(1.54,-.48),(2.62,-3.65),(1.23,-6.14),(0,-5.24)],
              "Palladium",13.46,.56,-.1,depth=1.67)
        panel("Cheek brace",[(1.11,-1.17),(5.81,.06),(5.42,-.95),(2.21,-2.16),
                              (3.27,-6.37),(2.1,-7.11)],"Brass",13.08,.41,-.14,jaw)
        for k in range(3):
            disc("Temple key",(side*4.13,5.1+2*k,8.52-.6*k),.29,.34,"Carbon")
        shoulder("Blast lip",[(-6,4),(-2,10),(7,8),(11,3),(10,-1),(7,2),(2,5)],"Titanium")
        for i in range(3):
            x=-1.1+2.53*i
            shoulder("Lip slot",[(x,7.36),(x+1.3,7.14),(x+.94,5.68),(x-.34,5.96)],"Carbon",12.6,.47)
        breast("Impact frame",[(5,-23),(11,-16),(19,-18),(21,-24),(13,-30),(5,-28)],"Violet")
        breast("Frame band",[(6,-23),(10,-19),(17,-20),(12,-23)],"Brass",18.85,.61)
    elif profile == "robot07":
        panel("Gilt forehead",[(0,12.7),(3.7,12.35),(6.61,8.8),(5.18,7.36),
                               (2.03,4.35),(.79,1.22),(0,.64)],"Brass",12.45,.31,.3,depth=1.4)
        panel("Gilt seam",[(.44,11.82),(.79,11.76),(.68,2.11),(.42,1.73)],"Carbon",12.73,.31,.3)
        panel("Long beak",[(0,1.26),(2.06,.02),(1.53,-6.71),(.32,-9.21),(0,-9.38)],
              "Violet",14.29,.8,-.12,depth=2.51)
        panel("Beak edge",[(.13,.94),(.53,.69),(.46,-7.67),(.14,-8.84)],"Titanium",14.44,.8,-.12)
        light_strip("Optic rose",[(1.32,-.03),(3.21,.79),(6.11,2.15)],.54,13.57)
        panel("Orbit blade",[(1.13,-1.26),(6.68,1.29),(5.04,-2.61),(2.65,-5.87)],
              "Violet",12.82,.48,-.17,jaw)
        shoulder("Amethyst dome",[(-6,2),(-5,7),(-1,10),(4,10),(9,7),(11,2),
                                  (9,-4),(6,-1),(3,2),(-1,3)],"Palladium",12.44,4.1)
        shoulder("Dome return",[(-5,6),(-1,9),(4,9),(8,6),(4,7),(-1,7)],"Titanium",12.67)
        breast("Golden gorget",[(3.7,-21),(11,-21),(18,-16),(20,-24),(9,-31),(4,-28)],"Brass")
        breast("Gorget reveal",[(5,-22),(10,-23),(18,-19),(12,-25),(6,-24)],"Carbon",18.86,.8)
    elif profile == "robot08":
        panel("Slate keel",[(0,12.81),(3.8,12.27),(3.62,8.37),(1.77,1.9),(0,.22)],
              "Palladium",12.58,.29,.30,depth=1.52)
        for k in range(4):
            y=11.2-1.42*k
            panel("Keel slot",[(0,y),(1.52,y),(1.14,y-.42),(0,y-.42)],"Carbon",12.88,.29,.30)
        panel("Sunken socket",[(1.28,-.45),(6.6,2.89),(6.71,1.31),(3.21,-1.56)],
              "Brass",12.65)
        light_strip("Optic ice",[(1.16,-.32),(3.71,.61),(5.72,1.98)],.45,12.97)
        panel("Slate muzzle",[(0,.33),(4.28,-1.42),(3.68,-4.24),(1.37,-7.42),(0,-7.61)],
              "Violet",13.52,.47,-.15,depth=1.87)
        panel("Mandible fork",[(1.45,-7.22),(5.92,-1.54),(5.32,-4.55),(2.23,-8.46)],
              "Titanium",12.96,.4,-.17,jaw)
        shoulder("Outer flange",[(0,6),(6,9),(12,4),(12,-5),(9,-8),(8,2)],"Palladium")
        breast("Raised collar shield",[(9,-19),(15,-11),(19,-8.5),(23,-9.5),(26,-14),(17,-22)],"Palladium",11.6,5)
        breast("Collar gold edge",[(17,-20),(25,-11),(25,-15),(19,-22)],"Brass",12.18)
        breast("Sternal shield",[(4,-22),(12,-17),(20,-21),(16,-29),(7,-33),(4,-27)],"Violet")
        for k in range(3):
            y=-11-2.27*k
            x=18.51-1.47*k
            breast("Exhaust port",[(x,y),(x+3.46,y),(x+2.76,y-.95),(x-.57,y-.95)],"Carbon",11.96,.62)
    else:
        panel("Lime carapace",[(0,12.75),(4.56,12.29),(4.37,9.3),(2.01,2.43),(0,1.22)],
              "Violet",12.46,.36,.3,depth=1.46)
        panel("Lime edge",[(3.4,10.36),(4.33,10.14),(2.22,2.2),(1.83,1.72)],
              "Brass",12.86,.36,.3)
        panel("Goggle",[(.58,.48),(6.82,3.54),(6.08,-.32),(2.05,-1.78)],"Aubergine",12.72)
        for k in range(2):
            light_strip("Optic green",[(1.61,.12-.68*k),(4.19,1.23-.68*k),(5.43,1.42-.68*k)],.23,13.06)
        panel("Faceted chin",[(0,-.16),(3.6,-1.61),(1.46,-6.91),(0,-7.33)],
              "Violet",13.67,.46,-.13,depth=1.5)
        panel("Zygomatic bar",[(1.66,-2.07),(6.11,-.26),(5.71,-1.37),(2.39,-3.26)],
              "Brass",13.44,.44,-.13,jaw)
        disc("Whip aerial",(side*9.24,9.29,-1.41),.21,12.4,"Carbon",head,"up")
        disc("Aerial ferrule",(side*9.24,6.87,-1.41),.48,4.59,"Brass",head,"up")
        shoulder("Green scute",[(-5,4),(1,10),(11,7),(14,1),(8,2),(3,5)],"Violet")
        shoulder("Scute lip",[(2,9),(10.7,6.74),(13,2),(9.7,5.42)],"Brass",12.73,.8)
        breast("Pectoral leaf",[(4,-24),(11,-20),(20,-17),(18,-28),(8,-32),(4,-28)],"Violet")
        for k in range(3):
            y=-22.14-k*2
            breast("Leaf channel",[(9,y),(16,y+2.25),(15.46,y+1.13),(9,y-.89)],"Carbon",18.89,.5)
