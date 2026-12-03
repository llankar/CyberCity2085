"""Place shared wall, laboratory, clinic and freight assets on surveyed interiors."""
import json
import math
import os
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
from interior_batch import AGED_CONCRETE_INTERIORS, INTERIORS, MAPS, OUTPUT, STEEL_COPING_SWATCHES, wall_surface_source
from create_hardsurface_crate import box, make_material, texture_box_top
from interior_furniture import (
    build_bed, build_containment_chamber, build_medical_scanner, build_rack, build_security_bay,
    build_checkpoint_fixture, build_industrial_fixture, build_safehouse_fixture, build_server_bank,
    build_diagnostic_bench, build_facility_fixture, build_floor_grate, build_operating_table,
    merge_fixture_meshes,
)
from library_placement import place, reset_library_cache
from service_wall_finish import fit_wall_footprint, project_wall_cap



def build_atrium_floor(geometry, floor, trim, grid, canvas):
    gw, gh = grid
    cw, ch = canvas

    def surface(label, polygons, levels, material):
        vertices, faces = [], []
        for polygon in polygons:
            first = len(vertices)
            vertices.extend((px*gw/cw-gw/2,gh/2-py*gh/ch,z) for (px,py),z in zip(polygon,levels))
            face = tuple(range(first,len(vertices)))
            if len(face) == 3:
                a,b,c = (Vector(vertices[index]) for index in face)
                if (b-a).cross(c-a).z < 0:
                    face = tuple(reversed(face))
            faces.append(face)
        mesh = bpy.data.meshes.new(label)
        mesh.from_pydata(vertices, [], faces)
        mesh.materials.append(material)
        uv = mesh.uv_layers.new()
        for loop in mesh.loops:
            x,y,_ = vertices[loop.vertex_index]
            uv.data[loop.index].uv = (x/gw+.5,y/gh+.5)
        bpy.context.collection.objects.link(bpy.data.objects.new(label, mesh))

    surface("Atrium upper floor", geometry["deck"], [-.025]*3, floor)
    surface("Atrium recessed level", geometry["street"], [-1.85]*3, floor)
    surface("Atrium shaft sides", [(a,b,b,a) for a,b in geometry["edges"]],
            [-.025,-.025,-1.85,-1.85], trim)


