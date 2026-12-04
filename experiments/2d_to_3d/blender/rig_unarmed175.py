"""Fit the existing authored UAL skeleton to one unarmed neural candidate."""
from pathlib import Path
import argparse
import json
import math
import sys
import bpy
import bmesh
from mathutils import Matrix, Quaternion, Vector

LAB = Path('E:/CyberCity2085-3d-lab')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--source", type=Path, default=LAB / "generated/phase2/paint175/rook_unarmed/painted_material.glb")
parser.add_argument("--output", type=Path, default=LAB / "generated/phase2/rig175")
parser.add_argument("--fill-unweighted", action="store_true", help="Trial nearest-joint weights for open meshes")
parser.add_argument("--four-arm-brawler-fit", action="store_true", help="Rig the Brawler's raised second arm pair")
parser.add_argument("--source-yaw", type=float, default=0.0, help="Rotate the imported source around Blender Z before fitting")
parser.add_argument("--separate-leg-weights", action="store_true", help="Keep provisional leg weights on the corresponding side below the hips")
parser.add_argument("--violet-coat-fit", action="store_true", help="Anchor the Violet Fixer coat tail to the pelvis")
parser.add_argument("--samurai-fit", action="store_true", help="Fit joints to the armoured Samurai's wide stance")
parser.add_argument("--split-raider-rifle", action="store_true", help="Separate the rifle of the cleaned Raider Heavy source")
parser.add_argument("--split-duelist-blade", action="store_true", help="Separate the exact Mohawk Duelist blade before binding")
parser.add_argument("--split-nailgun", action="store_true", help="Bind the Nailgunner's original tool to its left hand")
parser.add_argument("--split-sawblade", action="store_true", help="Bind the Marauder's original saw to the right hand")
parser.add_argument("--split-chain-hook", action="store_true", help="Bind Chain Hook's original tool to the left hand")
parser.add_argument("--harpoon-gunner-fit", action="store_true", help="Bind the Harpoon Gunner launcher and retain its aiming stance")
parser.add_argument("--scrap-sniper-fit", action="store_true", help="Bind Scrap Sniper's rifle and retain its two-handed stance")
parser.add_argument("--split-raider-banner", action="store_true", help="Separate and bind the Banner Carrier's original standard")
parser.add_argument("--split-raider-shield", action="store_true", help="Bind the Shield Brawler's detached shield to its left hand")
parser.add_argument("--split-street-medic-tablet", action="store_true", help="Bind the Street Medic's tablet to its right hand")
parser.add_argument("--redline-runner-fit", action="store_true", help="Fit the raised right arm and isolate the original sidearm")
parser.add_argument("--longcoat-gunner-fit", action="store_true", help="Fit the raised right arm and isolate the Longcoat Gunner rifle")
parser.add_argument("--neon-blade-fit", action="store_true", help="Recenter Neon Blade and separate both original blades")
parser.add_argument("--hooded-infiltrator-fit", action="store_true", help="Separate the Hooded Infiltrator's original blades")
parser.add_argument("--trench-sniper-fit", action="store_true", help="Separate the Trench Sniper rifle after normalizing its facing")
parser.add_argument("--rail-sniper-fit", action="store_true", help="Isolate the Rail Sniper rifle and preserve its aiming stance")
parser.add_argument("--dreadlock-rifle-fit", action="store_true", help="Bind Dreadlock Rifle's forward weapon and stabilize the coat")
parser.add_argument("--yellow-strike-fit", action="store_true", help="Separate Yellow Strike's sidearm after facing correction")
parser.add_argument("--blue-scout-fit", action="store_true", help="Fit Blue Mohawk Scout's raised arm and sidearm")
parser.add_argument("--ronin-blade-fit", action="store_true", help="Separate the Ronin Duelist's original blade")
parser.add_argument("--starver-knife-fit", action="store_true", help="Separate the Hooded Knife's blade")
parser.add_argument("--starver-riot-fit", action="store_true", help="Separate the Riot Armor's shield after facing correction")
parser.add_argument("--mutant-bone-blade-fit", action="store_true", help="Keep Bone Blade's two forearm blades rigid")
parser.add_argument("--mutant-scrap-shield-fit", action="store_true", help="Separate the mutant Scrap Shield")
parser.add_argument("--hive-scarred-fit", action="store_true", help="Remove the detached duplicate limb and recenter Hive Scarred")
parser.add_argument("--pit-fighter-fit", action="store_true", help="Remove Pit Fighter's detached duplicate arm after facing correction")
parser.add_argument("--red-enforcer-fit", action="store_true", help="Fit the Red Enforcer's raised arm and sidearm")
parser.add_argument("--twin-blade-fit", action="store_true", help="Separate the Twin Blade Adept's original blades")
parser.add_argument("--twin-axe-fit", action="store_true", help="Separate the Twin Axe Raider's original axes")
parser.add_argument("--cyber-jaw-fit", action="store_true", help="Separate the Cyber Jaw Raider's blade")
parser.add_argument("--starver-lunge", action="store_true", help="Use a compact source-based melee lunge")
parser.add_argument("--preserve-ranged-grip", action="store_true", help="Retain source weapon posture during fire and limit gait deformation")
parser.add_argument("--corp-samurai-blade", choices=("grunt", "elite"), help="Recover the original Samurai infantry blade")
parser.add_argument("--legacy-accessory", choices=("commander", "heavy", "starver_commander", "starver_grunt", "mutant_grunt", "raider_grunt"))
parser.add_argument("--bone-sprinter-fit", action="store_true", help="Fit the asymmetric Bone Sprinter limbs after a -90 degree source yaw")
parser.add_argument("--drone-handler-fit", action="store_true", help="Separate the floating drone and keep it rigid relative to the torso")
parser.add_argument("--raider-drone-fit", action="store_true", help="Bind the Scavenger drone rigidly to the upper torso")
parser.add_argument("--dust-preacher-fit", action="store_true", help="Recover the skull staff and bake a PSI casting pose")
parser.add_argument("--raider-thrower-fit", action="store_true", help="Bake a planted throwing gesture for the Explosive Thrower")
parser.add_argument("--heavy-breacher-fit", action="store_true", help="Fit Heavy Breacher's raised arm and separate its weapon")
parser.add_argument("--armored-vanguard-fit", action="store_true", help="Separate Armored Vanguard's forward weapon geometry")
parser.add_argument("--magenta-pistol-fit", action="store_true", help="Recenter Magenta Pistol and bind the original sidearm")
parser.add_argument("--silver-pistol-fit", action="store_true", help="Fit Silver Pistol's raised arm and bind the original sidearm")
parser.add_argument("--body-fragment-limit", type=int, default=0, help="Remove detached body components up to this vertex count")
parser.add_argument("--support-clips", action="store_true", help="Retarget the existing PSI and kneeling medical clips")
parser.add_argument("--combat-reaction-clips", action="store_true", help="Retarget the existing hit reaction and cover stance")
parser.add_argument("--coat-arm-clearance", type=float, default=.40,
                    help="Maximum half-width of the coat region protected from arm weights")
