"""Arcade 02-19. Replace the combat chassis face, receiver and armour panels."""
import math
import bpy


# Primary paint, second paint, bare alloy, coloured trim.
FINISHES = {
    "robot14": ((.55,.29,.012),(.38,.022,.212),(.143,.086,.038),(.91,.466,.033)),
    "robot15": ((.068,.12,.143),(.47,.012,.006),(.161,.197,.193),(.74,.023,.009)),
    "robot16": ((.055,.052,.044),(.77,.316,.003),(.14,.11,.056),(.91,.427,.005)),
    "robot17": ((.117,.06,.152),(.31,.074,.411),(.175,.105,.067),(.87,.341,.015)),
    "robot18": ((.025,.263,.386),(.121,.345,.441),(.128,.218,.236),(.731,.258,.019)),
    "robot19": ((.092,.228,.009),(.364,.558,.009),(.074,.118,.053),(.739,.589,.021)),
    "robot10": ((.084,.095,.102),(.42,.012,.006),(.14,.155,.16),(.61,.013,.008)),
    "robot11": ((.34,.32,.249),(.81,.256,.013),(.162,.16,.13),(.91,.303,.009)),
    "robot12": ((.186,.099,.27),(.29,.145,.32),(.096,.057,.127),(.57,.214,.39)),
    "robot13": ((.017,.232,.209),(.063,.303,.26),(.057,.111,.122),(.82,.375,.013)),
    "robot06": ((.034,.057,.061),(.09,.117,.12),(.119,.14,.132),(.75,.35,.006)),
    "robot07": ((.51,.206,.014),(.34,.022,.58),(.104,.066,.059),(.94,.43,.018)),
    "robot08": ((.037,.091,.114),(.10,.18,.22),(.077,.125,.139),(.69,.31,.035)),
    "robot09": ((.21,.48,.015),(.11,.248,.019),(.082,.097,.045),(.77,.68,.026)),
    "robot02": ((.109,.054,.155),(.18,.123,.22),(.125,.095,.15),(.77,.23,.012)),
    "robot03": ((.017,.17,.157),(.047,.29,.26),(.047,.093,.092),(.59,.245,.023)),
    "robot04": ((.47,.012,.124),(.84,.34,.018),(.25,.105,.032),(.91,.42,.032)),
    "robot05": ((.062,.056,.055),(.12,.115,.115),(.30,.27,.25),(.16,.095,.06)),
}