def build(name):
    reset_library_cache()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    survey = json.loads((MAPS / f"{name}.wall-traces.json").read_text())
    gw, gh = json.loads((MAPS / f"{name}.walls.json").read_text())["grid"]
    cw, ch = survey["canvas_size"]
    out = OUTPUT / name
    manifest = json.loads((out / "fixtures.json").read_text())
    selected = manifest["selected"]
    library = OUTPUT.parents[2] / "environment-library/assets"
    labs = {
        "pod": OUTPUT.parent / "blacksite339/shared_pods.glb",
        "crate": library / "cargo_crate274/model.glb",
        "machine": library / "industrial_service267/model.glb",
    }
    wall = library / "service_wall269_factory/model.glb"
    ruined = name.startswith("wasteland_")
    if ruined and name.endswith("_detention_block"):
        aged_cell_steel = make_material("Wasteland cell oxidized steel", (.041,.035,.025,1), .42,.84)
        interlock = make_material("Wasteland cell red indicator", (.42,.055,.018,1), .15,.61,.36)
    metro = name == "city_transit_metro_interchange"
    steel = make_material("Interior service steel", (.038,.063,.075,1) if metro else (.13,.19,.22,1), .5,.68 if metro else .58)
    linen = make_material("Treatment linen", (.25,.22,.17,1) if ruined else (.48,.58,.60,1), 0,.85)
    blanket_surface = None
    blanket_source = OUTPUT / "clinic_blanket_source.png"
    if name.endswith("_medical_clinic") and blanket_source.is_file():
        blanket_surface = make_material("Original clinic blanket", (.06,.17,.21,1), 0,.87)
        nodes = blanket_surface.node_tree.nodes
        swatch = nodes.new("ShaderNodeTexImage")
        swatch.image = bpy.data.images.load(str(blanket_source), check_existing=True)
        blanket_surface.node_tree.links.new(swatch.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    diagnostic_display = None
    display_family = "blacksite" if name == "city_interior_blacksite_lab" else "clinic"
    display_source = OUTPUT / f"{display_family}_display_source.png"
    if name.endswith(("_medical_clinic", "_emergency_medbay", "_blacksite_lab")) and display_source.is_file():
        diagnostic_display = make_material(f"Original {display_family} display", (.035,.18,.26,1), 0,.60,.5)
        nodes, links = diagnostic_display.node_tree.nodes, diagnostic_display.node_tree.links
        image = nodes.new("ShaderNodeTexImage")
        image.image = bpy.data.images.load(str(display_source), check_existing=True)
        shader = nodes["Principled BSDF"]
        links.new(image.outputs["Color"], shader.inputs["Base Color"])
        links.new(image.outputs["Color"], shader.inputs["Emission Color"])
    trim = make_material("Equipment enamel", (.24,.15,.075,1) if ruined else (.05,.21,.28,1), .18,.65)
    ruined_clinic = name.endswith("_ruined_clinic")
    emergency_medbay = name.endswith("_emergency_medbay")
    salvaged_medical = ruined_clinic or emergency_medbay
    if salvaged_medical:
        stretcher_frame = make_material("Oxidized stretcher steel", (.048,.061,.056,1), .46,.76)
        stretcher_pad = make_material("Worn stretcher vinyl", (.032,.063,.057,1), 0,.89)
    partition_cap = make_material("Partition cap", (.047,.030,.018,1) if ruined else (.017,.032,.044,1), .28,.79)
    cabinet_finish = partition_cap
    cabinet_maps = OUTPUT.parents[2] / "sources/environment169/blue_metal_plate"
    if "cabinet" in selected.values() and all(
        (cabinet_maps / filename).is_file() for filename in ("nor_gl.jpg", "rough.jpg")
    ):
        cabinet_finish = make_material(
            "Cabinet worn enamel", (.072,.049,.031,1) if ruined else (.035,.065,.088,1), .25,.69
        )
        nodes, links = cabinet_finish.node_tree.nodes, cabinet_finish.node_tree.links
        surface = nodes["Principled BSDF"]
        roughness = nodes.new("ShaderNodeTexImage")
        roughness.image = bpy.data.images.load(str(cabinet_maps / "rough.jpg"), check_existing=True)
        roughness.image.colorspace_settings.name = "Non-Color"
        links.new(roughness.outputs["Color"], surface.inputs["Roughness"])
        normal_texture = nodes.new("ShaderNodeTexImage")
        normal_texture.image = bpy.data.images.load(str(cabinet_maps / "nor_gl.jpg"), check_existing=True)
        normal_texture.image.colorspace_settings.name = "Non-Color"
        normal = nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = .25
        links.new(normal_texture.outputs["Color"], normal.inputs["Color"])
        links.new(normal.outputs["Normal"], surface.inputs["Normal"])
    ballast = make_material("Track bed", (.014,.018,.020,1) if metro else (.047,.052,.053,1), .07,.93)
    sleeper_material = make_material("Carbon-stained sleepers", (.009,.014,.018,1), .02,.92) if metro else partition_cap
    rail = make_material("Rail steel", (.18,.22,.25,1), .82,.42)
    if metro:
        metro_rail = make_material("Metro polished railhead", (.34,.39,.43,1), .62,.32)
    stair_nosing = make_material("Amber stair nosing", (.58,.29,.042,1), .29,.62) if (
        name in {"city_transit_metro_interchange", "cybercity_inner_13_warehouse_floor"}) else None
    upholstery = make_material("Lobby upholstery", (.16,.085,.045,1) if ruined else (.08,.20,.23,1), 0,.86)
    if name == "city_interior_medical_clinic":
        upholstery = make_material("Clinic blue vinyl", (.021,.085,.105,1), 0,.68)
    abandoned_shelter = name.endswith("_abandoned_safehouse")
    if abandoned_shelter:
        salvaged_seat_frame = make_material("Safehouse oxidized seat frame", (.046,.034,.022,1), .28,.86)
        salvaged_seat_fabric = make_material("Safehouse worn upholstery", (.068,.050,.035,1), 0,.94)
    leaves = make_material("Indoor foliage", (.07,.19,.09,1), 0,.86)
    worktop = make_material("Brushed equipment worktop", (.055,.078,.090,1), .58,.63)
    cafe = name.endswith("_cyber_cafe")
    blacksite = name == "city_interior_blacksite_lab"
    apartment_shelter = name.endswith("_apartment_shelter")
    looted_vault = name.endswith("_looted_vault")
    bunker = name.endswith("_bunker_command_post")
    depot = name.endswith("_maintenance_depot")
    relay_room = name.endswith("_data_relay_room")
    detention = name.endswith("_detention_block")
    underground_market = name.endswith("_underground_market")
    police_records = name.endswith("_police_records")
    corporate_lobby = name == "city_interior_corporate_lobby"
    if corporate_lobby:
        lobby_seat_fabric = make_material("Corporate lobby blue upholstery", (.027,.068,.093,1), 0,.78)
    command_deck = name == "city_interior_command_deck"
    command_interior = name.endswith("_control_center") or command_deck
    data_vault = name.endswith("_data_vault")
    server_room = name.endswith("_server_room")
    penthouse = name.endswith("_penthouse_atrium")
    warehouse = name == "cybercity_inner_13_warehouse_floor"
    if warehouse:
        warehouse_drum = make_material("Warehouse dark drum enamel", (.027,.050,.059,1), .39,.83)
        stair_nosing = make_material("Warehouse worn stair marking", (.28,.13,.027,1), .18,.88)
    service_tunnel = name.endswith(("_service_tunnel", "_maintenance_tunnel"))
    if service_tunnel:
        pipe_steel = make_material("Tunnel aged conduit steel", (.039,.048,.052,1), .56,.76)
    checkpoint = name == "city_industrial_security_checkpoint"
    residential_partitions = name.endswith("_apartment_block")
    if residential_partitions:
        apartment_fabric = make_material("Apartment worn brown upholstery", (.18,.083,.046,1), 0,.91)
    illustrated_family = next((family for applies, family in (
        (cafe, "cafe"), (blacksite, "Blacksite"), (apartment_shelter, "shelter"),
        (ruined_clinic, "ruined clinic"), (looted_vault, "vault"), (bunker, "bunker"),
        (depot, "maintenance depot"), (relay_room, "relay room"), (detention, "detention block"),
        (underground_market, "underground market"), (abandoned_shelter, "abandoned safehouse"),
        (police_records, "police records"), (corporate_lobby, "corporate lobby"),
        (command_interior, "command interior"), (data_vault, "data vault"),
        (server_room, "server room"), (penthouse, "penthouse"), (warehouse, "warehouse"),
        (service_tunnel, "service tunnel"), (checkpoint, "checkpoint"),
        (residential_partitions, "apartment block"),
    ) if applies), None)
    if illustrated_family is not None:
        artwork_surface = "surface" if apartment_shelter or ruined_clinic or detention or abandoned_shelter else "worktop"
        illustrated_worktop = make_material(f"Original {illustrated_family} {artwork_surface} artwork", (.2,.2,.2,1), 0,.83)
        nodes = illustrated_worktop.node_tree.nodes
        artwork = nodes.new("ShaderNodeTexImage")
        artwork.image = bpy.data.images.load(str(MAPS / f"{name}.png"))
        illustrated_worktop.node_tree.links.new(artwork.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
    floor = make_material("Original interior floor", (.13,.15,.17,1), .05,.84)
    nodes = floor.node_tree.nodes
    texture = nodes.new("ShaderNodeTexImage")
    texture.image = bpy.data.images.load(str(out / "floor.png"))
    floor.node_tree.links.new(texture.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])

    def project_work_surface(surface, x, y, transform=None, *, material=None):
        mesh = surface.data
        mesh.materials.append(illustrated_worktop if material is None else material)
        uv = mesh.uv_layers.active
        for face in mesh.polygons:
            if face.normal.z < .9:
                continue
            face.material_index = 1
            for index in face.loop_indices:
                vertex = mesh.vertices[mesh.loops[index].vertex_index].co
                point = Vector((x+vertex.x, y+vertex.y, vertex.z))
                if transform is not None:
                    point = transform @ point
                uv.data[index].uv = (point.x/gw+.5, point.y/gh+.5)

    if blacksite:
        specimen_pod_materials = {
            "Lab containment blue glass": make_material(
                "Blacksite teal specimen shell", (.012,.21,.17,1), .3,.15),
            "Lab cyan instrumentation": make_material(
                "Blacksite teal specimen instrumentation", (.015,.62,.38,1), .3,.24, 1.4),
        }
    if penthouse:
        atrium_leaf = make_material("Atrium deep foliage", (.033,.079,.026,1), 0,.88)
        atrium_vessel = make_material("Atrium graphite planter", (.038,.043,.049,1), .34,.74)
        illustrated_water = illustrated_worktop.copy()
        illustrated_water.name = "Original penthouse fountain water"
        water_shader = illustrated_water.node_tree.nodes["Principled BSDF"]
        water_shader.inputs["Roughness"].default_value = .32

    if command_interior:
        command_wall_display = make_material("Original command wall display", (.02,.08,.12,1), 0,.55,.32)
        nodes = command_wall_display.node_tree.nodes
        image = nodes.new("ShaderNodeTexImage")
        image.image = artwork.image
        shader = nodes["Principled BSDF"]
        command_wall_display.node_tree.links.new(image.outputs["Color"], shader.inputs["Base Color"])
        command_wall_display.node_tree.links.new(image.outputs["Color"], shader.inputs["Emission Color"])

    console_glass = make_material("Console low-light display", (.018,.17,.22,1), .12,.40, .18)
    screen = make_material("Terminal display", (.035,.52,.67,1), .08,.32)
    shader = screen.node_tree.nodes["Principled BSDF"]
    shader.inputs["Emission Color"].default_value = (.035,.52,.67,1)
    shader.inputs["Emission Strength"].default_value = .4
    server_map = name in {
        "cybercity_inner_05_server_room", "cybercity_inner_15_data_vault", "city_interior_server_room",
        "city_industrial_data_vault",
    }
    if bunker:
        bunker_canvas = make_material("Bunker worn sandbag canvas", (.15,.105,.060,1), 0,.93)
        bunker_crate = make_material("Bunker olive crate enamel", (.063,.071,.036,1), .32,.83)
        bunker_furniture = make_material("Bunker dark furniture steel", (.035,.038,.027,1), .38,.82)
        bunker_display = make_material("Bunker dim terminal glass", (.018,.095,.075,1), .12,.49,.035)
    if apartment_shelter:
        shelter_wood = make_material("Shelter worn plank wood", (.14,.086,.045,1), 0,.86)
        shelter_iron = make_material("Shelter oxidized angle iron", (.055,.042,.031,1), .40,.81)
        bedding_canvas = make_material("Shelter faded canvas", (.092,.085,.061,1), 0,.94)
        bedding_blankets = (
            make_material("Shelter olive blanket", (.063,.071,.043,1), 0,.96),
            make_material("Shelter faded teal blanket", (.034,.063,.065,1), 0,.94),
            make_material("Shelter patched brown blanket", (.079,.055,.041,1), 0,.96),
        )
    collapsed_tunnel = name.endswith("_collapsed_tunnel")
    if collapsed_tunnel:
        slab_top = make_material("Original tunnel slab artwork", (.15,.14,.12,1), 0,.93)
        artwork = slab_top.node_tree.nodes.new("ShaderNodeTexImage")
        artwork.image = bpy.data.images.load(str(MAPS / f"{name}.png"))
        slab_top.node_tree.links.new(artwork.outputs["Color"],
                                     slab_top.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    if looted_vault:
        steel = make_material("Vault oxidized steel", (.051,.045,.037,1), .46,.78)
        vault_marker = make_material("Vault red marker lens", (.48,.025,.012,1), .14,.48,.35)
    concrete_partitions = residential_partitions or name.endswith(AGED_CONCRETE_INTERIORS)
    train_tunnel = name == "city_transit_train_tunnel"
    industrial_partitions = service_tunnel or data_vault or metro or train_tunnel
    if not collapsed_tunnel and not penthouse:
        finish = "Wasteland" if concrete_partitions and not residential_partitions else "industrial" if industrial_partitions else "interior"
        wall_top = make_material(f"Original {finish} wall top artwork", (.15,.14,.12,1), 0,.93)
        artwork = wall_top.node_tree.nodes.new("ShaderNodeTexImage")
        artwork.image = bpy.data.images.load(str(MAPS / f"{name}.png"))
        wall_top.node_tree.links.new(artwork.outputs["Color"],
                                     wall_top.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    if concrete_partitions:
        finish = "Residential worn plaster" if residential_partitions else "Wasteland aged concrete"
        aged_concrete = make_material(finish, (.28,.25,.21,1), 0,.88)
        nodes = aged_concrete.node_tree.nodes
        links = aged_concrete.node_tree.links
        concrete = wall_surface_source(name)
        for filename, socket in (("diff.jpg", "Base Color"), ("rough.jpg", "Roughness")):
            layer = nodes.new("ShaderNodeTexImage")
            image_path = out / "aged_concrete_diffuse.jpg" if socket == "Base Color" else concrete / filename
            layer.image = bpy.data.images.load(str(image_path))
            if socket == "Roughness":
                layer.image.colorspace_settings.name = "Non-Color"
            links.new(layer.outputs["Color"], nodes["Principled BSDF"].inputs[socket])
        normal_texture = nodes.new("ShaderNodeTexImage")
        normal_texture.image = bpy.data.images.load(str(concrete / "nor_gl.jpg"))
        normal_texture.image.colorspace_settings.name = "Non-Color"
        normal = nodes.new("ShaderNodeNormalMap")
        normal.inputs["Strength"].default_value = .8
        links.new(normal_texture.outputs["Color"], normal.inputs["Color"])
        links.new(normal.outputs["Normal"], nodes["Principled BSDF"].inputs["Normal"])
    if underground_market:
        stall_canvas = []
        for color in ("olive", "rust", "tan"):
            material = make_material(f"Original market canvas {color}", (.08,.06,.04,1), 0,.95)
            nodes = material.node_tree.nodes
            texture = nodes.new("ShaderNodeTexImage")
            texture.image = bpy.data.images.load(str(out / f"stall_canvas_{color}.png"))
            material.node_tree.links.new(texture.outputs["Color"], nodes["Principled BSDF"].inputs["Base Color"])
            stall_canvas.append(material)
    if relay_room:
        relay_server_frame = make_material("Relay oxidized cabinet frame", (.028,.035,.032,1), .46,.84)
    server_housing = make_material("Server bank graphite", (.025,.041,.053,1), .59,.64) if server_map or bunker or relay_room or command_deck else None
    warning = make_material("Checkpoint amber hardware", (.48,.24,.045,1), .55,.51) if checkpoint else None
    if depot:
        depot_warning = make_material("Depot worn yellow paint", (.27,.145,.026,1), .12,.88)
        depot_pit_steel = make_material("Depot dark inspection steel", (.032,.036,.034,1), .41,.82)
    textured_partitions = metro or emergency_medbay or relay_room or server_map or service_tunnel or penthouse or name in {
        "city_interior_blacksite_lab", "city_interior_medical_clinic",
        "city_interior_safehouse", "city_interior_cyber_cafe",
        "cybercity_inner_10_penthouse_atrium",
        "cybercity_inner_13_warehouse_floor", "cybercity_inner_14_detention_block",
        "city_interior_police_records", "cybercity_inner_08_police_records",
        "city_interior_control_center", "cybercity_inner_01_control_center",
        "cybercity_inner_03_research_lab", "cybercity_inner_06_blacksite_lab",
        "cybercity_inner_02_safehouse", "cybercity_inner_04_medical_clinic",
        "cybercity_inner_11_cyber_cafe", "city_interior_command_deck",
        "city_interior_corporate_lobby", "cybercity_inner_07_corporate_lobby",
    }
    steel_coping = None
    if name in STEEL_COPING_SWATCHES:
        steel_coping = make_material("Illustrated steel partition coping", (.15,.14,.12,1), .14,.82)
        artwork = steel_coping.node_tree.nodes.new("ShaderNodeTexImage")
        artwork.image = bpy.data.images.load(str(out / "steel_coping.png"))
        steel_coping.node_tree.links.new(
            artwork.outputs["Color"], steel_coping.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
        )
    partition_meshes = []
    partition_caps = []
    closed_wall_ids = {"west_wall", "east_wall", "north_wall", "south_wall"}
    split_wall_ids = (closed_wall_ids - {"south_wall"}) | {"south_wall_w", "south_wall_e"}
    north_split_ids = (closed_wall_ids - {"north_wall"}) | {"north_wall_w", "north_wall_e"}
    north_split_layouts = (north_split_ids, north_split_ids | {"north_wall_c"},
                           north_split_ids | {"north_wall_mid"})
    double_split_ids = {"west_wall", "east_wall", "north_wall_w", "north_wall_e",
                        "south_wall_w", "south_wall_e"}
    layouts = (closed_wall_ids, split_wall_ids, double_split_ids,
               double_split_ids | {"north_wall_c"},
               double_split_ids | {"north_wall_c", "south_wall_c"})
    if not collapsed_tunnel and not concrete_partitions:
        layouts += north_split_layouts
    rail_end_walls = {"west_n_wall", "west_s_wall", "east_n_wall", "east_s_wall"}
    if train_tunnel:
        layouts += (rail_end_walls | {"north_wall", "south_wall"},)
    perimeter = {
        row["id"]: row["rect"] for row in survey["walls"]
        if any(row["id"] in layout for layout in layouts)
        and "rect" in row and selected.get(row["id"]) == "wall"
    }
    if perimeter.keys() not in layouts:
        perimeter.clear()
    # These two layouts use different boundary names or omit the north run.
    if name == "city_interior_penthouse_atrium":
        edge_ids = {"west_edge", "east_edge", "north_edge_w", "north_edge_e", "south_edge"}
        perimeter = {row["id"]: row["rect"] for row in survey["walls"] if row["id"] in edge_ids}
    elif name == "city_interior_command_deck":
        command_ids = {"west_wall", "east_wall", "south_wall_w", "south_wall_e"}
        perimeter = {row["id"]: row["rect"] for row in survey["walls"] if row["id"] in command_ids}
    elif name in {"city_industrial_security_checkpoint", "city_interior_police_records"}:
        perimeter = {row["id"]: row["rect"] for row in survey["walls"]
                     if row["id"] in {"west_wall", "east_wall"}}
    for row in survey["walls"] + manifest.get("decorative", []):
        identifier = row["id"]
        kind = selected.get(identifier, row.get("model"))
        if kind is None:
            continue
        group = bpy.data.objects.new("Occludable_" + identifier, None)
        bpy.context.collection.objects.link(group)
        if kind == "cell_front":
            (left,row_y),(right,_) = row["points"]
            row_prefix = {
                "north_cells_front": "north_cell_",
                "south_cells_front": "south_cell_",
                "cells_n_front": "n_cell_",
                "cells_s_front": "s_cell_",
            }[identifier]
            dividers = sorted(
                wall["points"][0][0] for wall in survey["walls"]
                if wall["id"].startswith(row_prefix)
                and wall["id"][len(row_prefix):].isdigit()
            )
            boundaries = [left, *dividers, right]
            depth = row["width"]*gh/ch
            y = gh/2-row_y*gh/ch
            frame_finish = aged_cell_steel if ruined else steel
            for bay, (start, end) in enumerate(zip(boundaries, boundaries[1:])):
                span = (end-start)*gw/cw
                x = (start+end)*gw/cw/2-gw/2
                for z in (.09,1.43):
                    frame = box("Cell front steel frame", (x,y,z),
                                (span/2,depth*.44,.09),frame_finish,.018)
                    frame.parent = group
                    project_work_surface(frame, x, y)
                for offset in (-.36,.36):
                    box("Cell front armor panel", (x+offset*span,y,.76),
                        (span*.13,depth*.39,.65),partition_cap,.02).parent = group
                for bar in (-2,-1,0,1,2):
                    box("Cell front vertical bar", (x+bar*span*.083,y,.76),
                        (.035,depth*.12,.64),frame_finish,.008).parent = group
                if not ruined or bay in (1,3):
                    box("Cell interlock indicator", (x,y,1.43), (span*.13,depth*.47,.026),
                        interlock if ruined else screen,.008).parent = group
            merge_fixture_meshes(group, "Detention cell frontage")
            continue
        if kind == "pipe":
            pipe_material = pipe_steel if service_tunnel else steel
            radius = row["width"] * gw/cw/2
            points = [Vector((px*gw/cw-gw/2, gh/2-py*gh/ch, radius+.07))
                      for px,py in row["points"]]
            for start,end in zip(points,points[1:]):
                axis = end-start
                bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius,
                                                    depth=axis.length, location=(start+end)/2)
                segment = bpy.context.object
                segment.name = identifier
                segment.rotation_euler = axis.to_track_quat("Z","Y").to_euler()
                segment.data.materials.append(pipe_material)
                segment.parent = group
                if (service_tunnel or collapsed_tunnel) and axis.length > radius*4:
                    for fraction in (.18,.82):
                        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=radius*1.23,
                                                            depth=radius*.45, location=start.lerp(end,fraction))
                        collar = bpy.context.object
                        collar.name = identifier + " bolted coupling"
                        collar.rotation_euler = segment.rotation_euler
                        collar.data.materials.append(partition_cap)
                        collar.parent = group
            for point in points:
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=radius, location=point)
                joint = bpy.context.object
                joint.name = identifier + " elbow"
                joint.data.materials.append(pipe_material)
                joint.parent = group
            continue
        if kind in {"partition", "rubble"}:
            outline = manifest["outlines"][identifier]
            outline = [(px*gw/cw-gw/2, gh/2-py*gh/ch) for px,py in outline]
            if sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(outline, outline[1:]+outline[:1])) < 0:
                outline.reverse()
            count = len(outline)
            faces = [tuple(reversed(range(count)))]
            if kind == "rubble":
                triangles = tessellate_polygon([[Vector((x,y,0)) for x,y in outline]])
                faces.extend(tuple(index+count for index in triangle) for triangle in triangles)
            else:
                faces.append(tuple(range(count,2*count)))
            top_face_count = len(faces)
            faces.extend((i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count))
            mesh = bpy.data.meshes.new(identifier)
            partition_height = .92 if identifier == "reception_counter" else 1.50
            if kind == "partition":
                xs, ys = zip(*outline)
                left, right, bottom, upper = min(xs), max(xs), min(ys), max(ys)
            if partition_height == 1.50 and kind == "partition":
                layers = {layer for x1, x2, y1, y2, layer in partition_caps
                          if min(right, x2) > max(left, x1) and min(upper, y2) > max(bottom, y1)}
                layer = 0
                while layer in layers:
                    layer += 1
                partition_caps.append((left, right, bottom, upper, layer))
                # Keep the surveyed footprints while separating coincident faces.
                partition_height += .004 * layer
            top = [(x,y,partition_height if kind == "partition" else .42+(i%4)*.15)
                   for i,(x,y) in enumerate(outline)]
            mesh.from_pydata([(x,y,0) for x,y in outline]+top, [], faces)
            concrete_rubble = concrete_partitions and kind == "rubble"
            projected_top = collapsed_tunnel or kind == "partition"
            mesh.materials.append(aged_concrete if concrete_partitions else steel)
            if projected_top or not concrete_partitions:
                mesh.materials.append((slab_top if collapsed_tunnel else
                                       illustrated_worktop if penthouse else steel_coping or wall_top)
                                      if projected_top else partition_cap)
                for face in mesh.polygons[1:top_face_count]:
                    face.material_index = 1
            if concrete_partitions or kind == "partition":
                uv = mesh.uv_layers.new(name="Panel UV")
                for face in mesh.polygons[:top_face_count]:
                    for loop in face.loop_indices:
                        x,y,_ = mesh.vertices[mesh.loops[loop].vertex_index].co
                        if steel_coping and kind == "partition" and face.index > 0:
                            if right - left >= upper - bottom:
                                uv.data[loop].uv = (x / 4.0, (y - bottom) / (upper - bottom))
                            else:
                                uv.data[loop].uv = (y / 4.0, (x - left) / (right - left))
                        else:
                            uv.data[loop].uv = ((x/gw+.5,y/gh+.5) if projected_top and face.index > 0
                                                 else (x/1.7,y/1.7))
                u_start = 0
                for edge, face in enumerate(mesh.polygons[top_face_count:]):
                    start, end = outline[edge], outline[(edge+1) % count]
                    repeats = math.dist(start, end) / 1.7
                    upper_left = top[edge][2]/1.5 if concrete_rubble else 1
                    upper_right = top[(edge+1)%count][2]/1.5 if concrete_rubble else 1
                    for loop, coord in zip(face.loop_indices, (
                        (u_start, 0), (u_start+repeats, 0), (u_start+repeats, upper_right), (u_start, upper_left)
                    )):
                        uv.data[loop].uv = coord
                    if concrete_partitions:
                        u_start += repeats
                if textured_partitions and not concrete_partitions:
                    partition_meshes.append(mesh)
            partition = bpy.data.objects.new(identifier, mesh)
            bpy.context.collection.objects.link(partition)
            partition.parent = group
            if relay_room and kind == "partition":
                for a, b in zip(outline, outline[1:]+outline[:1]):
                    edge = Vector(b) - Vector(a)
                    if edge.length < .65:
                        continue
                    outward = Vector((edge.y, -edge.x)).normalized()
                    center = (Vector(a) + Vector(b))/2 + outward*.016
                    kickplate = box("Relay partition kickplate", (*center,.20),
                                    (edge.length*.48,.031,.11),relay_server_frame,.009)
                    kickplate.rotation_euler.z = math.atan2(edge.y, edge.x)
                    kickplate.parent = group
            if kind == "rubble" and collapsed_tunnel:
                # Seat exposed reinforcement along the longest break in each slab.
                edge = max(range(count), key=lambda i: math.dist(outline[i],outline[(i+1)%count]))
                start = Vector(top[edge])
                end = Vector(top[(edge+1)%count])
                center = sum((Vector(point) for point in top), Vector((0,0,0)))/count
                for fraction in (.26,.48,.70):
                    lip = start.lerp(end,fraction)
                    inset = lip.lerp(center,.07)
                    tip = inset.lerp(lip,2.45)
                    tip.z = inset.z+.085
                    bar = box("Tunnel exposed slab reinforcement", (inset+tip)/2,
                              ((tip-inset).length/2,.024,.024),steel,.008)
                    bar.rotation_euler = (tip-inset).to_track_quat("X","Z").to_euler()
                    bar.parent = group
            if bunker and identifier in {"central_wall_w", "central_wall_e"}:
                start, end = [Vector((px*gw/cw-gw/2, gh/2-py*gh/ch))
                              for px, py in row["points"][:2]]
                inward = 1 if identifier.endswith("_w") else -1
                conduit_x = start.x+inward*(row["width"]*gw/cw/2+.025)
                conduit = box("Bunker command wall conduit",
                              (conduit_x,(start.y+end.y)/2,1.16),
                              (.046,abs(end.y-start.y)*.455,.036),partition_cap,.013)
                conduit.parent = group
                for fraction in (.23,.52,.78):
                    box("Bunker command wall junction",
                        (conduit_x+inward*.024,start.y+(end.y-start.y)*fraction,1.16),
                        (.060,.081,.089),steel,.015).parent = group
                flank_points = [Vector((px*gw/cw-gw/2, gh/2-py*gh/ch))
                                for px, py in row["points"][-3:]]
                bags = []
                for start, end in zip(flank_points, flank_points[1:]):
                    run = end-start
                    bag_count = max(1, round(run.length/.38))
                    for index in range(bag_count):
                        center = start+run*((index+.5)/bag_count)
                        bag = box("Bunker sandbag", (*center,partition_height+.055),
                                  (run.length/bag_count*.465,min(.12,row["width"]*gh/ch*.40),.08),
                                  bunker_canvas,.054)
                        bag.rotation_euler.z = math.atan2(run.y,run.x)
                        bag.parent = group
                        bags.append(bag)
                merge_fixture_meshes(group, "Bunker flank sandbags", pieces=bags)
            if looted_vault and identifier.startswith("vault_wall_"):
                spine = [Vector((px*gw/cw-gw/2, gh/2-py*gh/ch)) for px, py in row["points"]]
                for first, second in zip(spine, spine[1:]):
                    segment = second-first
                    midpoint = (first+second)/2
                    cap = box("Vault ring armor cap", (*midpoint,partition_height+.023),
                              (segment.length*.46,row["width"]*gw/cw*.36,.028),
                              partition_cap,.011)
                    cap.rotation_euler.z = math.atan2(segment.y,segment.x)
                    cap.parent = group
                    texture_box_top(cap, wall_top, gw, gh)
                edges = [(a,b) for a,b in zip(outline, outline[1:]+outline[:1])
                         if math.dist(a,b) > .65]
                for a, b in edges:
                    edge = Vector(b) - Vector(a)
                    outward = Vector((edge.y, -edge.x)).normalized()
                    center = (Vector(a) + Vector(b))/2 + outward*.018
                    skirting = box("Vault ring steel skirting", (*center,.23),
                                   (edge.length*.48,.038,.14),steel,.012)
                    skirting.rotation_euler.z = math.atan2(edge.y, edge.x)
                    skirting.parent = group
                start, end = min(edges, key=lambda edge: math.hypot(
                    (edge[0][0]+edge[1][0])/2, (edge[0][1]+edge[1][1])/2))
                dx, dy = end[0]-start[0], end[1]-start[1]
                span = math.hypot(dx,dy)
                for offset in (.014,.046):
                    midpoint = ((start[0]+end[0])/2+dy/span*offset,
                                (start[1]+end[1])/2-dx/span*offset, .85)
                    is_lens = offset > .02
                    marker = box("Vault ring marker lens" if is_lens else "Vault ring marker housing",
                                 midpoint, (.12,.02,.057) if is_lens else (.17,.034,.09),
                                 vault_marker if is_lens else steel,.009)
                    marker.rotation_euler.z = math.atan2(dy,dx)
                    marker.parent = group
            if name == "city_industrial_data_vault" and identifier.startswith("north_barrier_"):
                start, end = max(zip(outline,outline[1:]+outline[:1]), key=lambda edge: math.dist(*edge))
                dx,dy = end[0]-start[0],end[1]-start[1]
                length = math.hypot(dx,dy)
                midpoint = ((start[0]+end[0])/2+dy/length*.025,
                            (start[1]+end[1])/2-dx/length*.025, 1.04)
                strip = box("Vault barrier status light", midpoint,
                            (min(.42,length*.22),.035,.043),screen,.01)
                strip.rotation_euler.z = math.atan2(dy,dx)
                strip.parent = group

                cap = box("Vault barrier armored crest", (midpoint[0],midpoint[1],partition_height+.016),
                          (length*.48,.042,.035),partition_cap,.009)
                cap.rotation_euler.z = strip.rotation_euler.z
                cap.parent = group
                texture_box_top(cap, wall_top, gw, gh)
            if kind == "rubble":
                center_x = sum(x for x,y in outline)/count
                center_y = sum(y for x,y in outline)/count
                direction = 1 if identifier.endswith("_n") else -1
                for offset, tilt in ((-.48,.22),(.38,-.31)):
                    beam = box("Exposed collapsed tunnel support",
                               (center_x,center_y+offset,.65),(.90,.075,.095),steel,.02)
                    beam.rotation_euler = (0,tilt,direction*.37)
                    beam.parent = group
            continue
        if "rect" in row:
            x1,y1,x2,y2 = row["rect"]
        else:
            xs,ys = zip(*row["polygon"])
            x1,y1,x2,y2 = min(xs),min(ys),max(xs),max(ys)
        if identifier in perimeter:
            if identifier in {"west_wall", "east_wall"}:
                flank = "w" if identifier == "west_wall" else "e"
                north = perimeter.get("north_wall") or perimeter.get(f"north_wall_{flank}")
                if north is not None:
                    y1 = north[3]
                south = perimeter.get("south_wall") or perimeter.get(f"south_wall_{flank}")
                if south is not None:
                    y2 = south[1]
            if identifier in {"west_edge", "east_edge"}:
                flank = "w" if identifier == "west_edge" else "e"
                y1 = perimeter[f"north_edge_{flank}"][3]
                y2 = perimeter["south_edge"][1]
            if identifier in {"north_edge_w", "south_edge"}:
                x1 = perimeter["west_edge"][0]
            if identifier in {"north_edge_e", "south_edge"}:
                x2 = perimeter["east_edge"][2]
            if identifier in rail_end_walls:
                if identifier.endswith("_n_wall"):
                    y1 = perimeter["north_wall"][3]
                else:
                    y2 = perimeter["south_wall"][1]
            if "west_wall" in perimeter and identifier in {
                "north_wall", "north_wall_w", "south_wall", "south_wall_w",
            }:
                x1 = perimeter["west_wall"][0]
            if "east_wall" in perimeter and identifier in {
                "north_wall", "north_wall_e", "south_wall", "south_wall_e",
            }:
                x2 = perimeter["east_wall"][2]
        w,d = (x2-x1)*gw/cw, (y2-y1)*gh/ch
        x,y = (x1+x2)*gw/(2*cw)-gw/2, gh/2-(y1+y2)*gh/(2*ch)
        vertical = d > w
        length, breadth = (d,w) if vertical else (w,d)
        yaw = math.pi/2 if vertical else 0
        if name == "city_interior_blacksite_lab" and identifier == "central_chamber":
            wall_finish = bpy.data.materials["Wall269 worn steel PBR"]
            tray = build_containment_chamber(group, x, y, w, d, wall_finish, partition_cap, screen)
            project_work_surface(tray, x, y)
        elif name == "city_interior_medical_clinic" and identifier == "northeast_scanner":
            scanner_enamel = make_material("Scanner blue steel enamel", (.16,.22,.29,1), .48,.46)
            scanner_glass = make_material("Scanner cyan glass", (.014,.24,.33,1), .12,.33)
            build_medical_scanner(group, x, y, w, d, scanner_enamel, partition_cap, scanner_glass)
        elif checkpoint and identifier.startswith(("barrier_", "scanner_", "security_booth_")):
            build_checkpoint_fixture(group, identifier, x, y, w, d, steel, partition_cap,
                                     screen, warning, project_work_surface)
        elif emergency_medbay and (identifier.endswith("_desk") or kind == "console"):
            build_facility_fixture(group, "medbay_care_desk", x, y, w, d,
                                   stretcher_frame, partition_cap, console_glass)
        elif emergency_medbay and kind == "table":
            build_facility_fixture(group, "medbay_supply_table", x, y, w, d,
                                   stretcher_frame, partition_cap, linen)
        elif name == "city_interior_medical_clinic" and kind == "table":
            if identifier == "north_lab_table":
                build_facility_fixture(group, "medbay_supply_table", x, y, w, d,
                                       steel, partition_cap, linen)
            else:
                build_facility_fixture(group, "medbay_care_desk", x, y, w, d,
                                       steel, partition_cap, console_glass)
        elif (blacksite or service_tunnel) and kind == "machine":
            profile = "Blacksite" if blacksite else "Tunnel"
            machine_finish = pipe_steel if service_tunnel else steel
            box(f"{profile} processor plinth", (x,y,.09),
                (w*.47,d*.45,.09), partition_cap).parent = group
            box(f"{profile} processor case", (x,y,.33),
                (w*.43,d*.40,.24), machine_finish).parent = group
            instrument_deck = box(f"{profile} instrument deck", (x,y,.596),
                                  (w*.44,d*.42,.037), worktop)
            instrument_deck.parent = group
            project_work_surface(instrument_deck, x, y)
            for side in (-1, 1):
                edge = x+side*w*.39
                box(f"{profile} processor handle", (edge,y,.664),
                    (w*.048,d*.265,.031), rail, .018).parent = group
                for vent in (-.21, -.07, .07, .21):
                    box(f"{profile} cooling slot", (x+side*w*.432,y+d*vent,.34),
                        (w*.012,d*.042,.042), partition_cap, .008).parent = group
            for indicator in (-1, 0, 1):
                box(f"{profile} front indicator", (x+w*.14*indicator,y-d*.405,.41),
                    (w*.044,d*.015,.026), console_glass if service_tunnel else screen, .010).parent = group
        elif emergency_medbay and kind == "machine":
            build_diagnostic_bench(group, x, y, w, d, partition_cap, stretcher_frame, diagnostic_display or console_glass,
                                   telemetry=identifier == "central_machine")
        elif kind == "machine" and depot:
            for side in (-1, 1):
                offset = side*breadth*.19
                center = (x+offset,y,.29) if vertical else (x,y+offset,.29)
                size = (breadth*.043,length*.36,.103) if vertical else (length*.36,breadth*.043,.103)
                box("Depot carriage spine", center, size, partition_cap,.020).parent = group
            for offset, span in ((-.23,.096), (.02,.103), (.25,.072)):
                along = length*offset
                center = (x,y+along,.434) if vertical else (x+along,y,.434)
                size = (breadth*.249,length*span,.042) if vertical else (length*span,breadth*.249,.042)
                plate = box("Depot carriage inspection plate", center, size, steel,.022)
                plate.parent = group
                project_work_surface(plate, *center[:2])
            for offset in (-.31, 0, .31):
                along = length*offset
                center = (x,y+along,.067) if vertical else (x+along,y,.067)
                size = (breadth*.415,length*.033,.067) if vertical else (length*.033,breadth*.415,.067)
                box("Depot machine bed crossmember", center, size, partition_cap,.015).parent = group
            for side in (-1, 1):
                offset = side*breadth*.40
                rail_center = (x+offset,y,.10) if vertical else (x,y+offset,.10)
                rail_size = (breadth*.044,length*.46,.10) if vertical else (length*.46,breadth*.044,.10)
                box("Depot machine guide rail", rail_center, rail_size, rail,.023).parent = group
            for side in (-1, 1):
                offset = side*length*.445
                stop_center = (x,y+offset,.17) if vertical else (x+offset,y,.17)
                stop_size = (breadth*.43,length*.035,.11) if vertical else (length*.035,breadth*.43,.11)
                box("Depot machine carriage stop", stop_center, stop_size, partition_cap,.016).parent = group
                marker_center = (*stop_center[:2], .29)
                marker_size = (stop_size[0]*.72,stop_size[1]*.64,.014)
                box("Depot machine stop marker", marker_center, marker_size, depot_warning,.006).parent = group
        elif server_room and kind == "floor_generator":
            box("Server backup power plinth", (x,y,.085),
                (w*.47,d*.46,.085), partition_cap,.027).parent = group
            box("Server backup power housing", (x,y,.47),
                (w*.41,d*.38,.33), server_housing,.039).parent = group
            lid = box("Server backup power access lid", (x,y,.82),
                      (w*.43,d*.41,.045), steel,.018)
            lid.parent = group
            project_work_surface(lid, x, y)
            for level in (.33,.41,.49,.57):
                box("Server backup power vent", (x,y-d*.39,level),
                    (w*.27,d*.016,.019), partition_cap,.008).parent = group
            box("Server backup power status strip", (x,y-d*.411,.70),
                (w*.14,d*.012,.026), console_glass,.008).parent = group
            merge_fixture_meshes(group, "Server backup power unit")
        elif kind in {"floor_generator", "safehouse_generator"}:
            place(library / "industrial_generator265/model.glb", group, (x,y,0),
                  (length*.94,breadth*.94,1.12), yaw=yaw)
        elif kind in {"gym_weights", "bath_sink", "bath_shower", "bath_tub", "bath_toilet", "toilet_stalls", "stove"}:
            build_safehouse_fixture(group, kind, x, y, w, d, steel, linen, rail)
        elif kind in {"workbench", "drums", "service_valve"}:
            fixture_steel = warehouse_drum if warehouse and kind == "drums" else steel
            build_industrial_fixture(group, kind, x, y, w, d, fixture_steel, partition_cap, rail,
                                     depot=depot)
            if (depot or detention or warehouse) and kind == "workbench":
                top = next(part for part in group.children if part.name.startswith("Workbench steel top"))
                project_work_surface(top, top.location.x, top.location.y)
        elif kind == "floor_grate":
            build_floor_grate(group, x, y, w, d, partition_cap, rail, steel)
        elif kind == "low_vent":
            box("Decorative vent plinth", (x,y,.047), (w*.47,d*.47,.047), partition_cap).parent = group
            place(library / "roof_twin_fan/optimized.glb", group, (x,y,.09),
                  (length*.92,breadth*.92,.22), yaw=yaw, merge=True)
        elif kind == "vent_fan":
            box("Vent fan deck", (x,y,.34), (w*.48,d*.47,.34), partition_cap).parent = group
            place(library / "roof_twin_fan/optimized.glb", group, (x,y,.68),
                  (length*.92,breadth*.92,.38), yaw=yaw, merge=True)
        elif kind == "vault_display":
            angle = {"table_nw": .36, "table_ne": -.36, "table_sw": -.36, "table_se": .36}.get(identifier, 0)
            width, depth = (w*.86, d*.67) if angle else (w, d)
            build_facility_fixture(group, kind, x, y, width, depth, steel, partition_cap, screen)
            pivot = Vector((x,y,0))
            rotation = Matrix.Translation(pivot) @ Matrix.Rotation(angle,4,"Z") @ Matrix.Translation(-pivot)
            group.matrix_world = rotation
            tray = next(part for part in group.children if part.name.startswith("Vault display tray"))
            project_work_surface(tray, x, y, rotation)
        elif relay_room and kind == "data_core":
            build_facility_fixture(group, "relay_core", x, y, w, d, server_housing, partition_cap, console_glass,
                                   project_relay_plates=project_work_surface)
        elif kind in {"meeting_table", "inspection_pit", "spare_tires", "command_console", "command_wall", "command_table", "vault_core", "clinic_reception", "shelter_kitchen", "records_desk", "data_core"}:
            fixture_steel = stretcher_frame if kind == "clinic_reception" and ruined_clinic else steel
            if bunker:
                fixture_steel = bunker_furniture
            fixture_display = bunker_display if bunker else screen
            if depot and kind == "inspection_pit":
                fixture_steel = depot_pit_steel
                fixture_display = depot_warning
            if command_interior and kind == "command_wall":
                fixture_display = command_wall_display
            build_facility_fixture(group, kind, x, y, w, d, fixture_steel, partition_cap, fixture_display)
            if command_interior and kind == "command_wall":
                panels = sorted((part for part in group.children
                                 if part.name.startswith("Command vertical display")),
                                key=lambda part: part.location.x)
                if name.endswith("_command_deck"):
                    columns, top, bottom = (360, 411, 446, 516, 549, 598), 2, 34
                else:
                    columns, top, bottom = (289, 343, 430, 529, 614, 666), 39, 71
                for panel, left, right in zip(panels, columns, columns[1:]):
                    mesh = panel.data
                    uv = mesh.uv_layers.active.data
                    half_width = max(vertex.co.x for vertex in mesh.vertices)
                    half_height = max(vertex.co.z for vertex in mesh.vertices)
                    for loop in mesh.loops:
                        px, _, pz = mesh.vertices[loop.vertex_index].co
                        u = (px/half_width+1)/2
                        v = (pz/half_height+1)/2
                        uv[loop.index].uv = ((left+u*(right-left))/960, 1-(bottom-v*(bottom-top))/540)

            if ((apartment_shelter and kind == "shelter_kitchen")
                    or (ruined_clinic and kind == "clinic_reception")):
                for part in group.children:
                    if part.name.startswith(("Shelter kitchen worktop", "Clinic reception worktop",
                                             "Clinic reception return worktop")):
                        project_work_surface(part, part.location.x, part.location.y)
            if kind == "data_core":
                if data_vault:
                    panel = next(part for part in group.children if part.name == "Data core inset blue panel")
                    project_work_surface(panel, x, y)
                merge_fixture_meshes(group, "Industrial data core")
            if corporate_lobby and kind == "meeting_table":
                table = next(part for part in group.children if part.name.startswith("Meeting table top"))
                project_work_surface(table, x, y)
            if kind == "records_desk":
                for part in group.children:
                    if part.name.startswith(("Records desk work surface", "Records workstation keyboard")):
                        project_work_surface(part, part.location.x, part.location.y)
                merge_fixture_meshes(group, "Records consultation workstation")
            if looted_vault and kind == "vault_core":
                plate = next(part for part in group.children if part.name == "Vault locking plate")
                project_work_surface(plate, x, y)
            if kind == "clinic_reception":
                merge_fixture_meshes(group, "Ruined clinic reception")
            if bunker and kind == "command_console":
                for part in group.children:
                    if part.name.startswith(("Command workstation desk", "Command map display",
                                             "Command input bank")):
                        project_work_surface(part, part.location.x, part.location.y)
            if bunker and identifier == "command_console":
                box("Bunker terminal bridge", (x,y+d*.29,1.06),
                    (w*.43,d*.12,.17),partition_cap,.023).parent = group
                for bay in range(5):
                    offset = (bay-2)*w*.163
                    box("Bunker upright terminal", (x+offset,y+d*.16,1.12),
                        (w*.066,d*.023,.104),bunker_display,.009).parent = group
            if kind == "command_table":
                artwork = make_material("Original bunker operations map", (.4,.4,.4,1), 0,.72)
                texture = artwork.node_tree.nodes.new("ShaderNodeTexImage")
                texture.image = bpy.data.images.load(str(out / "operations_map.png"))
                shader = artwork.node_tree.nodes["Principled BSDF"]
                artwork.node_tree.links.new(texture.outputs["Color"], shader.inputs["Base Color"])
                hx, hy = (w*.305,d*.345) if d > w else (w*.345,d*.305)
                bpy.ops.mesh.primitive_plane_add(size=2, location=(x,y,.844))
                map_surface = bpy.context.object
                map_surface.name = "Original operations map artwork"
                map_surface.scale = (hx,hy,1)
                map_surface.data.materials.append(artwork)
                map_surface.parent = group
                for sx in (-1, 1):
                    station_x = x+sx*w*.405
                    box("Operations map control housing", (station_x,y,.899),
                        (w*.047,d*.20,.061),partition_cap,.018).parent = group
                    box("Operations map control display", (station_x,y+d*.078,.961),
                        (w*.033,d*.070,.008),bunker_display,.005).parent = group
                    for key in (-1, 0, 1):
                        box("Operations map command key",
                            (station_x+key*w*.023,y-d*.070,.965),
                            (w*.008,d*.026,.011),fixture_steel,.005).parent = group
                    for sy in (-1, 1):
                        box("Operations map corner clamp", (x+sx*hx*.94,y+sy*hy*.93,.858),
                            (min(.09,hx*.15),min(.065,hy*.15),.022),partition_cap,.010).parent = group
        elif kind == "security_bay":
            build_security_bay(group, identifier, x, y, w, d, wall, labs["crate"],
                               steel, partition_cap, screen, floor, project_work_surface)
        elif kind == "rail_service_room":
            inward = -1 if identifier.startswith("north") else 1
            room_wall = bpy.data.materials["Wall269 worn steel PBR"]
            box("Rail service room rear wall", (x,y-inward*d*.45,.56),
                (w*.47,d*.047,.56),room_wall,.02).parent = group
            for side in (-1,1):
                box("Rail service room side wall", (x+side*w*.43,y,.56),
                    (w*.055,d*.43,.56),room_wall,.02).parent = group
                box("Rail service room skirting", (x+side*w*.366,y,.14),
                    (w*.019,d*.415,.105),partition_cap,.012).parent = group
                box("Rail service room conduit", (x+side*w*.366,y,.87),
                    (w*.019,d*.39,.023),rail,.008).parent = group
            box("Rail service desk", (x,y-inward*d*.25,.36),
                (w*.34,d*.14,.36),partition_cap,.025).parent = group
            box("Rail service display", (x-w*.18,y-inward*d*.25,.75),
                (w*.115,d*.081,.03),console_glass,.009).parent = group
            box("Rail service switchgear", (x+w*.20,y-inward*d*.28,.82),
                (w*.108,d*.075,.09),steel,.009).parent = group
            for slot in (-1, 0, 1):
                box("Rail service switchgear vent", (x+w*(.20+slot*.053),y-inward*d*.28,.912),
                    (w*.012,d*.046,.006),partition_cap,.004).parent = group
            box("Rail service threshold", (x,y+inward*d*.43,.021),
                (w*.33,d*.035,.022),rail,.008).parent = group
            for part in group.children:
                if part.name.startswith(("Rail service room rear wall", "Rail service room side wall",
                                         "Rail service desk")):
                    project_work_surface(part, part.location.x, part.location.y, material=wall_top)
            merge_fixture_meshes(group, "Open rail service room")
        elif kind == "rail_signal":
            panel_y = y+(.13 if identifier.startswith("south") else -.13)*d
            box("Rail signal armored cabinet", (x,y,.31),
                (w*.45,d*.43,.31), partition_cap,.032).parent = group
            box("Rail signal panel bezel", (x,panel_y,.64),
                (w*.39,d*.24,.029), steel,.016).parent = group
            for side in (-1,1):
                box("Rail signal indicator", (x+side*w*.17,panel_y,.676),
                    (w*.105,d*.135,.009), rail if identifier.endswith("2") else screen,
                    .006).parent = group
            merge_fixture_meshes(group, "Trackside signal cabinet")
        elif kind == "diagnostic_bench":
            build_diagnostic_bench(group, x, y, w, d, partition_cap, steel, diagnostic_display or screen)
        elif kind == "operating_table":
            build_operating_table(group, x, y, w, d, partition_cap, steel, screen)
        elif kind == "bed":
            shelter_beds = ("bed_ne1", "bed_ne2", "bed_ne3")
            if apartment_shelter and identifier in shelter_beds:
                blanket = bedding_blankets[shelter_beds.index(identifier)]
                folded_blanket = build_bed(group, x, y, w, d, steel, bedding_canvas, blanket, floor_bedding=True)
                project_work_surface(folded_blanket, folded_blanket.location.x, folded_blanket.location.y)
            else:
                privacy_side = {"bed_ww": -1, "bed_e": 1}.get(identifier, 0) if emergency_medbay else 0
                build_bed(group, x, y, w, d, stretcher_frame if salvaged_medical else steel, linen,
                          stretcher_pad if salvaged_medical else trim, stretcher=salvaged_medical,
                          privacy_side=privacy_side,
                          blanket_surface=blanket_surface,
                          project_bedding_surface=(project_work_surface
                                                   if ruined_clinic or detention or abandoned_shelter or penthouse
                                                   or residential_partitions else None),
                          intensive_care=emergency_medbay and identifier == "bed_center")
        elif (relay_room and kind in {"relay_server", "rack"}) or (bunker and identifier in {"north_servers_w", "north_servers_e"}) or (server_map and (
            identifier.startswith(("rack_", "server_", "north_server_")) or identifier.endswith(("_rack", "_server"))
        )):
            cabinet_frame = relay_server_frame if relay_room else partition_cap if server_map else steel
            build_server_bank(group, x, y, w, d, server_housing, cabinet_frame, screen,
                              vented_lids=relay_room or server_map,
                              project_lid=(lambda lid: texture_box_top(lid, wall_top, gw, gh))
                              if relay_room or name == "city_industrial_data_vault" else None)
        elif kind == "rack" and (command_deck or (server_room and identifier == "west_storage")):
            build_server_bank(group, x, y, w, d, server_housing, partition_cap, console_glass,
                              vented_lids=True, height_scale=.73)
        elif apartment_shelter and kind == "rack":
            build_rack(group, x, y, w, d, shelter_iron, shelter_wood)
        elif kind == "rack":
            if warehouse:
                build_rack(group, x, y, w, d, partition_cap, rail)
                count = max(2, round(length / .85))
                span = length / count
                for index in range(count):
                    offset = (index+.5)*span-length/2
                    cx, cy = (x,y+offset) if vertical else (x+offset,y)
                    half_w, half_d = (w*.36,span*.44) if vertical else (span*.44,d*.36)
                    for height in (.592, 1.372, 2.152):
                        carton = box("Warehouse rack cargo case", (cx,cy,height),
                                     (half_w,half_d,.174), partition_cap,.026)
                        carton.parent = group
                        if height > 2:
                            project_work_surface(carton, cx, cy)
            else:
                build_rack(group, x, y, w, d, steel, trim, records=police_records,
                           project_top=project_work_surface if police_records else None)
        elif kind == "track":
            box(identifier+" ballast", (x,y,.012), (w/2,d/2,.012), ballast).parent = group
            count = max(1, round(w/.40))
            sleepers = []
            for i in range(count):
                offset = ((i+.5)/count-.5)*w
                sleeper = box(identifier+" sleeper", (x+offset,y,.046),
                              (.077,d*.34,.025), sleeper_material)
                sleeper.parent = group
                if metro:
                    project_work_surface(sleeper, x+offset, y, material=wall_top)
                sleepers.append(sleeper)
            bpy.ops.object.select_all(action="DESELECT")
            for sleeper in sleepers:
                sleeper.select_set(True)
            bpy.context.view_layer.objects.active = sleepers[0]
            bpy.ops.object.convert(target="MESH")
            if len(sleepers) > 1:
                bpy.ops.object.join()
            bpy.context.object.name = identifier + " sleeper bed"
            for side in (-1,1):
                box(identifier+" rail", (x,y+side*d*.23,.104),
                    (w/2,.044,.032), metro_rail if metro else rail).parent = group
        elif kind == "column":
            box(identifier+" base", (x,y,.10), (w*.49,d*.49,.10), ballast).parent = group
            box(identifier+" upright", (x,y,.88), (w*.39,d*.39,.80), steel).parent = group
            cap = box(identifier+" cap", (x,y,1.67), (w*.45,d*.45,.09), partition_cap)
            cap.parent = group
            if metro or train_tunnel:
                project_work_surface(cap, x, y, material=wall_top)
            if name == "city_transit_train_tunnel":
                for side in (-1, 1):
                    box("Tunnel column steel edge", (x+side*w*.387,y,.90),
                        (w*.043,d*.405,.76), partition_cap,.018).parent = group
                track_face = y-math.copysign(d*.404,y)
                box("Tunnel column lower armor", (x,track_face,.38),
                    (w*.34,d*.037,.23), partition_cap,.022).parent = group
                box("Tunnel column upper brace", (x,track_face,1.41),
                    (w*.34,d*.037,.11), rail,.018).parent = group
            if metro:
                for side in (-1, 1):
                    box("Metro column maintenance panel", (x+side*w*.394,y,.77),
                        (w*.022,d*.29,.44), partition_cap,.022).parent = group
                    for z in (.54, .62, .70):
                        box("Metro column vent", (x+side*w*.421,y,z),
                            (w*.012,d*.17,.023), rail,.008).parent = group
                facing = -1 if y > 0 else 1
                front = y + facing*d*.39
                box(identifier+" inset equipment panel", (x,front,1.01),
                    (w*.28,d*.025,.45), partition_cap).parent = group
                box(identifier+" station marker", (x,front+facing*d*.031,1.32),
                    (w*.23,d*.012,.075), screen).parent = group
                for level in range(3):
                    box(identifier+" cooling louver", (x,front+facing*d*.031,.77+level*.08),
                        (w*.19,d*.012,.016), trim).parent = group
        elif kind == "stair":
            direction = 1 if y > 0 else -1
            for i in range(8):
                offset = ((i+.5)/8-.5)*d*direction
                height = (i+1)*.13
                tread = box(identifier+" tread", (x,y+offset,height/2),
                            (w*.47,d/16,height/2), partition_cap if warehouse else steel)
                tread.parent = group
                if metro:
                    project_work_surface(tread, x, y+offset, material=wall_top)
                if stair_nosing is not None:
                    edge = y+offset-direction*d*.048
                    box(identifier+" tread nosing", (x,edge,height+.009),
                        (w*.45,d*.010,.009), stair_nosing, .004).parent = group
            if stair_nosing is not None:
                for side in (-1,1):
                    rail_x = x+side*w*.425
                    end_points = []
                    for step in (1,6):
                        rail_y = y+((step+.5)/8-.5)*d*direction
                        tread_z = (step+1)*.13
                        box(identifier+" handrail post", (rail_x,rail_y,tread_z+.27),
                            (.019,.019,.27), rail, .006).parent = group
                        end_points.append(Vector((rail_x,rail_y,tread_z+.54)))
                    start, end = end_points
                    axis = end-start
                    handrail = box(identifier+" handrail", (start+end)/2,
                                   (.024,.024,axis.length/2), rail, .006)
                    handrail.rotation_euler = axis.to_track_quat("Z", "Y").to_euler()
                    handrail.parent = group
        elif kind == "stall":
            if underground_market:
                open_stall = identifier in {"stall_center_e", "stall_sc", "south_stall_mid", "south_stall_far"}
                for offset in (-.33, .33):
                    box("Salvage counter trestle", (x+w*offset,y,.34),
                        (w*.064,d*.39,.34), partition_cap,.023).parent = group
                box("Salvage counter lower shelf", (x,y,.22),
                    (w*.42,d*.39,.044), steel,.017).parent = group
                box("Salvage counter rear apron", (x,y+d*.35,.48),
                    (w*.39,d*.057,.18), trim,.016).parent = group
                box("Salvage stock case", (x-w*.12,y,.37),
                    (w*.14,d*.20,.102), partition_cap,.025).parent = group
                counter = box("Salvage market counter", (x,y,.724), (w*.45,d*.44,.056), partition_cap)
                counter.parent = group
                if open_stall:
                    project_work_surface(counter, x, y)
                for index, (dx,dy) in enumerate(((-.27,.20),(.03,-.18),(.29,.14))):
                    box("Salvage display bin", (x+w*dx,y+d*dy,.84),
                        (w*.115,d*.115,.064), steel if index == 1 else trim,.016).parent = group
                if not open_stall:
                    for dx in (-.42,.42):
                        for dy in (-.41,.41):
                            box("Salvage canopy upright", (x+w*dx,y+d*dy,.89),
                                (.036,.036,.89), steel,.008).parent = group
                    eaves = [(-.44,-.43),(.44,-.43),(.44,.43),(-.44,.43)]
                    vertices = [(x+w*dx,y+d*dy,1.78) for dx,dy in eaves] + [(x+w*.07,y,1.98)]
                    canopy = bpy.data.meshes.new("Patched market canopy")
                    canopy.from_pydata(vertices, [], [(i,(i+1)%4,4) for i in range(4)])
                    coords = ((0,0),(1,0),(1,1),(0,1),(.58,.5))
                    uv = canopy.uv_layers.new()
                    for loop in canopy.loops:
                        uv.data[loop.index].uv = coords[loop.vertex_index]
                    canopy.materials.append(stall_canvas[sum(map(ord,identifier))%len(stall_canvas)])
                    cloth = bpy.data.objects.new(canopy.name,canopy)
                    bpy.context.collection.objects.link(cloth)
                    cloth.parent = group
                # Bake the individual bevels before merging the stall. Keep
                # each footprint in its own group for the Godot cutaway.
                merge_fixture_meshes(group, "Salvage market stall")
                continue
            market = library / "market_southeast_display/shop.glb"
            place(market, group, (x,y,0), (length*.98,breadth*.98,1.8), yaw=yaw, merge=True)
        elif kind == "fountain":
            water = make_material("Atrium blue water", (.013,.12,.19,1), .20,.25,.10)
            box(identifier+" stone plinth", (x,y,.135), (w*.49,d*.49,.135), partition_cap).parent = group
            surface = box(identifier+" inset water", (x,y,.282), (w*.406,d*.406,.015), water,.01)
            surface.parent = group
            if penthouse:
                project_work_surface(surface, x, y, material=illustrated_water)
            for side in (-1,1):
                for label, center, size in (
                    ("long", (x+side*w*.455,y,.327), (w*.042,d*.49,.054)),
                    ("short", (x,y+side*d*.455,.327), (w*.414,d*.042,.054)),
                ):
                    coping = box(f"{identifier} {label} coping", center, size, rail, .014)
                    coping.parent = group
                    if penthouse:
                        project_work_surface(coping, center[0], center[1])
                box(identifier+" submerged light", (x+side*w*.344,y,.305),
                    (.015,d*.35,.009), console_glass,.004).parent = group
            box(identifier+" central jet housing", (x,y,.38), (w*.115,d*.115,.10), steel).parent = group
            bpy.ops.mesh.primitive_torus_add(major_segments=24, minor_segments=6,
                major_radius=min(w,d)*.18, minor_radius=.012, location=(x,y,.304))
            ripple = bpy.context.object
            ripple.name = identifier+" ripple"
            ripple.data.materials.append(console_glass)
            ripple.parent = group
            for frame, spread in ((1,.85),(20,1.22),(40,.85)):
                ripple.scale = (spread,spread,1)
                ripple.keyframe_insert(data_path="scale", frame=frame)
            ripple.animation_data.action.name = "AtriumWaterRipple"
        elif kind == "sofa" and apartment_shelter:
            build_facility_fixture(group, "shelter_sofa", x, y, w, d,
                                   shelter_iron, bedding_canvas, bedding_blankets[0])
            for part in group.children:
                if part.name.startswith(("Mismatched sofa cushion", "Shelter sofa back")):
                    project_work_surface(part, part.location.x, part.location.y)
            merge_fixture_meshes(group, "Shelter patched sofa")
        elif kind == "sofa" and name == "city_interior_medical_clinic":
            # The original waiting islands show two outward-facing rows of three seats.
            box("Waiting island beam", (x,y,.25), (w*.35,d*.44,.055), steel,.025).parent = group
            for end in (-1, 1):
                box("Waiting island leg", (x,y+end*d*.32,.12),
                    (w*.22,d*.04,.12),steel,.02).parent = group
            for row in (-1, 1):
                for offset in (-.30, 0, .30):
                    seat_y = y+offset*d
                    box("Waiting seat cushion", (x+row*w*.265,seat_y,.36),
                        (w*.18,d*.133,.052),upholstery,.025).parent = group
                    back = box("Waiting seat backrest", (x+row*w*.112,seat_y,.57),
                               (w*.044,d*.124,.19),upholstery,.027)
                    back.rotation_euler.y = -row*math.radians(9)
                    back.parent = group
            merge_fixture_meshes(group, "Clinic waiting island")
        elif kind == "sofa":
            if abandoned_shelter:
                # Break up the long rectangular profile without moving the fixture.
                length, depth = (d, w) if vertical else (w, d)

                def salvage_seat_part(label, along, across, height, size, material, artwork=False):
                    dx, dy = (across, along) if vertical else (along, across)
                    half_length, half_depth, half_height = size
                    extent = (half_depth, half_length, half_height) if vertical else size
                    part = box(f"{identifier} {label}", (x+dx,y+dy,height), extent, material,.025)
                    part.parent = group
                    if artwork:
                        project_work_surface(part, x+dx, y+dy)

                salvage_seat_part("lower frame", 0,0,.218,(length*.46,depth*.43,.115),salvaged_seat_frame)
                for side in (-1, 1):
                    salvage_seat_part("armrest", side*length*.412,0,.43,
                                      (length*.058,depth*.43,.103),salvaged_seat_fabric)
                    for front in (-1, 1):
                        salvage_seat_part("foot", side*length*.372,front*depth*.335,.065,
                                          (length*.035,depth*.05,.065),salvaged_seat_frame)
                for offset in (-.233,0,.233):
                    salvage_seat_part("seat cushion", offset*length,-depth*.052,.38,
                                      (length*.112,depth*.348,.078),salvaged_seat_fabric,True)
                    salvage_seat_part("back cushion", offset*length,depth*.365,.55,
                                      (length*.112,depth*.085,.23),salvaged_seat_fabric,True)
                continue
            fabric = upholstery
            if corporate_lobby:
                fabric = lobby_seat_fabric
            elif residential_partitions:
                fabric = apartment_fabric
            box(identifier+" frame", (x,y,.18), (w*.47,d*.46,.16), steel).parent = group
            seat = box(identifier+" cushions", (x,y,.37), (w*.43,d*.39,.088), fabric)
            seat.parent = group
            back = (x+w*.37,y,.55) if vertical else (x,y+d*.37,.55)
            size = (w*.085,d*.43,.23) if vertical else (w*.43,d*.085,.23)
            backrest = box(identifier+" back", back, size, fabric)
            backrest.parent = group
            if corporate_lobby or penthouse or residential_partitions:
                project_work_surface(seat, x, y)
                project_work_surface(backrest, *back[:2])
        elif kind == "planter":
            vessel = atrium_vessel if penthouse else steel
            foliage = atrium_leaf if penthouse else leaves
            box(identifier+" vessel", (x,y,.20), (w*.46,d*.46,.20), vessel).parent = group
            for offset in (-.28,0,.28):
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1, location=(
                    x+(0 if vertical else offset*w), y+(offset*d if vertical else 0), .52
                ))
                shrub = bpy.context.object
                shrub.name = identifier+" foliage"
                shrub.scale = (min(w*.23,.38),min(d*.23,.38),.25)
                if penthouse:
                    shrub.scale.z *= 1.26 if offset == 0 else .83
                shrub.data.materials.append(foliage)
                shrub.parent = group
        elif kind == "gate":
            for side in (-1,1):
                box(identifier+" post", (x+side*w*.33,y,.48),
                    (w*.13,d*.42,.48), steel).parent = group
            box(identifier+" rail", (x,y,.72), (w*.31,.024,.028), trim).parent = group
            box(identifier+" indicator", (x+w*.33,y,.984),
                (w*.10,d*.17,.025), screen).parent = group
        elif kind == "barrier":
            box(identifier, (x,y,.24), (w*.49,d*.49,.24), steel).parent = group
            box(identifier+" coping", (x,y,.49), (w*.48,d*.48,.025), trim).parent = group
        elif looted_vault and identifier == "sw_utility":
            box("Looted cabinet back", (x,y+d*.42,.68), (w*.45,d*.045,.68),steel).parent = group
            for side in (-1, 1):
                box("Looted cabinet side", (x+side*w*.42,y,.68),
                    (w*.035,d*.44,.68),steel).parent = group
            for height in (.12,.47,.82,1.34):
                box("Looted cabinet shelf", (x,y,height),
                    (w*.44,d*.44,.027),partition_cap).parent = group
            box("Abandoned cabinet bin", (x-w*.16,y+d*.11,.59),
                (w*.17,d*.23,.09),trim,.021).parent = group
            merge_fixture_meshes(group, "Looted open utility cabinet")
        elif apartment_shelter and identifier == "west_cabinet":
            build_facility_fixture(group, "shelter_pantry", x, y, w, d,
                                   shelter_wood, shelter_iron, bedding_canvas)
        elif kind == "cabinet":
            long_y = d > w
            frontage, depth = (d,w) if long_y else (w,d)
            inward = -1 if (x if long_y else y) > 0 else 1

            def front_piece(label, along, offset, height, half_width, half_depth, half_height, material, bevel):
                location = (x+inward*offset,y+along,height) if long_y else (x+along,y+inward*offset,height)
                scale = (half_depth,half_width,half_height) if long_y else (half_width,half_depth,half_height)
                box(label, location, scale, material, bevel).parent = group

            finish = server_housing if server_room else cabinet_finish
            box(identifier, (x,y,.81), (w*.45,d*.40,.72), finish,.035).parent = group
            box("Cabinet recessed plinth", (x,y,.067),
                (w*.39,d*.34,.067),steel,.018).parent = group
            cap = box("Cabinet top cap", (x,y,1.54), (w*.47,d*.435,.045),finish,.025)
            cap.parent = group
            if server_room:
                project_work_surface(cap, x, y)
            face = depth*(.456 if long_y else .406)
            for bay in (-.22, .22):
                along = frontage*bay
                for level in (.33,.64,.95,1.26):
                    front_piece("Cabinet drawer", along, face, level,
                                frontage*.195,depth*.021,.124,finish,.02)
                    front_piece("Cabinet pull", along, face+depth*.021, level+.035,
                                frontage*.067,depth*.011,.021,steel,.009)
            front_piece("Cabinet reader", frontage*.38, face+depth*.025, 1.295,
                        frontage*.022,depth*.008,.025,console_glass if server_room else screen,.008)
            merge_fixture_meshes(group, identifier)
        elif metro and identifier == "center_kiosk":
            corner_bevel = min(w,d)*.12
            box("Metro kiosk raised plinth", (x,y,.10), (w*.48,d*.46,.10),
                partition_cap,corner_bevel).parent = group
            counter = box("Metro kiosk information counter", (x,y-d*.29,.51), (w*.42,d*.135,.31),
                          steel,.06)
            counter.parent = group
            project_work_surface(counter, x, y-d*.29, material=wall_top)
            for side in (-1, 1):
                box("Metro kiosk armored side", (x+side*w*.363,y,.65), (w*.072,d*.34,.49),
                    steel,.065).parent = group
            box("Metro kiosk rear service panel", (x,y+d*.34,.48), (w*.31,d*.071,.28),
                partition_cap,.055).parent = group
            box("Metro kiosk reader", (x,y-d*.30,.84), (w*.22,d*.061,.025),
                console_glass,.012).parent = group
            for side in (-1, 1):
                front_x = x+side*w*.365
                box("Metro kiosk side cover", (x+side*w*.439,y,.64),
                    (w*.013,d*.244,.32), partition_cap,.02).parent = group
                box("Metro kiosk side conduit", (x+side*w*.454,y,.42),
                    (w*.009,d*.212,.042), rail,.013).parent = group
                for bolt_y in (-.201,.201):
                    box("Metro kiosk side fastener", (x+side*w*.456,y+d*bolt_y,.86),
                        (w*.008,.028,.028), rail,.008).parent = group
                box("Metro kiosk access panel", (front_x,y-d*.348,.53),
                    (w*.056,d*.018,.27), partition_cap,.015).parent = group
                box("Metro kiosk status light", (front_x,y-d*.369,.743),
                    (w*.034,d*.008,.017), console_glass,.006).parent = group
                for vent_z in (.36,.41,.46):
                    box("Metro kiosk ventilation louver", (front_x,y-d*.369,vent_z),
                        (w*.038,d*.008,.012), rail,.005).parent = group
            box("Metro kiosk counter fascia", (x,y-d*.429,.66), (w*.285,d*.009,.046),
                partition_cap,.016).parent = group
            for offset in (-.18, 0, .18):
                box("Metro kiosk fascia light", (x+offset*w,y-d*.440,.66),
                    (w*.055,d*.006,.011), console_glass,.004).parent = group
            merge_fixture_meshes(group, "Metro information kiosk")
        elif metro and (kind == "table" or identifier.startswith("ticket_")):
            fixture = "metro_bench" if kind == "table" else "metro_ticket_machine"
            build_facility_fixture(group, fixture, x, y, w, d, steel, partition_cap, console_glass)
            surface_label = "Platform bench seat" if kind == "table" else "Ticket machine enclosure"
            surface = next(part for part in group.children if part.name.startswith(surface_label))
            project_work_surface(surface, surface.location.x, surface.location.y, material=wall_top)
            merge_fixture_meshes(group, "Metro platform bench" if kind == "table" else "Metro ticket machine")
        elif apartment_shelter and kind == "table":
            build_facility_fixture(group, "shelter_table", x, y, w, d, shelter_wood, shelter_iron, screen)
        elif looted_vault and kind == "table":
            build_facility_fixture(group, "vault_looters_table", x, y, w, d,
                                   steel, partition_cap, rail)
            top = next(part for part in group.children if part.name.startswith("Salvage table worktop"))
            project_work_surface(top, x, y)
            merge_fixture_meshes(group, "Vault salvage sorting table")
        elif relay_room and kind in {"table", "console"}:
            build_facility_fixture(group, "relay_console", x, y, w, d,
                                   server_housing, partition_cap, console_glass)
            for part in group.children:
                if part.name.startswith(("Relay console worktop", "Relay terminal controls")):
                    project_work_surface(part, part.location.x, part.location.y)
            merge_fixture_meshes(group, "Relay service workstation")
        elif blacksite and kind == "console":
            build_diagnostic_bench(group, x, y, w, d, partition_cap, steel,
                                   diagnostic_display or console_glass)
        elif kind in {"table","console"}:
            desk_finish = bunker_furniture if bunker else worktop
            desktop = box(identifier+" worktop", (x,y,.72), (w*.48,d*.46,.065), desk_finish)
            desktop.parent = group
            if (cafe or blacksite or bunker or detention or abandoned_shelter or police_records
                    or corporate_lobby or command_interior or data_vault or server_room or penthouse
                    or service_tunnel or residential_partitions):
                project_work_surface(desktop, x, y)
            if blacksite:
                for side in (-1, 1):
                    box(identifier+" steel edge",
                        (x+w*.463*side, y, .792), (w*.017,d*.442,.011), steel).parent = group
                box(identifier+" equipment shelf", (x,y,.28),
                    (w*.395,d*.36,.038), partition_cap).parent = group
            for sx in (-1,1):
                for sy in (-1,1):
                    box(identifier+" leg", (x+w*sx*.34,y+d*sy*.32,.34),
                        (min(.053,w*.1),min(.053,d*.1),.34), steel).parent = group
            if kind == "console":
                display_y = y+d*.19
                cafe_station = cafe
                display_z = 1.12 if cafe_station else .99
                if cafe_station:
                    box(identifier+" monitor foot", (x,display_y,.800),
                        (w*.22,min(.11,d*.16),.017),steel,.010).parent = group
                    box(identifier+" monitor stand", (x,display_y,.901),
                        (w*.053,.038,.111),steel,.010).parent = group
                box(identifier+" terminal", (x,display_y,display_z),
                    (w*.36,.052 if cafe_station else .074,.18 if cafe_station else .22),steel).parent = group
                bezel_y = display_y-(.055 if cafe_station else .077)
                box(identifier+" display bezel", (x,bezel_y,display_z),
                    (w*.33,.025,.177),partition_cap).parent = group
                box(identifier+" display", (x,bezel_y-.028,display_z),
                    (w*.275,.013,.117),console_glass).parent = group
                box(identifier+" input tray", (x,y-d*.15,.796),
                    (w*.28,d*.13,.016), partition_cap).parent = group
                for index in range(4):
                    offset = (index-1.5)*w*.105
                    box(identifier+" control key", (x+offset,y-d*.15,.815),
                        (w*.039,d*.052,.009), rail,.004).parent = group
        elif kind == "wall":
            count = max(1, round(length/2))
            span = length/count
            coping = slab_top if collapsed_tunnel else illustrated_worktop if penthouse else steel_coping or wall_top
            strip_uv = None
            if steel_coping:
                def strip_uv(point):
                    along, across = (point.y, point.x - x) if vertical else (point.x, point.y - y)
                    return along / 4.0, min(1.0, max(0.0, across / breadth + .5))
            for i in range(count):
                offset = (i+.5)*span-length/2
                center = (x if vertical else x+offset, y+offset if vertical else y, 0)
                modules = place(wall, group, center,
                                (span,breadth,1.7), yaw=yaw, merge=True)
                for module in modules:
                    rise = .009 if vertical else .018
                    if identifier in perimeter:
                        fit_wall_footprint(module, center, (breadth, span) if vertical else (span, breadth))
                        crown_height = max((module.matrix_world @ vertex.co).z for vertex in module.data.vertices)
                        rise = 1.7-crown_height
                    project_wall_cap(module, coping, (gw, gh), rise=rise, strip_uv=strip_uv)
            if name.endswith("_abandoned_safehouse") and identifier in {"north_wall", "south_wall"}:
                north = identifier == "north_wall"
                opening_centers = (168,369,591,842) if north else (122,487,822)
                inner_face = y-d/2-.045 if north else y+d/2+.045
                timber = make_material("Salvaged shelter timber", (.26,.145,.071,1), 0,.91)
                for center in opening_centers:
                    opening_x = center*gw/cw-gw/2
                    recess = box("Boarded opening recess", (opening_x,inner_face,1.03),
                                 (.94,.028,.43), partition_cap,.025)
                    recess.parent = group
                    texture_box_top(recess, wall_top, gw, gh)
                    for z, slope in ((.81,.15),(1.03,-.22),(1.26,.12)):
                        board_y = inner_face+(-.04 if north else .04)
                        board = box("Shelter nailed timber board", (opening_x,board_y,z),
                                    (1.01,.035,.064), timber,.016)
                        board.rotation_euler.y = slope
                        board.parent = group
        elif bunker and kind == "crate":
            vertical_stack = d > w
            stack_span = d if vertical_stack else w
            case_w, case_d = (w,d/2) if vertical_stack else (w/2,d)
            for side in (-1, 1):
                offset = side*stack_span*.24
                cx, cy = (x,y+offset) if vertical_stack else (x+offset,y)
                box("Bunker military crate body", (cx,cy,.31),
                    (case_w*.44,case_d*.44,.29), bunker_crate,.034).parent = group
                lid = box("Bunker military crate lid", (cx,cy,.632),
                          (case_w*.46,case_d*.46,.042), bunker_crate,.021)
                lid.parent = group
                project_work_surface(lid, cx, cy)
                for edge in (-1, 1):
                    box("Bunker crate latch", (cx+edge*case_w*.24,cy-case_d*.452,.573),
                        (case_w*.052,.027,.045), partition_cap,.009).parent = group
            merge_fixture_meshes(group, "Bunker olive crate pair")
        elif server_room and kind == "pod" and identifier == "center_core":
            box("Central server assembly plinth", (x,y,.10),
                (w*.48,d*.47,.10), partition_cap,.035).parent = group
            for lane in (-1, 1):
                build_server_bank(group, x+lane*w*.205, y, w*.36, d*.83,
                                  server_housing, partition_cap, console_glass,
                                  vented_lids=True, height_scale=.81)
        elif data_vault and kind == "pod" and identifier == "core":
            for label, height, thickness, radius, material in (
                ("Vault octagonal base", .11, .22, .49, partition_cap),
                ("Vault octagonal service rim", .28, .15, .455, server_housing),
                ("Vault octagonal processor deck", .41, .14, .40, steel),
            ):
                bpy.ops.mesh.primitive_cylinder_add(
                    vertices=8, radius=1, depth=thickness, location=(x,y,height),
                    rotation=(0,0,math.pi/8),
                )
                layer = bpy.context.object
                layer.name = label
                layer.scale = (w*radius,d*radius,1)
                layer.data.materials.append(material)
                layer.parent = group
            housing = box("Vault central processor housing", (x,y,.7),
                          (min(w,d)*.17,min(w,d)*.17,.24), server_housing,.055)
            housing.rotation_euler.z = math.pi/4
            housing.parent = group
            lens = box("Vault central processor cap", (x,y,.97),
                       (min(w,d)*.125,min(w,d)*.125,.035), console_glass,.018)
            lens.rotation_euler.z = math.pi/4
            lens.parent = group
            for index in range(8):
                angle = index*math.pi/4
                glow = box("Vault processor rim indicator",
                           (x+w*.405*math.cos(angle), y+d*.405*math.sin(angle), .423),
                           (.030,min(w,d)*.065,.022), screen,.009)
                glow.rotation_euler.z = angle
                glow.parent = group
        elif (command_deck or data_vault or warehouse or service_tunnel) and kind == "crate":
            case_name = "Command equipment case" if command_deck else "Vault service case"
            if warehouse:
                case_name = "Warehouse freight case"
            if service_tunnel:
                case_name = "Tunnel maintenance case"
            case_finish = partition_cap if warehouse or service_tunnel else server_housing
            box(f"{case_name} shell", (x,y,.33),
                (w*.46,d*.44,.31), case_finish,.029).parent = group
            lid = box(f"{case_name} lid", (x,y,.658),
                      (w*.47,d*.45,.037), partition_cap,.018)
            lid.parent = group
            project_work_surface(lid, x, y)
            for side in (-1, 1):
                box(f"{case_name} latch", (x+side*w*.27,y-d*.449,.59),
                    (w*.051,d*.021,.054), steel,.013).parent = group
            merge_fixture_meshes(group, case_name)
        else:
            placed = place(labs[kind], group, (x,y,0), (length*.97,breadth*.97,1.7), yaw=yaw)
            if blacksite and kind == "pod" and identifier in {"east_pods", "se_pods"}:
                # Material overrides retain the shared pod geometry and blue variants.
                for obj in placed:
                    for slot in obj.material_slots:
                        replacement = specimen_pod_materials.get(slot.material.name)
                        if replacement is not None:
                            slot.link = "OBJECT"
                            slot.material = replacement

    if partition_meshes:
        finish_name = "Wall269 worn steel PBR"
        if finish_name not in bpy.data.materials:
            # Some interiors use traced partitions throughout and have no
            # rectangular wall modules to bring in the shared material.
            retained = set(bpy.data.objects)
            bpy.ops.import_scene.gltf(filepath=str(wall))
            for obj in set(bpy.data.objects) - retained:
                bpy.data.objects.remove(obj, do_unlink=True)
        wall_finish = bpy.data.materials[finish_name]
        for mesh in partition_meshes:
            mesh.materials[0] = wall_finish

    if relay_room:
        partitions = {row["id"]: row for row in survey["walls"]}
        for side in ("west", "east"):
            north = partitions[f"{side}_partition_n"]["points"][-1]
            south = partitions[f"{side}_partition_s"]["points"][0]
            x = (north[0]+south[0])*gw/(2*cw)-gw/2
            y = gh/2-(north[1]+south[1])*gh/(2*ch)
            half_span = (south[1]-north[1])*gh/(2*ch)-.20
            box(f"Relay {side} doorway threshold", (x,y,.008),
                (.17,half_span,.022),partition_cap,.009)
            for edge in (-1,1):
                box(f"Relay {side} threshold grip", (x+edge*.11,y,.032),
                    (.016,half_span*.92,.008),rail,.004)

    if name == "city_transit_train_tunnel":
        # The two continuous tracks are visible in the source texture but have
        # no obstacle trace. Align the rails to the four painted running lines.
        tracks = ((.415,.465), (.551,.599))
        crossing_spans = ((.324,.375), (.645,.701))
        for track, (north, south) in enumerate(tracks, start=1):
            y_edges = [gh*(.5-fraction) for fraction in (north, south)]
            for index, y in enumerate(y_edges, start=1):
                box(f"Running rail {track}.{index}", (0,y,.081), (gw/2,.035,.026), rail)
            vertices, faces = [], []
            count = round(gw/.42)
            for index in range(count):
                fraction = (index+.5)/count
                # The lower track crosses two original maintenance walkways.
                if track == 2 and any(left < fraction < right for left,right in crossing_spans):
                    continue
                x = gw*(fraction-.5)
                start = len(vertices)
                vertices.extend((x+dx,y,z) for z in (.008,.052)
                                for dx,y in ((-.065,y_edges[1]-.12),(.065,y_edges[1]-.12),
                                             (.065,y_edges[0]+.12),(-.065,y_edges[0]+.12)))
                faces.extend(tuple(start+i for i in face) for face in (
                    (3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)))
            sleepers = bpy.data.meshes.new(f"Track {track} sleeper bed")
            sleepers.from_pydata(vertices, [], faces)
            sleepers.materials.append(partition_cap)
            obj = bpy.data.objects.new(f"Track {track} sleeper bed", sleepers)
            bpy.context.collection.objects.link(obj)

        crossing_north, crossing_south = .514, .624
        crossing_y = gh*(.5-(crossing_north+crossing_south)/2)
        crossing_depth = gh*(crossing_south-crossing_north)
        for index, (left,right) in enumerate(crossing_spans, start=1):
            width = gw*(right-left)
            x = gw*((left+right)/2-.5)
            label = f"Maintenance crossing {index}"
            deck = box(label+" deck", (x,crossing_y,.085),
                       (width*.48,crossing_depth*.49,.042), partition_cap)
            project_work_surface(deck, x, crossing_y, material=wall_top)
            for side in (-1,1):
                box(label+" curb", (x+side*width*.438,crossing_y,.16),
                    (width*.035,crossing_depth*.49,.035), rail)
            for tread in range(8):
                offset = ((tread+.5)/8-.5)*crossing_depth
                box(label+" raised grip", (x,crossing_y+offset,.129),
                    (width*.38,.022,.01), steel, .006)

    if manifest.get("floor_geometry"):
        build_atrium_floor(manifest["floor_geometry"], floor, partition_cap, (gw,gh), (cw,ch))
    else:
        bpy.ops.mesh.primitive_plane_add(size=2, location=(0,0,-.025))
        bpy.context.object.scale = (gw/2,gh/2,1)
        bpy.context.object.data.materials.append(floor)
    destination = out
    if "CYBERCITY_INTERIOR_BUILD_ROOT" in os.environ:
        destination = Path(os.environ["CYBERCITY_INTERIOR_BUILD_ROOT"]).resolve() / name
        if destination.drive.upper() != "E:":
            raise ValueError("Interior candidates must be exported on E:")
        destination.mkdir(parents=True, exist_ok=True)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(destination / "environment.blend"))
    bpy.ops.export_scene.gltf(filepath=str(destination / "environment.glb"), export_format="GLB")
    print("INTERIOR_EXPORTED", name, len(selected))


for name in sys.argv[sys.argv.index("--")+1:] or INTERIORS:
    if name not in INTERIORS:
        raise ValueError(f"Unconfigured interior: {name}")
    build(name)