parser.add_argument("--acid-psychic-fit", action="store_true", help="Fit Acid Psychic's bent casting arm")
parser.add_argument("--remove-psi-doctor-orb", action="store_true", help="Remove the baked PSI effect from the normalized Doctor mesh")
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
bpy.ops.wm.read_factory_settings(use_empty=True)
with bpy.data.libraries.load(str(LAB/'sources/quaternius_ual_standard/animation_library.blend'), link=False) as (_, loaded):
    loaded.objects = ['Armature']
source = loaded.objects[0]
bpy.context.scene.collection.objects.link(source)
for track in source.animation_data.nla_tracks:
    track.mute = True
source.animation_data.action = None
clips = {strip.action.name: strip.action for track in source.animation_data.nla_tracks for strip in track.strips}
for bone in source.pose.bones:bone.matrix_basis = Matrix.Identity(4)
folder = args.output
folder.mkdir(parents=True, exist_ok=True)
material_mesh = args.source
assert material_mesh.is_file(), 'Finish colour generation before binding'
before = set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=str(material_mesh))
body = next(obj for obj in set(bpy.data.objects)-before if obj.type == 'MESH')
body.data.transform(body.matrix_world); body.parent = None; body.matrix_world = Matrix.Identity(4)
if args.source_yaw:
    body.data.transform(Matrix.Rotation(math.radians(args.source_yaw), 4, "Z"))
points = [vertex.co for vertex in body.data.vertices]
low = Vector([min(p[i] for p in points) for i in range(3)])
high = Vector([max(p[i] for p in points) for i in range(3)])
scale = 1.8/(high.z-low.z)
offset = Vector(((low.x+high.x)/2, (low.y+high.y)/2, low.z))
for vertex in body.data.vertices:vertex.co = (vertex.co-offset)*scale
# Paint GLB splits triangle vertices at UV seams; heat binding needs adjacency.
# Merge only coincident positions; UVs remain per face-loop and are preserved.
paint_vertices=len(body.data.vertices)
bm=bmesh.new();bm.from_mesh(body.data)
bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
bm.to_mesh(body.data);bm.free();body.data.update()
print('UNARMED175_WELDED',paint_vertices,len(body.data.vertices),flush=True)
if args.hive_scarred_fit or args.pit_fighter_fit:
    sys.path.insert(0, str(Path(__file__).parent))
    from articulate_cargo_hauler import keep_faces

    boundary = -.34 if args.hive_scarred_fit else -.45
    fragments = {face.index for face in body.data.polygons if face.center.x < boundary}
    keep_faces(body.data, lambda index: index not in fragments)
    if args.hive_scarred_fit:
        body.data.transform(Matrix.Translation(Vector((-.23, 0, 0))))
if args.four_arm_brawler_fit:
    sys.path.insert(0, str(Path(__file__).parent))
    from articulate_cargo_hauler import keep_faces

    fragments = {
        face.index for face in body.data.polygons
        if face.center.x < -.52 and .73 < face.center.z < 1.07
    }
    keep_faces(body.data, lambda index: index not in fragments)
    body.data.transform(Matrix.Translation(Vector((-.12, -.16, 0))))
if args.remove_psi_doctor_orb:
    sys.path.insert(0, str(Path(__file__).parent))
    from articulate_cargo_hauler import keep_faces

    texture = next(
        node.image for node in body.data.materials[0].node_tree.nodes
        if node.type == "TEX_IMAGE" and node.image is not None
    )
    width, height = texture.size
    pixels = texture.pixels[:]
    uv_data = body.data.uv_layers.active.data

    def orb_tint(face):
        uv = sum((uv_data[index].uv for index in face.loop_indices), Vector((0, 0))) / len(face.loop_indices)
        index = 4 * (int(uv.y * height) % height * width + int(uv.x * width) % width)
        red, green, blue = pixels[index:index + 3]
        return blue > max(.14, green * 1.35) and red > green * 1.12

    orb_faces = {
        face.index for face in body.data.polygons
        if face.center.x > .20 and face.center.z > 1.25
        and (face.center.x > .32 and face.center.z > 1.35 or orb_tint(face))
    }
    if len(orb_faces) < 80:
        raise ValueError("Expected the baked PSI orb beside the Doctor's raised hand")
    keep_faces(body.data, lambda index: index not in orb_faces)
    print("UNARMED175_REMOVED_ORB_FACES", len(orb_faces), flush=True)