def build(profile, head, jaw, body, palette, plate, disc):
    violet, jade, gold, ash = (profile == key for key in ("robot02","robot03","robot04","robot05"))
    sentry = profile in {"robot14","robot15","robot16","robot17","robot18","robot19"}
    patrol = sentry or profile in {"robot10","robot11","robot12","robot13"}
    series = patrol or profile in {"robot06","robot07","robot08","robot09"}
    primary, second, metal, trim = FINISHES[profile]
    for key, rgb in {"Violet":primary, "Palladium":second, "Titanium":metal,
                     "Brass":trim, "Ochre enamel":trim, "Aubergine":(.024,.022,.028)}.items():
        palette[key].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*rgb,1)
    remove = {"Optic","Lid","Orbital rim","Eyebrow","Brow clasp","Nasal flange",
              "Bridge fillet","Cheek tile","Slat","Audio fin","Audio grille","Inlay"}
    if jade or ash or series:
        remove.update(("Aerial","Brow insert","Infraorbital","Cheek piping"))
    for obj in list(bpy.context.scene.objects):
        if obj.type != "MESH":
            continue
        name = obj.name.split(".")[0]
        if name in remove:
            bpy.data.objects.remove(obj,do_unlink=True)
        elif name in {"Crown","Crown arch","Pauldron","Clavicle ridge","Shoulder guard"}:
            obj.data.materials[0] = palette["Violet" if name != "Pauldron" else "Palladium"]
        elif name.startswith("Audio") and jade:
            obj.scale *= .78
            obj.location.x *= .934

    for side in (-1,1):
        def panel(name, outline, mat, z, slope=.42, tilt=0., parent=head, depth=.55):
            return plate(name,outline,lambda x,y:z-slope*x-tilt*y,depth,mat,parent,.074,side)

        def light_strip(name, path, width, z, slope=.42, tilt=0.):
            # Two longitudinal edges map to the dark stops of the emitter ramp.
            edge = [(x,y+width) for x,y in path]+[(x,y-width) for x,y in reversed(path)]
            obj = panel(name,edge,"Lens",z,slope,tilt,depth=.18)
            uv = obj.data.uv_layers.new(name="Emitter")
            for loop in obj.data.loops:
                i = loop.vertex_index % len(edge)
                uv.data[loop.index].uv = (edge[i][0]/9.,float(i >= len(path)))

        panel("Visor bed",[(0,1.9),(6.92,3.8),(7.7,1.77),(5.4,-1.7),(1,-2.3),(0,-1.7)],
              "Carbon",12.19,depth=1.84)
        if sentry:
            from studio_robot_sentries import fit_sentry
            fit_sentry(profile,side,head,jaw,body,panel,light_strip,disc)
        elif patrol:
            from studio_robot_patrol import fit_patrol
            fit_patrol(profile,side,head,jaw,body,panel,light_strip,disc)
        elif series:
            from studio_robot_armour import fit_armour
            fit_armour(profile,side,head,jaw,body,panel,light_strip,disc)
        elif violet:
            panel("Forehead shutter",[(.03,12.41),(2.2,12.48),(3.3,6.1),(2.1,1.46),(0,1.13)],
                  "Palladium",12.35,.36,.30,depth=1.3)
            panel("Violet cheek",[(.03,.04),(5.6,.02),(2.32,-5.7),(.03,-6.8)],
                  "Violet",12.72,.47,-.15,depth=1.32)
            light_strip("Optic bridge",[(0,.04),(2.1,.16),(5.53,1.25),(7.46,2.52)],.36,13.07)
            light_strip("Optic hook",[(1.18,-.16),(3.89,-1.12),(5.63,.13),(5.54,.59)],.24,13.03)
            light_strip("Optic temple",[(5.14,9.22),(6.74,5.62),(7.46,2.52)],.53,13.24,.42,.17)
        elif jade:
            panel("Bridge fin",[(0,12.53),(1.2,12.44),(1.89,6.71),(.68,1.52),(0,1.02)],
                  "Brass",12.29,.34,.30,depth=1.4)
            panel("Respirator",[(.07,.15),(2.49,-1.62),(1.58,-7.2),(.07,-7.53)],
                  "Palladium",13.43,.68,-.19,depth=1.6)
            light_strip("Optic blade",[(1.31,-.23),(5.99,1.84)],.355,12.59)
            panel("Malar shield",[(2.29,-1.62),(6.51,.06),(5.03,-4.43),(2.29,-7.36)],
                  "Violet",12.79,.37,-.13,parent=jaw)
            for x,y in [(3.12,-2.31),(4.5,-3.76),(2.8,-5.64)]:
                disc("Shield bolt",(side*x,y,12.81-.37*x+.13*y),.17,.23,"Brass",jaw)
        elif gold:
            panel("Sun crest",[(0,12.61),(2.95,12.37),(3.4,8.94),(2.8,4.24),(.64,.58),(0,.48)],
                  "Palladium",12.61,.38,.31,depth=1.38)
            panel("Split mask",[(0,.44),(3.5,-.87),(1.38,-5.96),(0,-6.11)],
                  "Violet",13.36,.41,-.09,depth=1.4)
            light_strip("Optic arc",[(.65,-.08),(3.46,.86),(6.69,2.47)],.42,13.55)
            light_strip("Optic trim",[(0,-.08),(1.18,.37),(5.98,2.52)],.11,13.64)
            for k in range(3):
                y=5.6+1.94*k
                panel("Crest notch",[(0,y),(2.22,y),(2.18,y-.54),(0,y-.54)],
                      "Carbon",12.86,.38,.31)
        else:
            panel("Steel brow",[(.12,11.44),(3.39,11.21),(5.71,7.44),(3.24,2.43),(.16,1.13)],
                  "Palladium",12.79,.36,.30,depth=1.47)
            panel("Nose bridge",[(.04,.98),(1.16,.94),(.58,-4.12),(.04,-4.7)],
                  "Titanium",13.35,.37,-.21,depth=1.23)
            for i,(r,z,mat) in enumerate([(2.18,11.06,"Carbon"),(1.84,11.61,"Titanium"),
                                          (1.55,11.94,"Carbon"),(1.17,12.14,"Lens")]):
                iris = disc("Optic iris" if i==3 else "Ocular ring",(3.97*side,.15,z),r,.55,mat,head,"front",.081)
                if i == 3:
                    uv = iris.data.uv_layers.active
                    for loop in iris.data.loops:
                        pos = iris.data.vertices[loop.vertex_index].co
                        uv.data[loop.index].uv = (.5+pos.x/.0234,.5+pos.y/.0234)
            light_strip("Optic cheek",[(2.15,-6.7),(4.29,-4.22),(6.51,-3.01)],.18,13.47,.45,-.13)
            for k in range(3):
                y=-5.15-k*1.23
                panel("Jaw louver",[(0,y),(2.2,y+.13),(1.64,y-.54),(0,y-.58)],
                      "Titanium",13.35,.3,-.17,jaw)

        # Frame the chin below the grille. Leave the lower teeth on the slider.
        panel("Chin shoe",[(0,-9.41),(1.92,-9.34),(1.35,-11.97),(0,-12.1)],
              "Brass" if gold else "Titanium",13.06,.22,-.204,jaw,1.3)
        panel("Chin return",[(1.51,-9.28),(2.03,-9.36),(3.79,-7.03),(3.24,-6.69)],
              "Palladium",13.32,.37,-.163,jaw)
        for k in range(3):
            y=-7.19-k*.69
            panel("Mandible vent",[(0,y),(1.71,y),(1.53,y-.33),(0,y-.33)],
                  "Carbon" if ash else "Titanium",13.51,.27,-.19,jaw)
        if ash:
            light_strip("Optic brow",[(4.38,2.09),(5.07,6.53),(6.32,9.17)],.54,13.68,.36,.30)
            panel("Jaw shield",[(2,-7.93),(3.84,-5.27),(7.09,-3.39),(6,-6.52),(3.31,-9.11)],
                  "Palladium",13.27,.41,-.14,jaw)
        if jade or gold:
            panel("Temple yoke",[(4.66,11.86),(5.78,11.29),(8.91,7.23),(8.44,6.23),(5.35,9.36)],
                  "Brass",12.52,.38,.32,depth=1.42)
        if violet or gold:
            for k in range(4):
                y=4.64+1.69*k
                x=3.12-.11*k
                panel("Crown clip",[(x,y),(x+.56,y),(x+.86,y-.92),(x+.29,y-1.11)],
                      "Carbon",12.94,.37,.31)
        panel("Jaw track",[(2.27,-4.24),(6.8,-1.82),(6.21,-4.33),(2.46,-8.51)],
              "Brass" if gold else "Titanium",12.78,.41,-.147,jaw)
        # Recessed acoustic grille and bolted outer bearing.
        x = 10.96 if jade else 11.84
        disc("Ear plate",(side*x,2.3,-.4),1.83,.24,"Brass" if gold else "Titanium",head,"side")
        for r,count in [(0,1),(.72,6),(1.36,12)]:
            for i in range(count):
                angle=math.tau*i/count
                disc("Acoustic port",(side*(x+.13),2.3+r*math.sin(angle),-.4+r*math.cos(angle)),
                     .235,.085,"Carbon",head,"side",.025)
        if series:
            continue
        panel("Harness runner",[(13,-14),(16,-12),(22,-19),(21,-22),(18,-21)],
              "Palladium" if jade or gold else "Carbon",14.18,.17,.063,body,1.25)
        for k in range(3):
            y=-15.3-k*1.66
            x=14.32+k*1.35
            panel("Runner buckle",[(x,y),(x+2.9,y+.71),(x+3.26,y+.34),(x+.42,y-.42)],
                  "Brass",14.51,.17,.063,body)

    if patrol:
        from studio_robot_patrol import shape_skull
        shape_skull(profile,head,jaw)