rigid_prop = None
offhand_prop = None
rifle_coat_fit = args.trench_sniper_fit or args.dreadlock_rifle_fit
prop_hand = "hand_r"
if any((args.split_raider_rifle, args.split_duelist_blade, args.split_nailgun,
        args.split_raider_banner, args.split_raider_shield, args.split_street_medic_tablet,
        args.redline_runner_fit, args.longcoat_gunner_fit, args.neon_blade_fit, args.trench_sniper_fit,
        args.magenta_pistol_fit, args.silver_pistol_fit, args.hooded_infiltrator_fit, args.rail_sniper_fit,
        args.ronin_blade_fit, args.heavy_breacher_fit, args.armored_vanguard_fit,
        args.red_enforcer_fit, args.twin_blade_fit, args.drone_handler_fit, args.dreadlock_rifle_fit,
        args.yellow_strike_fit, args.blue_scout_fit, args.starver_knife_fit, args.starver_riot_fit,
        args.mutant_scrap_shield_fit, args.split_sawblade, args.split_chain_hook, args.harpoon_gunner_fit,
        args.scrap_sniper_fit, args.raider_drone_fit, args.dust_preacher_fit, args.twin_axe_fit,
        args.cyber_jaw_fit, args.corp_samurai_blade, args.legacy_accessory)):
    sys.path.insert(0, str(Path(__file__).parent))
    from articulate_cargo_hauler import keep_faces

    if args.legacy_accessory:
        # Bounds measured on each normalized source projection.
        bounds, recenter = {
            "commander": ((-.72, -.32, -.30, .14, .04, .66), (-.10, -.14, 0)),
            "heavy": ((-.62, -.26, -.81, -.07, .35, 1.10), (0, -.18, 0)),
            "starver_commander": ((-.65, -.19, -.61, .18, .70, .85), (-.21, -.27, 0)),
            "starver_grunt": ((-.63, -.20, -.46, .18, .54, .87), (-.16, -.20, 0)),
            "mutant_grunt": ((-.68, -.12, -.71, .06, .46, 1.16), (-.10, -.27, 0)),
            "raider_grunt": ((.16, .60, .35, .50, .96, 1.08), (.21, 0, 0)),
        }[args.legacy_accessory]
        x0, x1, y0, y1, z0, z1 = bounds
        prop_faces = {
            face.index for face in body.data.polygons
            if x0 < face.center.x < x1 and y0 < face.center.y < y1 and z0 < face.center.z < z1
        }
        prop_name = "LegacyWeapon"
        min_faces = 30
        if args.legacy_accessory == "raider_grunt":
            prop_hand = "hand_l"
    elif args.scrap_sniper_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < -.26 and 1.00 < face.center.z < 1.24
        }
        prop_name = "RaiderScrapRifle"
        min_faces = 80
    elif args.harpoon_gunner_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if 1.10 < face.center.z < 1.34 and (-.63 < face.center.y < -.10 or face.center.y > .43)
        }
        prop_name = "RaiderHarpoonLauncher"
        min_faces = 80
    elif args.split_sawblade:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.22 and .18 < face.center.z < .81
        }
        prop_name = "MarauderSaw"
        min_faces = 80
    elif args.split_chain_hook:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x > .34 and .45 < face.center.z < .87
        }
        prop_name = "RaiderChainHook"
        min_faces = 80
        prop_hand = "hand_l"
    elif args.mutant_scrap_shield_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x > .34 and face.center.y < -.10 and .27 < face.center.z < 1.53
        }
        prop_name = "MutantScrapShield"
        min_faces = 100
        prop_hand = "hand_l"
    elif args.starver_knife_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.40 and face.center.y < .13 and .37 < face.center.z < .69
        }
        prop_name = "StarverKnife"
        min_faces = 80
    elif args.starver_riot_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x > .34 and .42 < face.center.z < 1.33
        }
        prop_name = "StarverRiotShield"
        min_faces = 100
        prop_hand = "hand_l"
    elif args.blue_scout_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.15 and face.center.y < -.09 and 1.40 < face.center.z < 1.65
        }
        prop_name = "BlueScoutSidearm"
        min_faces = 50
    elif args.yellow_strike_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.29 and .48 < face.center.z < .79
        }
        prop_name = "YellowStrikeSidearm"
        min_faces = 80
    elif args.dreadlock_rifle_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < -.19 and .90 < face.center.z < 1.15
        }
        prop_name = "DreadlockRifle"
        min_faces = 80
    elif args.dust_preacher_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if -.35 < face.center.x < -.15 and .28 < face.center.z < 1.46
            and face.center.y < (-.24 if face.center.z < .94 or face.center.z > 1.18 else -.34)
        }
        prop_name = "DustPreacherStaff"
        min_faces = 100
    elif args.raider_drone_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x > .17 and face.center.y < -.25 and 1.24 < face.center.z < 1.52
        }
        prop_name = "ScavengerDrone"
        min_faces = 100
        prop_hand = "spine_03"
    elif args.drone_handler_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.27 and 1.33 < face.center.z < 1.60
        }
        prop_name = "HandlerDrone"
        min_faces = 100
        prop_hand = "spine_03"
    elif args.red_enforcer_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.19 and face.center.y < -.21 and 1.43 < face.center.z < 1.65
        }
        prop_name = "RedEnforcerSidearm"
        min_faces = 80
    elif args.heavy_breacher_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.21 and face.center.z > 1.53
        }
        prop_name = "HeavyBreacherWeapon"
        min_faces = 80
    elif args.armored_vanguard_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < -.18 and .62 < face.center.z < 1.17
        }
        prop_name = "ArmoredVanguardWeapon"
        min_faces = 80
    elif args.ronin_blade_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.22 and .16 < face.center.z < .80
            and face.center.y < min(.10, 1.4 * face.center.z - .66)
        }
        prop_name = "RoninDuelistBlade"
        min_faces = 80
    elif args.rail_sniper_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < .13 and 1.24 < face.center.z < 1.58
        }
        prop_name = "RailSniperRifle"
        min_faces = 150
    elif args.silver_pistol_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.18 and face.center.z > 1.51
        }
        prop_name = "SilverSidearm"
        min_faces = 80
    elif args.magenta_pistol_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.15 and .65 < face.center.z < .88
        }
        prop_name = "MagentaSidearm"
        min_faces = 80
    elif args.trench_sniper_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < -.22 and .85 < face.center.z < 1.24
        }
        prop_name = "TrenchSniperRifle"
        min_faces = 80
    elif args.neon_blade_fit or args.hooded_infiltrator_fit or args.twin_blade_fit or args.twin_axe_fit:
        if args.neon_blade_fit:
            prop_faces = {
                face.index for face in body.data.polygons
                if .32 < face.center.z < .79 and face.center.x < min(-.12, .95 * face.center.z - .81)
            }
            offhand_faces = {
                face.index for face in body.data.polygons
                if face.center.x > .55 and face.center.z < .75
            }
        elif args.twin_blade_fit:
            prop_faces = {
                face.index for face in body.data.polygons
                if face.center.x < -.37 and .39 < face.center.z < .79
            }
            offhand_faces = {
                face.index for face in body.data.polygons
                if face.center.x > .40 and .39 < face.center.z < .78
            }
        elif args.twin_axe_fit:
            prop_faces = {
                face.index for face in body.data.polygons
                if face.center.x < -.295 and face.center.y < .13 and .47 < face.center.z < .81
            }
            offhand_faces = {
                face.index for face in body.data.polygons
                if face.center.x > .275 and face.center.y < .13 and .39 < face.center.z < .79
            }
        else:
            prop_faces = {
                face.index for face in body.data.polygons
                if face.center.x < -.31 and face.center.y < -.12 and .64 < face.center.z < .87
            }
            offhand_faces = {
                face.index for face in body.data.polygons
                if face.center.x > .43 and .61 < face.center.z < .80
            }
        blade_prefix = "Neon" if args.neon_blade_fit else "Infiltrator"
        if args.twin_blade_fit:
            blade_prefix = "TwinAdept"
        if args.twin_axe_fit:
            blade_prefix = "TwinAxe"
        if len(offhand_faces) < 30:
            raise ValueError(f"Expected {blade_prefix} off-hand geometry")
        offhand_mesh = body.data.copy()
        keep_faces(offhand_mesh, offhand_faces.__contains__)
        offhand_prop = bpy.data.objects.new(f"{blade_prefix}OffhandBlade", offhand_mesh)
        bpy.context.collection.objects.link(offhand_prop)
        prop_name = f"{blade_prefix}MainBlade"
        min_faces = 80
    elif args.longcoat_gunner_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.11 and face.center.y < -.12 and face.center.z > 1.47
        }
        prop_name = "LongcoatGunnerRifle"
        min_faces = 80
    elif args.redline_runner_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.32 and face.center.z > 1.59
        }
        prop_name = "RedlineSidearm"
        min_faces = 30
    elif args.split_street_medic_tablet:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x < -.30 and face.center.y > .12 and 1.06 < face.center.z < 1.32
        }
        prop_name = "StreetMedicTablet"
        min_faces = 80
    elif args.split_raider_shield:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.y < -.26 and .68 < face.center.z < 1.46
        }
        prop_name = "RaiderShield"
        min_faces = 150
        prop_hand = "hand_l"
    elif args.split_raider_banner:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.z > 1.51 or (
                face.center.x < -.10 and face.center.y < -.09 and face.center.z > .60
            )
        }
        prop_name = "RaiderStandard"
        min_faces = 150
    elif args.split_nailgun:
        prop_faces = {
            face.index for face in body.data.polygons
            if face.center.x > .25 and .84 < face.center.z < 1.03
        }
        prop_name = "NailgunnerTool"
        min_faces = 80
        prop_hand = "hand_l"
    elif args.corp_samurai_blade:
        if args.corp_samurai_blade == "grunt":
            prop_faces = {
                face.index for face in body.data.polygons
                if -.37 < face.center.x < -.18 and face.center.y < .13 and .49 < face.center.z < .76
            }
        else:
            prop_faces = {
                face.index for face in body.data.polygons
                if face.center.x < -.27 and face.center.y < .09 and .19 < face.center.z < .74
            }
        prop_name = "CorpSamuraiBlade"
        min_faces = 100
    elif args.cyber_jaw_fit:
        prop_faces = {
            face.index for face in body.data.polygons
            if -.36 < face.center.x < -.065 and .32 < face.center.z < .81
            and face.center.y < min(.17, max(-.10, .19 - (.81 - face.center.z) * 1.65))
        }
        prop_name = "CyberJawBlade"
        min_faces = 100
    elif args.split_duelist_blade:
        prop_faces = {face.index for face in body.data.polygons if face.center.x < -.025 and face.center.z < .83}
        prop_name = "EquipmentMelee_DuelistBlade"
        min_faces = 80
    else:
        prop_faces = {face.index for face in body.data.polygons if face.center.x < -.365 and .13 < face.center.z < .82}
        prop_name = "RaiderRifle"
        min_faces = 300
    if len(prop_faces) < min_faces:
        raise ValueError(f"Expected geometry for {prop_name}")
    prop_mesh = body.data.copy()
    keep_faces(prop_mesh, prop_faces.__contains__)
    removed_faces = prop_faces | offhand_faces if offhand_prop is not None else prop_faces
    if args.harpoon_gunner_fit:
        # The source contains a disconnected dart floating ahead of the launcher.
        removed_faces.update(face.index for face in body.data.polygons if face.center.y <= -.63)
    keep_faces(body.data, lambda index: index not in removed_faces)
    if args.legacy_accessory:
        center = Matrix.Translation(Vector(recenter))
        body.data.transform(center)
        prop_mesh.transform(center)
        if args.legacy_accessory in ("starver_commander", "starver_grunt"):
            prop_mesh.transform(Matrix.Translation(Vector((.04, .13, .07))))
    if args.split_sawblade:
        center = Matrix.Translation(Vector((-.16, 0, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
        prop_mesh.transform(Matrix.Translation(Vector((.04, -.11, .13))))
    if args.split_chain_hook:
        prop_mesh.transform(Matrix.Translation(Vector((.01, -.16, .21))))
    if args.corp_samurai_blade:
        center = Matrix.Translation(Vector((0, -.30, 0) if args.corp_samurai_blade == "grunt" else (-.23, -.09, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
        prop_mesh.transform(Matrix.Translation(Vector((0, .13, .14) if args.corp_samurai_blade == "grunt" else (.18, .07, .13))))
    if args.cyber_jaw_fit:
        center = Matrix.Translation(Vector((0, -.20, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.raider_drone_fit:
        prop_mesh.transform(Matrix.Translation(Vector((.18, -.18, .18))))
    if args.dust_preacher_fit or args.twin_axe_fit or args.cyber_jaw_fit:
        # Bridge gaps between the recovered accessory head and its grip.
        if args.dust_preacher_fit:
            shaft_start, shaft_end = Vector((-.255, -.33, .455)), Vector((-.255, -.33, 1.245))
        elif args.twin_axe_fit:
            shaft_start, shaft_end = Vector((-.353, .035, .61)), Vector((-.39, -.045, .91))
        else:
            shaft_start, shaft_end = Vector((-.255, -.19, .74)), Vector((-.35, .02, .87))
        axis = shaft_end - shaft_start
        shaft_transform = axis.to_track_quat("Z", "Y").to_matrix().to_4x4()
        shaft_transform.translation = shaft_start.lerp(shaft_end, .5)
        shaft_material = bpy.data.materials.new(f"{prop_name} worn shaft")
        shaft_material.diffuse_color = (.15, .082, .041, 1)
        prop_mesh.materials.append(shaft_material)
        shaft_mesh = bmesh.new()
        shaft_mesh.from_mesh(prop_mesh)
        shaft = bmesh.ops.create_cone(
            shaft_mesh, cap_ends=True, segments=8, radius1=.014, radius2=.018,
            depth=axis.length, matrix=shaft_transform,
        )
        shaft_vertices = set(shaft["verts"])
        for face in shaft_mesh.faces:
            if all(vertex in shaft_vertices for vertex in face.verts):
                face.material_index = len(prop_mesh.materials) - 1
        shaft_mesh.to_mesh(prop_mesh)
        shaft_mesh.free()
    if args.drone_handler_fit:
        center = Matrix.Translation(Vector((-.15, -.30, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.rail_sniper_fit:
        center = Matrix.Translation(Vector((.13, -.43, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.magenta_pistol_fit:
        center = Matrix.Translation(Vector((-.16, 0, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.neon_blade_fit:
        center = Matrix.Translation(Vector((-.20, 0, 0)))
        for mesh in (body.data, prop_mesh, offhand_mesh):
            mesh.transform(center)
    if args.split_duelist_blade:
        # The long blade biases the imported bounds away from the torso.
        center = Matrix.Translation(Vector((-.39, 0, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.split_raider_banner:
        center = Matrix.Scale(1.8 / max(v.co.z for v in body.data.vertices), 4) @ Matrix.Translation(Vector((0, -.14, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    if args.split_raider_shield:
        center = Matrix.Translation(Vector((0, -.14, 0)))
        body.data.transform(center)
        prop_mesh.transform(center)
    rigid_prop = bpy.data.objects.new(prop_name, prop_mesh)
    bpy.context.collection.objects.link(rigid_prop)
if args.body_fragment_limit > 0:
    mesh = bmesh.new()
    mesh.from_mesh(body.data)
    remaining = set(mesh.verts)
    fragments = []
    largest = 0
    while remaining:
        component = [remaining.pop()]
        for vertex in component:
            for edge in vertex.link_edges:
                neighbor = edge.other_vert(vertex)
                if neighbor in remaining:
                    remaining.remove(neighbor)
                    component.append(neighbor)
        largest = max(largest, len(component))
        if len(component) <= args.body_fragment_limit:
            fragments.extend(component)
    if largest <= args.body_fragment_limit:
        raise ValueError("Body fragment limit would remove every component")
    bmesh.ops.delete(mesh, geom=fragments, context="VERTS")
    mesh.to_mesh(body.data)
    mesh.free()
    print("UNARMED175_BODY_FRAGMENT_VERTICES", len(fragments), flush=True)
target = source.copy(); target.data = source.data.copy(); target.animation_data_clear()
target.name = 'UnarmedRook175'; bpy.context.scene.collection.objects.link(target)
for bone in target.pose.bones:bone.matrix_basis = Matrix.Identity(4)
bpy.context.view_layer.objects.active = target
bpy.ops.object.select_all(action='DESELECT'); target.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for side, degrees in [('r', -55), ('l', 55)]:
    upper = target.data.edit_bones['upperarm_'+side]
    pivot = upper.head.copy()
    rotation = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(degrees),4,'Y') @ Matrix.Translation(-pivot)
    family = [upper]+list(upper.children_recursive)
    matrices = {bone.name:bone.matrix.copy() for bone in family}
    for bone in family:bone.use_connect=False
    for bone in family:bone.matrix=rotation@matrices[bone.name]
if args.samurai_fit:
    for side, sign in (("l", 1), ("r", -1)):
        joints = {
            "thigh": (0.13, 0.02, 0.93), "calf": (0.22, -0.035, 0.56),
            "foot": (0.29, 0.03, 0.15), "ball": (0.31, -0.13, 0.05),
            "upperarm": (0.24, 0.01, 1.43), "lowerarm": (0.33, 0.01, 1.15),
            "hand": (0.39, -0.035, 0.87),
        }
        if args.split_raider_rifle:
            joints.update({"upperarm": (0.25, 0.045, 1.43), "lowerarm": (0.37, 0.035, 1.14),
                           "hand": (0.43, -0.035, 0.84)})
        if args.bone_sprinter_fit:
            joints = ({
                "thigh": (.15, .16, .95), "calf": (.27, .16, .49),
                "foot": (.39, .69, .21), "ball": (.44, .64, .04),
                "upperarm": (.22, -.16, 1.49), "lowerarm": (.28, .43, 1.37),
                "hand": (.31, .68, 1.03),
            } if side == "l" else {
                "thigh": (.21, .08, .95), "calf": (.34, -.32, .78),
                "foot": (.36, -.28, .17), "ball": (.43, -.40, .04),
                "upperarm": (.24, -.26, 1.48), "lowerarm": (.40, -.32, 1.20),
                "hand": (.44, -.65, .86),
            })
        edits = target.data.edit_bones
        for joint, point in joints.items():
            bone = edits[f"{joint}_{side}"]
            bone.use_connect = False
            destination = Vector((point[0] * sign, point[1], point[2]))
            shift = destination - bone.head
            bone.head += shift
            bone.tail += shift
        for proximal, distal in (("thigh", "calf"), ("calf", "foot"), ("foot", "ball"),
                                 ("upperarm", "lowerarm"), ("lowerarm", "hand")):
            edits[f"{proximal}_{side}"].tail = edits[f"{distal}_{side}"].head
if (args.redline_runner_fit or args.longcoat_gunner_fit or args.silver_pistol_fit
        or args.heavy_breacher_fit or args.red_enforcer_fit or args.blue_scout_fit):
    edits = target.data.edit_bones
    if args.longcoat_gunner_fit:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.17, .01, 1.36), (-.26, -.05, 1.13), (-.21, -.18, 1.35), (-.18, -.19, 1.46),
        ))
    elif args.blue_scout_fit:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.13, .08, 1.43), (-.235, -.03, 1.21), (-.29, -.09, 1.35), (-.27, -.16, 1.43),
        ))
    elif args.red_enforcer_fit:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.17, .01, 1.44), (-.33, -.05, 1.25), (-.29, -.23, 1.47), (-.28, -.29, 1.54),
        ))
    elif args.heavy_breacher_fit:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.20, .09, 1.41), (-.34, -.11, 1.25), (-.29, -.17, 1.44), (-.29, -.19, 1.54),
        ))
    elif args.silver_pistol_fit:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.085, .06, 1.43), (-.16, .18, 1.23), (-.245, .12, 1.40), (-.245, .06, 1.50),
        ))
    else:
        shoulder, elbow, wrist, grip = map(Vector, (
            (-.115, -.055, 1.43), (-.29, -.135, 1.275), (-.379, -.213, 1.465), (-.38, -.22, 1.575),
        ))
    for name, head, tail in (
        ("upperarm_r", shoulder, elbow),
        ("lowerarm_r", elbow, wrist),
        ("hand_r", wrist, grip),
    ):
        bone = edits[name]
        bone.use_connect = False
        bone.head = head
        bone.tail = tail
if args.four_arm_brawler_fit:
    edits = target.data.edit_bones
    for side, sign in (("l", 1), ("r", -1)):
        shoulder = Vector((sign * .20, .04, 1.44))
        elbow = Vector((sign * .41, .02, 1.41))
        wrist = Vector((sign * .40, -.06, 1.64))
        tip = Vector((sign * .32, -.08, 1.78))
        parent = edits["spine_03"]
        for name, head, tail in (
            ("upperarm_extra", shoulder, elbow),
            ("lowerarm_extra", elbow, wrist),
            ("hand_extra", wrist, tip),
        ):
            joint = edits.new(f"{name}_{side}")
            joint.head, joint.tail = head, tail
            joint.parent = parent
            parent = joint
if args.acid_psychic_fit:
    edits = target.data.edit_bones
    shoulder = Vector((.20, .04, 1.43))
    elbow = Vector((.29, .15, 1.10))
    wrist = Vector((.38, -.04, 1.15))
    for name, head, tail in (
        ("upperarm_l", shoulder, elbow),
        ("lowerarm_l", elbow, wrist),
        ("hand_l", wrist, Vector((.42, -.085, 1.21))),
    ):
        joint = edits[name]
        joint.use_connect = False
        joint.head, joint.tail = head, tail
bpy.ops.object.mode_set(mode='OBJECT')
for bone in target.data.bones:
    if bone.name=='root' or bone.name.startswith('ik_'):bone.use_deform=False
bpy.ops.object.select_all(action='DESELECT'); body.select_set(True);target.select_set(True)
bpy.context.view_layer.objects.active=target
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
# Restrict arm influence on the central coat, using the fitted open-pose gap.
# UVs/geometry are unchanged; retain the heat solver's remaining torso weights.
arm_names={name for name in target.data.bones.keys() if name.startswith(('upperarm_','lowerarm_','hand_','thumb_','index_','middle_','ring_','pinky_'))}
arm_groups={group.index for group in body.vertex_groups if group.name in arm_names}
coat_corrected=0
for vertex in body.data.vertices:
    z=vertex.co.z;limit=min(args.coat_arm_clearance, .20+.20*max(0,min(1,(1.35-z)/.5)))
    if args.split_raider_rifle:
        limit = min(limit, 0.31)
    sniper_coat = rifle_coat_fit and z < 1.00
    if not sniper_coat and (z>=1.35 or abs(vertex.co.x)>=limit):continue
    bad=[weight.group for weight in vertex.groups if weight.group in arm_groups and weight.weight>0]
    if not bad:continue
    for group in bad:body.vertex_groups[group].remove([vertex.index])
    remaining=[(weight.group,weight.weight) for weight in vertex.groups if weight.weight>0]
    if not remaining:
        spine=min(['pelvis','spine_01','spine_02','spine_03'],key=lambda name:abs(target.data.bones[name].head_local.z-z))
        body.vertex_groups[spine].add([vertex.index],1,'REPLACE')
    else:
        total=sum(weight for group,weight in remaining)
        for group,weight in remaining:body.vertex_groups[group].add([vertex.index],weight/total,'REPLACE')
    coat_corrected+=1
print('UNARMED175_COAT_WEIGHTS',coat_corrected,flush=True)
if args.split_raider_rifle:
    # Keep thigh panels attached to the leg even if heat binding succeeded
    # locally next to the fingers.
    for vertex in body.data.vertices:
        x, _, z = vertex.co
        if abs(x) > 0.34 or not 0.62 < z < 0.89:
            continue
        for weight in list(vertex.groups):
            body.vertex_groups[weight.group].remove([vertex.index])
        group_name = "thigh_l" if x > 0 else "thigh_r"
        group = body.vertex_groups.get(group_name) or body.vertex_groups.new(name=group_name)
        group.add([vertex.index], 1.0, "REPLACE")
filled = 0
if args.fill_unweighted:
    deform_bones = [bone for bone in target.data.bones if bone.use_deform]
    segments = [(bone.name, bone.head_local.copy(), bone.tail_local - bone.head_local)
                for bone in deform_bones]
    if args.split_raider_rifle:
        segments = [segment for segment in segments if not segment[0].startswith(
            ("thumb_", "index_", "middle_", "ring_", "pinky_")
        )]
    groups = {bone.name: body.vertex_groups.get(bone.name) or body.vertex_groups.new(name=bone.name)
              for bone in deform_bones}
    coat_segments = [segment for segment in segments if segment[0] not in arm_names]

    def distance_squared(point, head, axis):
        fraction = max(0.0, min(1.0, (point - head).dot(axis) / max(axis.length_squared, 1e-9)))
        return (point - head - axis * fraction).length_squared

    for vertex in body.data.vertices:
        if any(group.weight > 0 for group in vertex.groups):
            continue
        candidates = segments
        x, y, z = vertex.co
        if rifle_coat_fit and z < 1.00:
            candidates = coat_segments
        coat_weight = 0.0
        if args.violet_coat_fit and 0.30 < z < 1.05 and y > 0.10:
            # Fade the rear hem's pelvis influence toward the body.
            coat_weight = min(1.0, (y - 0.10) / 0.08, (z - 0.30) / 0.08, (1.05 - z) / 0.12)
        if (args.remove_psi_doctor_orb or rifle_coat_fit) and .56 < z < 1.18 and abs(x) < .35:
            # The coat panels and waist wrap should follow the hips.
            coat_weight = min(1.0, (z - .56) / .16, (1.18 - z) / .12, (.35 - abs(x)) / .08)
        if args.separate_leg_weights and z < 0.72:
            side = "_l" if x > 0 else "_r"
            leg_names = {"thigh" + side, "calf" + side, "foot" + side, "ball" + side}
            candidates = [segment for segment in segments if segment[0] in leg_names]
        if args.samurai_fit:
            x, y, z = vertex.co
            side = "_l" if x > 0 else "_r"
            if z < 0.14:
                groups["foot" + side].add([vertex.index], 1.0, "REPLACE")
                filled += 1
                continue
            if args.split_raider_rifle and z < 1.05 and abs(x) < 0.33 and z >= 0.72:
                # Belt and hip plates stay out of the firing arm's weights.
                groups["pelvis"].add([vertex.index], 1.0, "REPLACE")
                filled += 1
                continue
            if args.split_raider_rifle and x < -0.15 and 0.8 < z < 1.55:
                # Blend across the shoulder hinge; a chest plate should not
                # inherit hand or elbow weights merely because it is nearby.
                arm = max(0.0, min(1.0, (-x - 0.19) / 0.16))
                elbow = max(0.0, min(1.0, (1.22 - z) / 0.16))
                wrist = max(0.0, min(1.0, (0.95 - z) / 0.12))
                for name, weight in (("spine_03", 1.0 - arm),
                                     ("upperarm_r", arm * (1.0 - elbow)),
                                     ("lowerarm_r", arm * elbow * (1.0 - wrist)),
                                     ("hand_r", arm * elbow * wrist)):
                    if weight > 0.0:
                        groups[name].add([vertex.index], weight, "REPLACE")
                filled += 1
                continue
            if z < 0.72:
                candidates = [segment for segment in segments if segment[0] in ("thigh" + side, "calf" + side, "foot" + side)]
            elif y > 0.21 and z > 1.0:
                groups["spine_03"].add([vertex.index], 1.0, "REPLACE")
                filled += 1
                continue
        closest = sorted((distance_squared(vertex.co, head, axis), name)
                         for name, head, axis in candidates)[:3]
        weights = [(1.0 / max(distance, 0.0025), name) for distance, name in closest]
        total = sum(weight for weight, _ in weights)
        for weight, name in weights:
            groups[name].add([vertex.index], (1.0 - coat_weight) * weight / total, "REPLACE")
        if coat_weight:
            groups["pelvis"].add([vertex.index], coat_weight, "ADD")
        filled += 1
    print("UNARMED175_PROVISIONAL_WEIGHTS", filled, flush=True)
if args.mutant_bone_blade_fit:
    # Keep the organic blades welded to the arms and blend across the wrist.
    for vertex in body.data.vertices:
        x, _, z = vertex.co
        edge = .31 if x < 0 else .35
        if not .34 < z < 1.10 or abs(x) <= edge:
            continue
        hand_name = "hand_r" if x < 0 else "hand_l"
        hand = body.vertex_groups.get(hand_name) or body.vertex_groups.new(name=hand_name)
        blend = min(1.0, (abs(x) - edge) / .08, (1.10 - z) / .10)
        old_weights = [(body.vertex_groups[w.group], w.weight) for w in vertex.groups]
        total = sum(weight for _, weight in old_weights)
        if total <= 0.0:
            hand.add([vertex.index], 1.0, "REPLACE")
            continue
        for group, weight in old_weights:
            group.add([vertex.index], (1.0 - blend) * weight / total, "REPLACE")
        hand.add([vertex.index], blend, "ADD")
unweighted=sum(not any(group.weight > 0 for group in vertex.groups) for vertex in body.data.vertices)
assert unweighted==0, f'Automatic binding left {unweighted} vertices without weights'
if rigid_prop is not None:
    if args.legacy_accessory == "raider_grunt":
        # The narrow disconnected strip has no continuous surface to bind.
        bpy.data.objects.remove(rigid_prop, do_unlink=True)
        rigid_prop = None
if rigid_prop is not None:
    if args.twin_axe_fit or args.starver_knife_fit:
        # Match the accessory to the glove geometry in the source mesh.
        if args.starver_knife_fit:
            palm = Vector((-.45, .35, .77))
            handle = Vector((-.44, .04, .63))
            glove_x, glove_y, glove_bottom, glove_top = -.39, .28, .68, .85
        else:
            palm = Vector((-.35, .31, .83))
            handle = Vector((-.387, -.037, .88))
            glove_x, glove_y, glove_bottom, glove_top = -.30, .23, .76, .91
        rigid_prop.data.transform(Matrix.Translation(palm - handle))
        grip_group = body.vertex_groups.get(prop_hand)
        for vertex in body.data.vertices:
            x, y, z = vertex.co
            if x < glove_x and y > glove_y and glove_bottom < z < glove_top:
                for weight in list(vertex.groups):
                    body.vertex_groups[weight.group].remove([vertex.index])
                grip_group.add([vertex.index], 1.0, "REPLACE")
    if args.split_raider_shield:
        corners = [Vector(point) for point in rigid_prop.bound_box]
        center = sum(corners, Vector()) / len(corners)
        grip = target.data.bones[prop_hand].head_local + Vector((.04, -.12, .10))
        rigid_prop.data.transform(Matrix.Translation(grip - center))
    for prop, hand in ((rigid_prop, prop_hand), (offhand_prop, "hand_l")):
        if prop is None:
            continue
        prop.parent = target
        group = prop.vertex_groups.new(name=hand)
        group.add(list(range(len(prop.data.vertices))), 1.0, "REPLACE")
        prop.modifiers.new("Rigid hand grip", "ARMATURE").object = target
source.hide_render=True
source_rest={bone.name:bone.matrix_local.copy() for bone in source.data.bones}
order=sorted(target.pose.bones,key=lambda bone:len(bone.parent_recursive))
baked=[]; scene=bpy.context.scene;scene.render.fps=24
clip_sources = [('Idle','Idle_Loop'),('Walk','Walk_Loop'),('Shoot','Pistol_Shoot'),('Melee','Punch_Cross'),('Death','Death01')]
if args.samurai_fit or args.combat_reaction_clips:
    clip_sources.extend([("Hit", "Hit_Chest"), ("CoverStudy", "Crouch_Idle_Loop")])
if args.support_clips or args.dust_preacher_fit:
    clip_sources.append(("PsiCast", "Spell_Simple_Shoot"))
if args.support_clips:
    clip_sources.append(("MedicalAidPrototype", "Fixing_Kneeling"))
for label, original in clip_sources:
    action=clips[original];source.animation_data.action=action
    if action.slots:source.animation_data.action_slot=action.slots[0]
    first,last=action.frame_range;count=max(1,round(last-first))
    output=bpy.data.actions.new(label);output.use_fake_user=True
    target.animation_data_create();target.animation_data.action=output
    previous={}
    for frame in range(count+1):
        at=first+(last-first)*frame/count;scene.frame_set(math.floor(at),subframe=at-math.floor(at))
        poses={}
        progress = frame / count
        swing = math.sin(math.pi * progress) ** 2
        arm_rotation = Quaternion((0, 0, 1), math.radians((progress - 0.5) * 95 * swing)) @ Quaternion(
            (1, 0, 0), math.radians(-72 * swing)
        )
        if label == "Shoot":
            # Keep the launch shoulder in front of the heavy chest plate.
            recoil = math.exp(-((progress - 0.48) / 0.16) ** 2)
            aim = -35 if args.split_raider_rifle else -67
            arm_rotation = Quaternion((1, 0, 0), math.radians(aim - 9 * recoil))
        for bone in order:
            rest=bone.bone.matrix_local
            authored_bone = source.pose.bones.get(bone.name)
            if authored_bone is None:
                # The upper arms brace while walking and swing forward during the attack.
                wave = math.sin(math.tau * progress) * (1 if bone.name.endswith("_l") else -1)
                angle = -44 * swing if label == "Melee" else (12 * wave if label == "Walk" else 3 * wave)
                rotation = Quaternion((1, 0, 0), math.radians(angle)) @ rest.to_quaternion()
                location = Vector()
            else:
                rotation = authored_bone.matrix.to_quaternion()
                location = authored_bone.location
            if args.samurai_fit and authored_bone is not None:
                # Apply the authored motion relative to its rest pose so the
                # reconstructed wide stance is not collapsed into the UAL bind.
                rotation = rotation @ source_rest[bone.name].to_quaternion().inverted() @ rest.to_quaternion()
            if args.acid_psychic_fit and label == "PsiCast" and (
                bone.name == "upperarm_l" or any(parent.name == "upperarm_l" for parent in bone.parent_recursive)
            ):
                rotation = Quaternion((1, 0, 0), math.radians(-18 * swing)) @ rest.to_quaternion()
                location = Vector()
            plant_feet = (args.samurai_fit and label in ("Idle", "Shoot", "Melee", "Hit")) or (
                (args.redline_runner_fit or args.longcoat_gunner_fit or rifle_coat_fit
                 or args.magenta_pistol_fit or args.silver_pistol_fit or args.rail_sniper_fit
                 or args.heavy_breacher_fit or args.armored_vanguard_fit or args.red_enforcer_fit
                 or args.drone_handler_fit or args.yellow_strike_fit or args.blue_scout_fit) and label == "Shoot"
            )
            if plant_feet and (
                bone.name in ("root", "pelvis") or bone.name.startswith(("thigh_", "calf_", "foot_", "ball_"))
            ):
                rotation = rest.to_quaternion()
                location = Vector()
            if args.samurai_fit and label in ("Melee", "Shoot") and (
                bone.name == "upperarm_r" or any(parent.name == "upperarm_r" for parent in bone.parent_recursive)
            ):
                rotation = arm_rotation @ rest.to_quaternion()
                location = Vector()
            if rifle_coat_fit and label == "Shoot" and (
                bone.name == "upperarm_r" or any(parent.name == "upperarm_r" for parent in bone.parent_recursive)
            ):
                aim = -54 if args.dreadlock_rifle_fit else -24
                rotation = Quaternion((1, 0, 0), math.radians(aim + 6 * recoil)) @ rest.to_quaternion()
                location = Vector()
            if (args.rail_sniper_fit or args.harpoon_gunner_fit or args.scrap_sniper_fit
                    or args.split_nailgun or args.preserve_ranged_grip) and label == "Shoot":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "root":
                    location = rest.to_3x3().inverted() @ Vector((0, .035 * recoil, 0))
            if args.raider_drone_fit and label == "Shoot":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "lowerarm_l" or any(parent.name == "lowerarm_l" for parent in bone.parent_recursive):
                    rotation = Quaternion((1, 0, 0), math.radians(-18 * recoil)) @ rotation
            if (args.dust_preacher_fit or args.preserve_ranged_grip) and label == "PsiCast":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "lowerarm_l" or any(parent.name == "lowerarm_l" for parent in bone.parent_recursive):
                    rotation = Quaternion((1, 0, 0), math.radians(-32 * swing)) @ rotation
            if args.preserve_ranged_grip and label == "MedicalAidPrototype":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "lowerarm_r" or any(parent.name == "lowerarm_r" for parent in bone.parent_recursive):
                    rotation = Quaternion((1, 0, 0), math.radians(-25 * swing)) @ rotation
            if args.raider_thrower_fit and label == "Shoot":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "upperarm_r" or any(parent.name == "upperarm_r" for parent in bone.parent_recursive):
                    windup = math.exp(-((progress - .24) / .16) ** 2)
                    release = math.exp(-((progress - .62) / .20) ** 2)
                    rotation = Quaternion((1, 0, 0), math.radians(35 * windup - 95 * release)) @ rotation
            if (args.twin_axe_fit or args.split_chain_hook or args.cyber_jaw_fit) and label == "Melee":
                rotation = rest.to_quaternion()
                location = Vector()
                arm = "upperarm_l" if args.split_chain_hook else "upperarm_r"
                if bone.name == arm or any(parent.name == arm for parent in bone.parent_recursive):
                    rotation = Quaternion((1, 0, 0), math.radians(-38 * swing)) @ rotation
            if args.starver_lunge and label == "Melee":
                rotation = rest.to_quaternion()
                location = Vector()
                if bone.name == "root":
                    location = rest.to_3x3().inverted() @ Vector((0, -.12 * swing, 0))
                if bone.name == "upperarm_r" or any(parent.name == "upperarm_r" for parent in bone.parent_recursive):
                    rotation = Quaternion((1, 0, 0), math.radians(-18 * swing)) @ rotation
            if (args.starver_lunge or args.preserve_ranged_grip) and label == "Walk":
                rotation = rest.to_quaternion().slerp(rotation, .30)
                location *= .30
            desired=rotation.to_matrix().to_4x4()
            if bone.parent:
                relative=bone.parent.bone.matrix_local.inverted()@rest
                head_transform=poses[bone.parent.name]@relative
            else:head_transform=rest
            desired.translation=head_transform@location
            poses[bone.name]=desired
            options={} if bone.parent is None else {'parent_matrix':poses[bone.parent.name], 'parent_matrix_local':bone.parent.bone.matrix_local}
            bone.matrix_basis=bone.bone.convert_local_to_pose(desired,rest,invert=True,**options)
            bone.rotation_mode='QUATERNION'
            if bone.name in previous:bone.rotation_quaternion.make_compatible(previous[bone.name])
            previous[bone.name]=bone.rotation_quaternion.copy()
            bone.keyframe_insert('location',frame=frame);bone.keyframe_insert('rotation_quaternion',frame=frame)
    baked.append(output)
    print('UNARMED175_CLIP',label,count+1,flush=True)
target.animation_data.action=None
if args.raider_drone_fit or args.split_nailgun or args.raider_thrower_fit:
    muzzle = (target.data.bones[prop_hand].tail_local.copy() if args.raider_thrower_fit else
              min((vertex.co for vertex in rigid_prop.data.vertices), key=lambda point: point.y).copy())
    bpy.context.view_layer.objects.active = target
    bpy.ops.object.mode_set(mode="EDIT")
    socket = target.data.edit_bones.new("WeaponMuzzle")
    socket.parent = target.data.edit_bones[prop_hand]
    socket.head = muzzle
    socket.tail = muzzle + Vector((0, -.05, 0))
    bpy.ops.object.mode_set(mode="OBJECT")
for action in baked:
    track=target.animation_data.nla_tracks.new();track.name=action.name
    strip=track.strips.new(action.name,0,action);track.mute=True
for obj in bpy.context.scene.objects:obj.select_set(obj in [target,body,rigid_prop,offhand_prop])
bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(folder/'human.blend'))
bpy.ops.export_scene.gltf(filepath=str(folder/'human.glb'),export_format='GLB',use_selection=True,
    export_animations=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_frame_range=False)
(folder/'binding.json').write_text(json.dumps({'vertices':len(body.data.vertices),'unweighted':unweighted,'provisional_weights':filled,'coat_vertices_corrected':coat_corrected,
    'clips':[action.name for action in baked],'scope':'First automatic binding; deformation/artistic review required'},indent=2))
print('UNARMED175_BOUND',flush=True)
