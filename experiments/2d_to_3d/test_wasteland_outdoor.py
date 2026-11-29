"""Check the local batch exports against the original obstacle surveys."""
import json
import math
from pathlib import Path
import struct

import pytest


from catalogue_test_assets import catalogue_environment


def assert_road_cap_above_backing(data, fragment):
    materials = data["materials"]
    primitives = data["meshes"][fragment["mesh"]]["primitives"]
    by_material = {materials[part["material"]]["name"]: part for part in primitives}
    cap = by_material["Original rooftop artwork"]["attributes"]
    backing = by_material["Road fracture backing"]["attributes"]
    accessors = data["accessors"]
    assert "TEXCOORD_0" in cap
    assert accessors[cap["POSITION"]]["min"][1] > accessors[backing["POSITION"]]["max"][1]


def test_ashfield_exposed_wall_uprights_have_grounded_plates():
    model = catalogue_environment("wasteland_outdoor_02_ashfield_ruins")
    if not model.is_file():
        pytest.skip("Build Ashfield Ruins on E: first")
    with model.open("rb") as stream:
        size = struct.unpack("<4sIII4s", stream.read(20))[3]
        data = json.loads(stream.read(size))
    nodes = data["nodes"]
    concrete = next(material for material in data["materials"]
                    if material["name"] == "Ruin weathered concrete")
    color = concrete["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    assert data["images"][data["textures"][color]["source"]]["name"] == "fracture_concrete"
    assert "normalTexture" in concrete
    roofs = [node for node in nodes if node["name"].startswith("Collapsed corrugated roofing")]
    assert roofs
    for roof in roofs:
        surface, = data["meshes"][roof["mesh"]]["primitives"]
        material = data["materials"][surface["material"]]
        assert "TEXCOORD_0" in surface["attributes"]
        assert "normalTexture" in material
    walls = [node for node in nodes if " broken wall" in node["name"] and "mesh" in node]
    assert walls
    for wall in walls:
        crest, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                  if data["materials"][part["material"]]["name"] == "Original ashfield slab surface"]
        assert "TEXCOORD_0" in crest["attributes"]
        assert data["accessors"][crest["indices"]]["count"] >= 24
    supports = 0
    for group in nodes:
        parts = [nodes[index] for index in group.get("children", [])]
        uprights = [part for part in parts if part["name"].startswith("Ruined wall steel upright")]
        plates = [part for part in parts if part["name"].startswith("Ruined wall upright base plate")]
        assert len(plates) == len(uprights)
        supports += len(plates)
    assert supports > 0


@pytest.mark.parametrize("name", [
    "cybercity_street_12_industrial_district",
    "cybercity_street_13_industrial_district",
])
def test_industrial_cargo_roof_details_share_the_container_mesh(name):
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Build the experimental industrial district on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        gltf = json.loads(model.read(size))
    nodes = gltf["nodes"]
    concrete = next(material for material in gltf["materials"]
                    if material["name"] == "Industrial weathered concrete")
    assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
    assert "normalTexture" in concrete
    containers = [node for node in nodes if node["name"].startswith("Warehouse shipping container")]
    machine = next(node for node in nodes if node["name"] == "Occludable_central_w_machine")
    parts = [nodes[index]["name"] for index in machine["children"]]
    assert sum(name.startswith("West conduit trunk cover rib") for name in parts) == 5
    assert sum(name.startswith("West conduit trunk service grille") for name in parts) == 3
    for identifier, asset in (("truck_sw", "derelict_suv275"),
                              ("truck_mid", "derelict_suv275")):
        model = Path("E:/CyberCity2085-3d-lab/environment-library/assets") / asset / "model.glb"
        if model.is_file():
            group = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
            truck, = [nodes[index] for index in group["children"]]
            assert truck["name"].startswith(f"{identifier} textured SUV")
            surfaces = gltf["meshes"][truck["mesh"]]["primitives"]
            assert any("baseColorTexture" in gltf["materials"][part["material"]]["pbrMetallicRoughness"]
                       for part in surfaces)
    assert containers
    for container in containers:
        primitives = gltf["meshes"][container["mesh"]]["primitives"]
        materials = gltf["materials"]
        roof, = [part for part in primitives
                 if materials[part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in roof["attributes"]
        roof_height = max(gltf["accessors"][part["attributes"]["POSITION"]]["max"][1]
                          for part in primitives)
        assert roof_height > .90
    assert not any(node["name"].startswith(("Container roof stiffener", "Container upper corner casting"))
                   for node in nodes)


@pytest.mark.parametrize(("map_name", "expected_cranes"), [
    ("city_exterior_waterfront_docks", 1),
    ("cybercity_street_04_waterfront_docks", 2),
    ("cybercity_street_09_waterfront_docks", 4),
    ("cybercity_street_10_waterfront_docks", 4),
])
def test_waterfront_quays_export_lattice_cranes(map_name, expected_cranes):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the experimental Waterfront Docks on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        gltf = json.loads(model.read(size))
    concrete = next(material for material in gltf["materials"]
                    if material["name"] == "Industrial weathered concrete")
    assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
    assert "normalTexture" in concrete
    wall = next(node for node in gltf["nodes"] if node["name"] == "Waterfront quay retaining walls")
    face, = gltf["meshes"][wall["mesh"]]["primitives"]
    assert gltf["materials"][face["material"]] == concrete
    assert "TEXCOORD_0" in face["attributes"]
    cranes = [node for node in gltf["nodes"] if node["name"].startswith("Dockside loading crane")]
    assert len(cranes) == expected_cranes
    if map_name == "cybercity_street_04_waterfront_docks":
        roots = {node["name"]: node["children"] for node in gltf["nodes"] if node.get("children")}
        for name, expected_height in (("north_cargo_w", -1.45), ("north_cargo_e", -1.45), ("car_w", 0)):
            vehicle, = [gltf["nodes"][index] for index in roots[f"Occludable_{name}"]]
            assert vehicle["translation"][1] == pytest.approx(expected_height)
    containers = [node for node in gltf["nodes"] if node["name"].startswith("Warehouse shipping container")]
    assert containers
    for container in containers:
        surfaces = gltf["meshes"][container["mesh"]]["primitives"]
        assert any(gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"
                   and "TEXCOORD_0" in part["attributes"] for part in surfaces)
    coping = [node for node in gltf["nodes"] if node["name"].startswith("Quay steel coping")]
    assert coping
    for cap in coping:
        top, = [part for part in gltf["meshes"][cap["mesh"]]["primitives"]
                if gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    shutters = [node for node in gltf["nodes"] if " quay service shutter" in node["name"]]
    lamps = [node for node in gltf["nodes"] if " quay service lamp" in node["name"]]
    assert shutters and len(shutters) == len(lamps)
    seams = [node for node in gltf["nodes"] if " quay upper cladding seam" in node["name"]]
    assert len(seams) == 2 * len(shutters)
    assert all("mesh" in node for node in shutters + lamps)
    for crane in cranes:
        primitives = gltf["meshes"][crane["mesh"]]["primitives"]
        assert sum(gltf["accessors"][part["indices"]]["count"] for part in primitives) >= 540
        assert any(gltf["materials"][part["material"]] == concrete for part in primitives)
        tops, = [part for part in primitives
                 if gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert gltf["accessors"][tops["indices"]]["count"] == 12
        assert "TEXCOORD_0" in tops["attributes"]
    # glTF +Z is south on these maps. Inspect the exported envelope in world space.
    dockside_reaches = {
        "crane_nw": (2, "min", -13.0),
        "crane_ne": (2, "min", -13.0),
        "south_crane": (2, "max", 12.0),
        "east_crane": (0, "max", 20.0),
    }
    for group in gltf["nodes"]:
        reach = dockside_reaches.get(group["name"].removeprefix("Occludable_"))
        if not reach:
            continue
        axis, bound, threshold = reach
        crane = gltf["nodes"][group["children"][0]]
        primitives = gltf["meshes"][crane["mesh"]]["primitives"]
        positions = [gltf["accessors"][part["attributes"]["POSITION"]] for part in primitives]
        offset = crane.get("translation", [0, 0, 0])[axis]
        if bound == "min":
            assert min(position[bound][axis] for position in positions) + offset < threshold
        else:
            assert max(position[bound][axis] for position in positions) + offset > threshold


def test_freight_yard_has_four_complete_rail_profiles():
    path = catalogue_environment("city_transit_freight_yard")
    if not path.is_file():
        pytest.skip("Build the experimental Freight Yard on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        gltf = json.loads(model.read(size))
    concrete = next(material for material in gltf["materials"]
                    if material["name"] == "Industrial weathered concrete")
    assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
    assert "normalTexture" in concrete
    nodes = gltf["nodes"]
    for name in ("west_wall", "east_wall", "south_wall"):
        cap = next(node for node in nodes if node["name"] == f"{name} coping")
        top, = [part for part in gltf["meshes"][cap["mesh"]]["primitives"]
                if gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    cladding = [node for node in nodes if " freight cladding inset" in node["name"]]
    trays = [node for node in nodes if " freight cable tray" in node["name"]
             and " clamp" not in node["name"]]
    assert trays and len(cladding) == 2 * len(trays)
    assert all("mesh" in node for node in cladding + trays)
    stacks = [node for node in nodes if node["name"].startswith("Occludable_container_")]
    assert stacks
    for stack in stacks:
        for index in stack["children"]:
            container = nodes[index]
            primitives = gltf["meshes"][container["mesh"]]["primitives"]
            assert any(
                gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"
                and "TEXCOORD_0" in part["attributes"] for part in primitives
            )
    cranes = [node for node in nodes if node["name"].startswith("Dockside loading crane")]
    assert len(cranes) == 3
    for crane in cranes:
        primitives = gltf["meshes"][crane["mesh"]]["primitives"]
        triangle_indices = sum(gltf["accessors"][part["indices"]]["count"] for part in primitives)
        # Guard against exporting the simpler solid-jib portal in the freight yard.
        assert triangle_indices >= 864
    for component in ("running rail", "rail web", "rail foot"):
        rails = [node for node in nodes if node["name"].startswith(f"Freight yard {component}")]
        assert len(rails) == 4
        assert all("mesh" in rail for rail in rails)
    assert not any(node["name"].startswith("Freight yard rail splice plate") for node in nodes)
    webs = [node for node in nodes if node["name"].startswith("Freight yard rail web")]
    for web in webs:
        primitives = gltf["meshes"][web["mesh"]]["primitives"]
        assert len(primitives) == 1
        assert gltf["accessors"][primitives[0]["attributes"]["POSITION"]]["count"] > 100
    wagons = [node for node in nodes if node["name"].startswith("South siding cargo wagon")]
    assert len(wagons) == 3
    for wagon in wagons:
        parts = [nodes[index]["name"] for index in wagon["children"]]
        assert sum(part.startswith("Freight wagon bogie") for part in parts) == 2
        assert sum(part.startswith("Freight wagon side sill") for part in parts) == 2
        assert sum(part.startswith("Freight wagon coupler") for part in parts) == 2
        assert sum(part.startswith("Freight wagon steel wheel") for part in parts) == 8
        load = next(nodes[index] for index in wagon["children"]
                    if nodes[index]["name"].startswith("Warehouse shipping container"))
        primitives = gltf["meshes"][load["mesh"]]["primitives"]
        hardware, = [part for part in primitives if gltf["materials"][part["material"]]["name"]
                     == "Freight yard oxidized rail web"]
        assert gltf["accessors"][hardware["indices"]]["count"] >= 360
        assert any(gltf["materials"][part["material"]]["name"] == "Original rooftop artwork"
                   for part in primitives)


@pytest.mark.parametrize(("family", "first_map"), [
    ("outdoor", "wasteland_outdoor_01_dust_road_ambush"),
    ("city", "wasteland_city_01_ruined_downtown"),
])
def test_generated_models_include_every_surveyed_group(family, first_map):
    if not catalogue_environment(first_map).is_file():
        pytest.skip("Run this Wasteland Blender batch on E: first")
    maps = Path(__file__).resolve().parents[2] / "assets/maps"
    surveys = sorted(maps.glob(f"wasteland_{family}_*.wall-traces.json"))
    for survey_path in surveys:
        name = survey_path.name.split(".")[0]
        if name == "wasteland_outdoor_02_ashfield_ruins":
            continue
        with catalogue_environment(name).open("rb") as model:
            magic, _, _, size, chunk = struct.unpack("<4sIII4s", model.read(20))
            assert (magic, chunk) == (b"glTF", b"JSON")
            data = json.loads(model.read(size))
            nodes = data["nodes"]
        names = {node["name"] for node in nodes if node.get("children")}
        if name.endswith(("_cratered_waterfront", "_flooded_civic_square",
                          "_burned_market_block", "_ruined_downtown")):
            expected_concrete = {
                "_cratered_waterfront": "Weathered waterfront concrete",
                "_flooded_civic_square": "Weathered flooded square concrete",
                "_burned_market_block": "Weathered burned market concrete",
                "_ruined_downtown": "Weathered downtown ruin concrete",
            }
            concrete = next(mat for mat in data["materials"] if mat["name"] == "Exposed concrete aggregate")
            albedo = concrete["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            assert data["images"][data["textures"][albedo]["source"]]["name"] == next(
                texture for suffix, texture in expected_concrete.items() if name.endswith(suffix)
            )
            walls = [node for node in nodes
                     if " fractured facade" in node["name"] or " end wall" in node["name"]]
            assert walls
            for wall in walls:
                crest, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in crest["attributes"]
                if wall["name"].startswith("Basin broken return wall"):
                    positions = data["accessors"][crest["attributes"]["POSITION"]]
                    assert positions["max"][1] - positions["min"][1] > .04
        surveyed = json.loads(survey_path.read_text())["walls"]
        assert {f"Occludable_{row['id']}" for row in surveyed if row.get("kind") != "water"} <= names, name
        assert not {f"Occludable_{row['id']}" for row in surveyed if row.get("kind") == "water"} & names, name
        if name.endswith(("_burned_market_block", "_flooded_civic_square")):
            for row in surveyed:
                if not row["id"].startswith("rubble_"):
                    continue
                root = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                caps = [nodes[i] for i in root["children"]
                        if nodes[i]["name"].startswith("Downtown fallen masonry")]
                assert len(caps) == 3
                for cap in caps:
                    top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
        open_buses = {
            "ruined_downtown": ("bus_sw", "wreck_mid_e"),
            "flooded_civic_square": ("bus_west",),
        }
        for suffix, identifiers in open_buses.items():
            if name.endswith(suffix):
                for identifier in identifiers:
                    bus = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                    parts = [nodes[index]["name"] for index in bus["children"]]
                    assert sum(part.startswith("Bus wreck grounded tire") for part in parts) == 4
                    assert sum(part.startswith("Bus wreck windshield pillar") for part in parts) == 2
                    assert sum(part.startswith("Bus wreck headlamp recess") for part in parts) == 2
                    assert sum(part.startswith("Bus wreck lower skirt") for part in parts) == 6
                    for index in bus["children"]:
                        component = nodes[index]
                        material = next((finish for label, finish in (
                            ("Bus wreck grounded tire", "Bus worn tire rubber"),
                            ("Bus wreck hub", "Bus scuffed wheel hub"),
                        ) if component["name"].startswith(label)), None)
                        if material:
                            primitive, = data["meshes"][component["mesh"]]["primitives"]
                            assert data["materials"][primitive["material"]]["name"] == material
                    assert sum(part.startswith("Bus wreck hub") for part in parts) == 4
        if name.endswith("_ruined_downtown"):
            for identifier in ("wreck_nw", "wreck_mid_w"):
                wreck = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                parts = [nodes[index] for index in wreck["children"]]
                floor, = [part for part in parts if part["name"].startswith("Stripped car exposed floor")]
                assert sum(part["name"].startswith("Stripped car wheel remnant") for part in parts) == 4
                assert sum(part["name"].startswith("Stripped car headlamp recess") for part in parts) == 2
                assert any(data["materials"][primitive["material"]]["name"] == "Original rooftop artwork"
                           for primitive in data["meshes"][floor["mesh"]]["primitives"])
            prefixes = {"wall": "Downtown fractured road barrier",
                        "barrier": "Downtown fractured road barrier",
                        "rubble": "Downtown fallen masonry"}
            groups = {node["name"]: node.get("children", []) for node in nodes}
            for row in surveyed:
                identifier = row["id"]
                prefix = prefixes.get(identifier.split("_", 1)[0])
                if prefix:
                    parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
                    assert sum(part.startswith(prefix) for part in parts) == 3, identifier
                    for index in groups[f"Occludable_{identifier}"]:
                        block = nodes[index]
                        if block["name"].startswith(prefix):
                            crest, = [item for item in data["meshes"][block["mesh"]]["primitives"]
                                      if data["materials"][item["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in crest["attributes"]
                            if prefix == "Downtown fractured road barrier":
                                assert data["accessors"][crest["indices"]]["count"] == 18
                    if identifier.startswith("rubble_"):
                        fragments = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                                     if nodes[index]["name"].startswith("Downtown loose masonry fragment")]
                        assert len(fragments) == 4, identifier
                        for fragment in fragments:
                            top, = [part for part in data["meshes"][fragment["mesh"]]["primitives"]
                                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in top["attributes"]
        if name.endswith("_dust_road_ambush"):
            for row in surveyed:
                if "points" in row or "sandbag" in row["id"]:
                    cover = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                    parts = [nodes[i]["name"] for i in cover["children"]]
                    label, count = (("Dust road wall brace", 2*(len(row["points"])-1))
                                    if "points" in row else ("Dust road staggered sandbag", 7))
                    assert sum(part.startswith(label) for part in parts) == count
                    if "sandbag" in row["id"]:
                        bags = [nodes[i] for i in cover["children"] if nodes[i]["name"].startswith(label)]
                        hems = [nodes[i] for i in cover["children"]
                                if nodes[i]["name"].startswith("Dust road sandbag hem")]
                        assert len(hems) == len(bags)
                        for hem in hems:
                            seam, = data["meshes"][hem["mesh"]]["primitives"]
                            assert data["materials"][seam["material"]]["name"] == "Dust Road sandbag stitched hem"
                        for bag in bags:
                            part, = data["meshes"][bag["mesh"]]["primitives"]
                            assert data["accessors"][part["indices"]]["count"] > 36
                    if "points" in row:
                        wall_parts = [nodes[i] for i in cover["children"] if nodes[i]["name"].startswith(
                            ("Dust road masonry base", "Dust road salvaged wall panel", "Dust road wall brace"))]
                        assert len(wall_parts) == 1 + 3*(len(row["points"])-1)
                        for wall in wall_parts:
                            crest, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                                      if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in crest["attributes"]
                            if wall["name"].startswith("Dust road masonry base"):
                                assert data["accessors"][crest["indices"]]["count"] == 6*(len(row["points"])-1)
                            if wall["name"].startswith("Dust road salvaged wall panel"):
                                bounds = data["accessors"][crest["attributes"]["POSITION"]]
                                assert bounds["max"][1] - bounds["min"][1] > .04
                                sides, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                                          if part != crest]
                                sides_bounds = data["accessors"][sides["attributes"]["POSITION"]]
                                assert sides_bounds["min"][1] < bounds["max"][1] - .28
            for identifier, asset, vehicle, fallback in (
                ("wreck_se", "tanker", "tanker", "Convoy tanker vessel"),
                ("wreck_south", "wreck", "stripped truck", "Wreck flatbed side rail"),
                ("truck_e", "wreck", "stripped truck", "Wreck flatbed side rail"),
            ):
                wreck = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                model = Path(f"E:/CyberCity2085-3d-lab/environment-library/assets/convoy_reconstructed_{asset}/model.glb")
                component = f"Dust road reconstructed {vehicle}" if model.is_file() else fallback
                assert any(nodes[i]["name"].startswith(component) for i in wreck["children"])
        if name.endswith("_salt_flat_ambush"):
            drums = [node for node in nodes if node["name"].startswith("Salt flat drum shell")]
            hoops = [node for node in nodes if node["name"].startswith("Salt flat drum reinforcing hoop")]
            assert len(drums) == 9
            assert len(hoops) == 2 * len(drums)
            for drum in drums:
                lid, = [part for part in data["meshes"][drum["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in lid["attributes"]
            cw, ch = json.loads(survey_path.read_text())["canvas_size"]
            gw, gh = json.loads((maps / f"{name}.walls.json").read_text())["grid"]
            poles = [node for node in nodes if node["name"].startswith("Salt flat abandoned utility pole")]
            assert len(poles) == 4
            assert all("mesh" in pole and len(pole["children"]) == 1 for pole in poles)
            for row in surveyed:
                if "points" not in row:
                    continue
                fence = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                parts = [nodes[i]["name"] for i in fence["children"]]
                solid_tops = [nodes[i] for i in fence["children"] if nodes[i]["name"].startswith(
                    ("Salt flat fence post", "Salt flat leaning fence brace"))]
                bays = sum(max(1, math.ceil(math.hypot((bx-ax)*gw/cw, (by-ay)*gh/ch) / 1.6))
                           for (ax, ay), (bx, by) in zip(row["points"], row["points"][1:]))
                assert len(solid_tops) == bays + 2
                for solid in solid_tops:
                    top, = [part for part in data["meshes"][solid["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
                wires = [nodes[i] for i in fence["children"]
                         if nodes[i]["name"].startswith("Salt flat fence rail")]
                assert len(wires) == 2*bays
                for wire in wires:
                    primitive, = data["meshes"][wire["mesh"]]["primitives"]
                    bounds = data["accessors"][primitive["attributes"]["POSITION"]]
                    assert bounds["max"][1] - bounds["min"][1] > .032
            for identifier, part in (("wreck_mid_e", "Wreck flatbed crossmember"),
                                     ("wreck_south", "Convoy tanker vessel"),
                                     ("wreck_sw", "Stripped car exposed floor"),
                                     ("wreck_e", "Stripped car exposed floor"),
                                     ("wreck_southwest", "Stripped car exposed floor")):
                wreck = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                assert "rotation" in wreck
                if identifier in {"wreck_mid_e", "wreck_south"}:
                    asset = "tanker" if identifier == "wreck_south" else "wreck"
                    model = Path(f"E:/CyberCity2085-3d-lab/environment-library/assets/convoy_reconstructed_{asset}/model.glb")
                    if model.is_file():
                        part = f"Salt flat reconstructed {asset}"
                assert any(nodes[i]["name"].startswith(part) for i in wreck["children"])
                if part == "Stripped car exposed floor":
                    children = [nodes[i] for i in wreck["children"]]
                    assert sum(child["name"].startswith("Stripped car wheel remnant")
                               for child in children) == 4
                    for panel in children:
                        if panel["name"].startswith(("Stripped car exposed floor", "Stripped car crushed deck")):
                            top, = [item for item in data["meshes"][panel["mesh"]]["primitives"]
                                    if data["materials"][item["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in top["attributes"]
        if name.endswith("_irradiated_basin"):
            drums = [node for node in nodes if node["name"].startswith("Basin waste drum shell")]
            assert len(drums) == 3*sum("barrel" in row["id"] for row in surveyed)
            assert sum(node["name"].startswith("Basin waste drum reinforcing hoop")
                       for node in nodes) == 2*len(drums)
            for drum in drums:
                lid, = [part for part in data["meshes"][drum["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in lid["attributes"]
            wall_names = ("Basin retaining masonry", "Basin surviving bank wall",
                          "Basin broken return wall", "Basin displaced bank coping")
            walls = [node for node in nodes if node["name"].startswith(wall_names)]
            assert all(any(node["name"].startswith(prefix) for node in walls) for prefix in wall_names)
            for wall in walls:
                crest, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in crest["attributes"]
            for identifier in ("west_ruin", "east_ruin"):
                bank = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                base = next(nodes[i] for i in bank["children"]
                            if nodes[i]["name"].startswith("Basin ruined foundation"))
                top, = [part for part in data["meshes"][base["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
                assert sum(nodes[i]["name"].startswith("Basin displaced bank coping")
                           for i in bank["children"]) == 3
                slab, = [nodes[i] for i in bank["children"]
                         if nodes[i]["name"].startswith("Basin dislodged slab")]
                top, = [part for part in data["meshes"][slab["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            pools = [node for node in nodes if node["name"].startswith("Irradiated basin pool ")]
            assert len(pools) == 4
            assert all("mesh" in pool for pool in pools)
            tank = next(node for node in nodes if node["name"] == "Occludable_sw_tank")
            shell = nodes[tank["children"][0]]
            assert shell["name"] == "Open corroded basin tank"
            steel = next(material for material in data["materials"] if material["name"] == "Basin worn steel")
            assert "baseColorTexture" in steel["pbrMetallicRoughness"]
            assert "normalTexture" in steel
            tank_parts = [nodes[i]["name"] for i in shell["children"]]
            assert sum(part.startswith("Corroded tank reinforcing band") for part in tank_parts) == 3
            assert sum(part.startswith("Torn tank mounting flange") for part in tank_parts) == 2
            for identifier in ("west_pipe", "east_pipe", "east_pipe2", "south_pipe"):
                group = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                drain = next(nodes[i] for i in group["children"]
                             if nodes[i]["name"].startswith("Hollow basin drain"))
                primitives = data["meshes"][drain["mesh"]]["primitives"]
                assert all("TEXCOORD_0" in part["attributes"] for part in primitives)
                assert {data["materials"][part["material"]]["name"] for part in primitives} == {
                    "Exposed concrete aggregate", "Dark fractured concrete edge",
                }
                assert len(drain["children"]) == 2
                assert all(nodes[i]["name"].startswith("Basin drain socket collar")
                           for i in drain["children"])
        if name.endswith("_cratered_waterfront"):
            concrete = next(material for material in data["materials"]
                            if material["name"] == "Exposed concrete aggregate")
            color_texture = concrete["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            image = data["images"][data["textures"][color_texture]["source"]]
            assert image["name"] == "Weathered waterfront concrete"
            assert "normalTexture" in concrete
            crane_group = next(node for node in nodes if node["name"] == "Occludable_crane_se")
            crane, = [nodes[i] for i in crane_group["children"]]
            footing_tops, = [part for part in data["meshes"][crane["mesh"]]["primitives"]
                             if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in footing_tops["attributes"]
            cargo_model = Path("E:/CyberCity2085-3d-lab/environment-library/assets/"
                               "convoy_reconstructed_cargo/model.glb")
            if cargo_model.is_file():
                truck = next(node for node in nodes if node["name"] == "Occludable_truck_se")
                cargo, = [nodes[i] for i in truck["children"]]
                assert cargo["name"].startswith("Waterfront reconstructed cargo truck")
                assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                           for part in data["meshes"][cargo["mesh"]]["primitives"])
            rubble = next(node for node in nodes if node["name"] == "Occludable_nw_rubble")
            slabs = [nodes[i] for i in rubble["children"]
                     if nodes[i]["name"].startswith("Downtown fallen masonry")]
            assert len(slabs) == 3
            for slab in slabs:
                top, = [part for part in data["meshes"][slab["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            coping = [node for node in nodes if node["name"].startswith((
                "Quay masonry footing", "Quay retaining pier", "Intact quay coping", "Slumped crater quay block",
                "Waterfront warehouse fallen deck",
            ))]
            assert coping
            for block in coping:
                crest, = [part for part in data["meshes"][block["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in crest["attributes"]
            for row in surveyed:
                if row["id"] not in {"quay_west", "quay_east", "quay_crater_w"}:
                    continue
                quay = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                footing, = [nodes[i] for i in quay["children"]
                            if nodes[i]["name"].startswith("Quay masonry footing")]
                crown, = [part for part in data["meshes"][footing["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert data["accessors"][crown["indices"]]["count"] == 6*(len(row["points"])-1)
                intact_coping = [nodes[i] for i in quay["children"]
                                 if nodes[i]["name"].startswith("Intact quay coping")]
                if row["id"] == "quay_crater_w":
                    assert not intact_coping
                else:
                    cap, = intact_coping
                    top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert data["accessors"][top["indices"]]["count"] == 6*(len(row["points"])-1)
            steel = next(material for material in data["materials"] if material["name"] == "Waterfront worn steel")
            assert "normalTexture" in steel
            skiffs = [node for node in nodes if node["name"].startswith("East landing skiff ")]
            assert len(skiffs) == 4
            for skiff in skiffs:
                deck, = [nodes[i] for i in skiff["children"]
                         if nodes[i]["name"].startswith("Landing skiff raised foredeck")]
                top, = [part for part in data["meshes"][deck["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            for skiff in skiffs:
                parts = data["meshes"][skiff["mesh"]]["primitives"]
                assert all("TEXCOORD_0" in part["attributes"] for part in parts)
                assert {data["materials"][part["material"]]["name"] for part in parts} == {
                    "Waterfront worn steel", "Original rooftop artwork",
                }
            crates = next(node for node in nodes if node["name"] == "Occludable_cargo_e")
            parts = [nodes[i]["name"] for i in crates["children"]]
            assert sum(part.startswith("Quay crate fitted lid") for part in parts) == 3
            for index in crates["children"]:
                lid = nodes[index]
                if lid["name"].startswith("Quay crate fitted lid"):
                    top, = [part for part in data["meshes"][lid["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
            assert sum(part.startswith("Quay crate lid batten") for part in parts) == 6
            cargo = next(node for node in nodes if node["name"] == "Occludable_cargo_e2")
            parts = [nodes[i]["name"] for i in cargo["children"]]
            for identifier, label in (("cargo_e2", "Quay tarped load"),
                                      ("cargo_w", "Warehouse shipping container")):
                group = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                load = next(nodes[i] for i in group["children"] if nodes[i]["name"].startswith(label))
                surface, = [part for part in data["meshes"][load["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in surface["attributes"]
            assert sum(part.startswith("Quay tarp lashing drop") for part in parts) == 4
            assert sum(part.startswith("Quay tarp lashing buckle") for part in parts) == 4
            for identifier in ("nw_ruin", "north_ruin", "ne_ruin"):
                ruin = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                parts = [nodes[i]["name"] for i in ruin["children"]]
                assert sum(part.startswith("Waterfront warehouse exposed joist") for part in parts) == 3
                slab, = [nodes[i] for i in ruin["children"]
                         if nodes[i]["name"].startswith("Waterfront warehouse fallen deck")]
                assert sum(nodes[i]["name"].startswith("Waterfront warehouse exposed reinforcement")
                           for i in slab["children"]) == 4
            for identifier in ("West basin wreck", "East basin wreck", "West edge cargo wreck"):
                wreck = next(node for node in nodes if node["name"] == identifier)
                assert "mesh" in wreck
                hull = data["meshes"][wreck["mesh"]]["primitives"]
                assert all("TEXCOORD_0" in part["attributes"] for part in hull)
                assert {data["materials"][part["material"]]["name"] for part in hull} == {
                    "Waterfront worn steel", "Original rooftop artwork",
                }
                parts = [nodes[index]["name"] for index in wreck["children"]]
                assert sum(part.startswith("Exposed shipwreck deck frame") for part in parts) == 3
                if identifier == "West edge cargo wreck":
                    assert sum(part.startswith("Cargo hatch longitudinal coaming") for part in parts) == 6
                    assert sum(part.startswith("Cargo hatch end coaming") for part in parts) == 6
                    assert sum(part.startswith("Exposed cargo hold floor") for part in parts) == 3
                    for index in wreck["children"]:
                        floor = nodes[index]
                        if floor["name"].startswith("Exposed cargo hold floor"):
                            top, = [part for part in data["meshes"][floor["mesh"]]["primitives"]
                                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in top["attributes"]
                else:
                    assert sum(part.startswith("Basin wreck inner deck stringer") for part in parts) == 2
                    assert sum(part.startswith("Basin wreck buckled deck plate") for part in parts) == 2
            surfaces = {node["name"]: node for node in nodes if node["name"].startswith("Water surface ")}
            assert surfaces.keys() == {"Water surface "+row["id"] for row in surveyed if row.get("kind") == "water"}
            assert all("mesh" in node for node in surfaces.values())
            for identifier, part, multiplier in (
                ("quay_west", "Quay retaining pier", 1),
                ("quay_east", "Quay retaining pier", 1),
                ("quay_crater_w", "Slumped crater quay block", 3),
            ):
                row = next(row for row in surveyed if row["id"] == identifier)
                quay = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                expected = (len(row["points"])-1)*multiplier
                if identifier != "quay_crater_w":
                    cw, ch = json.loads(survey_path.read_text())["canvas_size"]
                    gw, gh = json.loads(survey_path.with_name(f"{name}.walls.json").read_text())["grid"]
                    expected = sum(
                        max(1, round(math.hypot((bx-ax)*gw/cw, (by-ay)*gh/ch)/1.25))
                        for (ax, ay), (bx, by) in zip(row["points"], row["points"][1:])
                    )
                assert sum(nodes[i]["name"].startswith(part) for i in quay["children"]) == expected
                if identifier != "quay_crater_w":
                    bollards = sum(
                        math.hypot((bx-ax)*gw/cw, (by-ay)*gh/ch) >= .85
                        for (ax, ay), (bx, by) in zip(row["points"], row["points"][1:])
                    )
                    assert sum(nodes[i]["name"].startswith("Quay bollard crown")
                               for i in quay["children"]) == bollards
        if name.endswith("_ruined_transit_plaza"):
            seats = [node for node in nodes if node["name"].startswith(
                ("Station bench slat", "Station bench backrest"))]
            assert len(seats) == 8
            for seat in seats:
                top, = [part for part in data["meshes"][seat["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            for row in surveyed:
                identifier = row["id"]
                if not identifier.startswith("stairs_") or "rect" not in row:
                    continue
                stairs = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                treads = [nodes[i] for i in stairs["children"] if nodes[i]["name"].startswith(identifier)]
                assert len(treads) == 6
                for tread in treads:
                    top, = [part for part in data["meshes"][tread["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
            for identifier in ("west_platform", "east_platform"):
                platform = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                deck, = [nodes[i] for i in platform["children"]
                         if nodes[i]["name"].startswith("Station platform deck")]
                top, = [part for part in data["meshes"][deck["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
                panels = [nodes[i] for i in platform["children"]
                          if nodes[i]["name"].startswith("Blue station cladding panel")]
                assert len(panels) == 5
                lifted = 0
                for panel in panels:
                    top, = [part for part in data["meshes"][panel["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    bounds = data["accessors"][top["attributes"]["POSITION"]]
                    lifted += bounds["max"][1] - bounds["min"][1] > .035
                assert lifted == 2
            rails = [node for node in nodes if node["name"].startswith("South transit running rail")]
            assert len(rails) == 2
            assert all("mesh" in node for node in rails)
            masonry = [node for node in nodes if node["name"].startswith((
                "Station boundary curb", "Station perimeter coping",
                "Station stair guard rail", "Station stair guard post", "Station stair lower rail",
                "Station stair intermediate support", "Station column stepped footing",
                "Station ruin fractured pier", "Station ruin rear wall",
                "Station planter rim", "Station planter bed", "Station column concrete core",
                "Station ruin foundation", "Station ruin slipped slab",
                "Station planter rubble",
            ))]
            assert masonry
            edges = [node for node in nodes if node["name"].startswith("Station platform track edge")]
            trims = [node for node in nodes if node["name"].startswith("Station platform trim")]
            assert len(edges) == 2
            assert len(trims) == 10
            rubble = [nodes[index] for root in nodes
                      if root["name"] in {"Occludable_rubble_w", "Occludable_rubble_e"}
                      for index in root["children"]]
            assert len(rubble) == 6
            for node in masonry + edges + trims + rubble:
                crest, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in crest["attributes"]
            for identifier in ("top_ruin", "west_top_ruin"):
                ruin = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                assert sum(nodes[i]["name"].startswith("Station ruin fractured pier")
                           for i in ruin["children"]) == 2
            for identifier, prefix, count in (
                ("center_planter", "Station planter rim", 6),
                ("bench_n", "Station bench slat", 3),
                ("bench_s", "Station bench slat", 3),
                ("bench_n", "Station bench backrest", 1),
                ("bench_s", "Station bench backrest", 1),
            ):
                fixture = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                assert sum(nodes[i]["name"].startswith(prefix) for i in fixture["children"]) == count
            for row in surveyed:
                if "points" not in row:
                    continue
                boundary = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                trim = ("Station stair guard rail" if row["id"].endswith("_stairs_guard")
                        else "Station perimeter coping")
                trim_mesh, = [nodes[i] for i in boundary["children"] if nodes[i]["name"].startswith(trim)]
                trim_top, = [part for part in data["meshes"][trim_mesh["mesh"]]["primitives"]
                             if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert data["accessors"][trim_top["indices"]]["count"] == 6*(len(row["points"])-1)
                if row["id"].endswith("_stairs_guard"):
                    cw, ch = json.loads(survey_path.read_text())["canvas_size"]
                    gw, gh = json.loads(survey_path.with_name(f"{name}.walls.json").read_text())["grid"]
                    spans = [math.hypot((bx-ax)*gw/cw, (by-ay)*gh/ch)
                             for (ax, ay), (bx, by) in zip(row["points"], row["points"][1:])]
                    lower_rails = [nodes[i] for i in boundary["children"]
                                   if nodes[i]["name"].startswith("Station stair lower rail")]
                    widths = []
                    for rail in lower_rails:
                        bounds = [data["accessors"][part["attributes"]["POSITION"]]
                                  for part in data["meshes"][rail["mesh"]]["primitives"]]
                        widths.append(max(item["max"][0] for item in bounds)
                                      - min(item["min"][0] for item in bounds))
                    assert sorted(widths) == pytest.approx(sorted(span-.036 for span in spans if span >= .85))
                curb, = [nodes[i] for i in boundary["children"]
                         if nodes[i]["name"].startswith("Station boundary curb")]
                top, = [part for part in data["meshes"][curb["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert data["accessors"][top["indices"]]["count"] == 6*(len(row["points"])-1)
            for direction in ("nw", "ne", "sw", "se"):
                column = next(node for node in nodes if node["name"] == f"Occludable_column_{direction}")
                assert sum(nodes[i]["name"].startswith("Station column blue panel")
                           for i in column["children"]) == 3
            south = next(node for node in nodes if node["name"] == "South transit carriage")
            parts = [nodes[i]["name"] for i in south["children"]]
            rail_centers = sorted(rail["translation"][2] for rail in rails)
            wheels = [nodes[i] for i in south["children"]
                      if nodes[i]["name"].startswith("Transit carriage wheel")]
            assert len(wheels) == 8
            wheel_centers = sorted(south["translation"][2] + wheel["translation"][2] for wheel in wheels)
            assert wheel_centers == pytest.approx([center for center in rail_centers for _ in range(4)])
            assert all(wheel["translation"][1] - .16 == pytest.approx(.054) for wheel in wheels)
            assert sum(part.startswith("Transit carriage recessed coupler") for part in parts) == 2
            assert sum(part.startswith("Transit carriage dead lamp") for part in parts) == 4
            assert sum(part.startswith("Exposed transit roof rib") for part in parts) == 3
            assert not any(part.startswith("Transit carriage roof") for part in parts)
            train = next(node for node in nodes if node["name"] == "Occludable_west_train")
            for carriage, label in ((south, "Transit carriage underframe"), (train, "Transit carriage roof")):
                surface, = [nodes[i] for i in carriage["children"] if nodes[i]["name"].startswith(label)]
                top, = [part for part in data["meshes"][surface["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
                cabs = [nodes[i] for i in carriage["children"]
                        if nodes[i]["name"].startswith("Transit carriage cab")]
                assert len(cabs) == 2
                for cab in cabs:
                    top, = [part for part in data["meshes"][cab["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
            parts = [nodes[i]["name"] for i in train["children"]]
            assert sum(part.startswith("Transit carriage window mullion") for part in parts) == 14
            assert sum(part.startswith("Transit roof vent") for part in parts) == 3
            for identifier in ("west_platform", "east_platform"):
                platform = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                assert sum(nodes[i]["name"].startswith("Blue station cladding panel")
                           for i in platform["children"]) == 5
                assert sum(nodes[i]["name"].startswith("Station tactile strip rib")
                           for i in platform["children"]) == 15
        if name.endswith("_scavenger_plaza"):
            wall = next(node for node in nodes if node["name"] == "Occludable_wall_e")
            assert len(wall["children"]) == 3
            for index in wall["children"]:
                block = nodes[index]
                crest, = [part for part in data["meshes"][block["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in crest["attributes"]
            for row in surveyed:
                if row["id"].endswith("_ruin"):
                    ruin = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                    parts = [nodes[i]["name"] for i in ruin["children"]]
                    piers = [nodes[i] for i in ruin["children"]
                             if nodes[i]["name"].startswith("Scavenger broken perimeter pier")]
                    assert len(piers) == 3
                    for pier in piers:
                        surfaces = data["meshes"][pier["mesh"]]["primitives"]
                        assert sum(data["accessors"][part["indices"]]["count"] for part in surfaces) == 36
                    wall, = [nodes[i] for i in ruin["children"]
                             if nodes[i]["name"].startswith("Scavenger fractured perimeter wall")]
                    for masonry, vertices in [(pier, 6) for pier in piers] + [(wall, 30)]:
                        crest, = [part for part in data["meshes"][masonry["mesh"]]["primitives"]
                                  if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                        assert "TEXCOORD_0" in crest["attributes"]
                        assert data["accessors"][crest["indices"]]["count"] == vertices
                        concrete, = [data["materials"][part["material"]]
                                     for part in data["meshes"][masonry["mesh"]]["primitives"]
                                     if part != crest]
                        albedo = concrete["pbrMetallicRoughness"]["baseColorTexture"]["index"]
                        assert data["images"][data["textures"][albedo]["source"]]["name"] == (
                            "Weathered scavenger plaza concrete"
                        )
                    panels = [nodes[i] for i in ruin["children"]
                              if nodes[i]["name"].startswith(("Scavenger fallen floor panel",
                                                             "Scavenger fallen perimeter masonry"))]
                    assert len(panels) == 4
                    for panel in panels:
                        top, = [part for part in data["meshes"][panel["mesh"]]["primitives"]
                                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                        assert "TEXCOORD_0" in top["attributes"]
            wreck = next(node for node in nodes if node["name"] == "Occludable_wreck_se")
            assert "rotation" in wreck
            wreck_parts = [nodes[i] for i in wreck["children"]]
            asset = Path("E:/CyberCity2085-3d-lab/environment-library/assets/"
                         "convoy_reconstructed_wreck/model.glb")
            if asset.is_file():
                truck, = wreck_parts
                assert truck["name"].startswith("Scavenger reconstructed stripped truck")
                primitives = data["meshes"][truck["mesh"]]["primitives"]
                assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                           for part in primitives)
            else:
                assert sum(node["name"].startswith("Wreck flatbed crossmember") for node in wreck_parts) == 7
            for identifier, fabrics in (("market_n", {"sand", "olive"}),
                                        ("market_center", set()), ("table_w", set())):
                stall = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                parts = [nodes[i]["name"] for i in stall["children"]]
                assert sum(part.startswith("Scavenger parts bin") for part in parts) == 3
                for tray in (nodes[i] for i in stall["children"]
                             if nodes[i]["name"].startswith("Scavenger parts bin")):
                    tray_surfaces = data["meshes"][tray["mesh"]]["primitives"]
                    assert {data["materials"][part["material"]]["name"] for part in tray_surfaces} == {
                        "Weathered undercarriage", "Scavenger worn steel",
                    }
                    assert sum(data["accessors"][part["indices"]]["count"] for part in tray_surfaces) == 84
                counter = next(nodes[i] for i in stall["children"]
                               if nodes[i]["name"].startswith("Salvaged market counter"))
                surfaces = data["meshes"][counter["mesh"]]["primitives"]
                has_source_top = any(data["materials"][part["material"]]["name"] == "Original rooftop artwork"
                                     for part in surfaces)
                assert has_source_top == (not fabrics)
                stock = ("Scavenger reclaimed bearing" if identifier == "market_n"
                         else "Scavenger used motor housing")
                assert sum(part.startswith(stock) for part in parts) == 1
                counter, = [nodes[i] for i in stall["children"]
                            if nodes[i]["name"].startswith("Salvaged market counter")]
                steel, = [data["materials"][part["material"]]
                          for part in data["meshes"][counter["mesh"]]["primitives"]
                          if data["materials"][part["material"]]["name"] == "Scavenger worn steel"]
                assert "baseColorTexture" in steel["pbrMetallicRoughness"]
                assert "normalTexture" in steel
                assert {part.split()[2].split(".")[0] for part in parts
                        if part.startswith("Salvaged canopy ")
                        and not part.startswith(("Salvaged canopy post", "Salvaged canopy bound hem"))} == fabrics
                for index in stall["children"]:
                    cloth = nodes[index]
                    if cloth["name"].split()[:2] == ["Salvaged", "canopy"] and not cloth["name"].startswith("Salvaged canopy post"):
                        shell, = data["meshes"][cloth["mesh"]]["primitives"]
                        assert data["accessors"][shell["indices"]]["count"] == 24
                        assert data["materials"][shell["material"]]["name"] == "Original rooftop artwork"
                        assert "TEXCOORD_0" in shell["attributes"]
            for row in surveyed:
                if row["id"] not in {"northeast_barricade", "southwest_barricade"}:
                    continue
                barricade = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                parts = [nodes[i]["name"] for i in barricade["children"]]
                segments = len(row["points"])-1
                assert sum(part.startswith("Scavenger scrap barricade") for part in parts) == segments
                assert sum(part.startswith("Scavenger barricade brace") for part in parts) == segments*3
                assert sum(part.startswith("Scavenger overlapping scrap plate") for part in parts) == segments*3
                for index in barricade["children"]:
                    part = nodes[index]
                    if part["name"].startswith(("Scavenger scrap barricade", "Scavenger overlapping scrap plate",
                                                "Scavenger barricade brace")):
                        crest, = [item for item in data["meshes"][part["mesh"]]["primitives"]
                                  if data["materials"][item["material"]]["name"] == "Original rooftop artwork"]
                        assert "TEXCOORD_0" in crest["attributes"]
                        if part["name"].startswith("Scavenger overlapping scrap plate"):
                            bounds = data["accessors"][crest["attributes"]["POSITION"]]
                            assert bounds["max"][1] - bounds["min"][1] > .08
        if name.endswith("_flooded_civic_square"):
            concrete = next(material for material in data["materials"]
                            if material["name"] == "Exposed concrete aggregate")
            color = concrete["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            assert data["images"][data["textures"][color]["source"]]["name"] == "Weathered flooded square concrete"
            for identifier in ("broken_wall_w", "broken_wall_s"):
                root = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                segment, = [nodes[i] for i in root["children"] if "mesh" in nodes[i]]
                cap, = [part for part in data["meshes"][segment["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in cap["attributes"]
                height = data["accessors"][cap["attributes"]["POSITION"]]
                assert height["max"][1] - height["min"][1] > .08
            assert "normalTexture" in concrete
            by_name = {node["name"]: node for node in nodes}
            assert "mesh" in by_name["Flooded civic square water surface"]
            bus = by_name["Occludable_bus_west"]
            assert "rotation" in bus
            bus_roof, = [nodes[i] for i in bus["children"]
                         if nodes[i]["name"] == "Surviving bus roof"]
            top, = [part for part in data["meshes"][bus_roof["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
            assert sum(nodes[i]["name"].startswith("Exposed bus window pillar")
                       for i in bus["children"]) == 8
            monument = by_name["Occludable_monument"]
            assert sum(nodes[i]["name"].startswith("Flooded monument") for i in monument["children"]) == 4
            steps = [nodes[i] for i in monument["children"]
                     if nodes[i]["name"].startswith("Flooded monument") and nodes[i]["name"].endswith(" step")]
            assert len(steps) == 2
            for step in steps:
                cap, = [part for part in data["meshes"][step["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in cap["attributes"]
            for row in surveyed:
                if "ruin" in row["id"] or row["id"] == "ne_corner":
                    ruin = by_name[f"Occludable_{row['id']}"]
                    parts = [nodes[i]["name"] for i in ruin["children"]]
                    assert sum(part.startswith("Flooded ruin blue plinth panel") for part in parts) == 3
                    base, = [nodes[i] for i in ruin["children"]
                             if nodes[i]["name"] == row["id"] + " rubble base"]
                    base_top, = [part for part in data["meshes"][base["mesh"]]["primitives"]
                                 if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in base_top["attributes"]
                    slab = next(nodes[i] for i in ruin["children"]
                                if nodes[i]["name"].startswith("Flooded ruin fallen upper floor"))
                    cap, = [part for part in data["meshes"][slab["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in cap["attributes"]
                    assert sum(part.startswith("Flooded ruin fallen column") for part in parts) == 1
                    assert sum(part.startswith("Flooded ruin interior rubble") for part in parts) == 3
                if row["id"].startswith("planter_"):
                    planter = by_name[f"Occludable_{row['id']}"]
                    bed = next(nodes[i] for i in planter["children"] if nodes[i]["name"] == row["id"])
                    soil, = [part for part in data["meshes"][bed["mesh"]]["primitives"]
                             if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in soil["attributes"]
                    coping, = [nodes[i] for i in planter["children"]
                               if nodes[i]["name"].startswith("Flooded planter continuous coping")]
                    primitives = data["meshes"][coping["mesh"]]["primitives"]
                    assert sum(data["accessors"][part["indices"]]["count"] for part in primitives) == 24*len(row["polygon"])
                    rim_top, = [part for part in primitives
                                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in rim_top["attributes"]
                    assert any(nodes[i]["name"].startswith("Flooded planter broken masonry")
                               for i in planter["children"])
        if name.endswith("_burned_market_block"):
            cover = next(node for node in nodes if node["name"].startswith("Blue corrugated market cover"))
            top, = [part for part in data["meshes"][cover["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
            for row in surveyed:
                if row["id"].endswith("_ruin") or row["id"] == "ne_corner":
                    ruin = next(node for node in nodes if node["name"] == f"Occludable_{row['id']}")
                    parts = [nodes[index]["name"] for index in ruin["children"]]
                    canopy, = [nodes[index] for index in ruin["children"]
                               if nodes[index]["name"].startswith("Charred market roof remnant")]
                    base = next(nodes[index] for index in ruin["children"]
                                if " rubble base" in nodes[index]["name"])
                    assert any(data["materials"][part["material"]]["name"] == "Original rooftop artwork"
                               for part in data["meshes"][base["mesh"]]["primitives"])
                    assert len(canopy["children"]) == 4
                    surfaces = data["meshes"][canopy["mesh"]]["primitives"]
                    assert sum(data["accessors"][part["indices"]]["count"] for part in surfaces) == 72
                    top, = [part for part in surfaces
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert data["accessors"][top["indices"]]["count"] == 15
                    assert "TEXCOORD_0" in top["attributes"]
                    assert sum(part.startswith("Exposed market roof joist") for part in parts) == 2
                    fragments = [nodes[index] for index in ruin["children"]
                                 if nodes[index]["name"].startswith("Fallen market floor fragment")]
                    assert len(fragments) == 3
                    for fragment in fragments:
                        top, = [part for part in data["meshes"][fragment["mesh"]]["primitives"]
                                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                        assert "TEXCOORD_0" in top["attributes"]
                    shutter = next(nodes[i] for i in ruin["children"]
                                   if nodes[i]["name"].startswith("Buckled market storefront shutter"))
                    assert sum(nodes[i]["name"].startswith("Buckled shutter slat")
                               for i in shutter["children"]) == 5
            for identifier, has_canvas in (("stall_w", False), ("stall_middle", True)):
                stall = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                parts = [nodes[index]["name"] for index in stall["children"]]
                assert sum(part.startswith("Charred stall upright") for part in parts) == 4
                assert any(part.startswith("Torn market canvas") for part in parts) == has_canvas
                if has_canvas:
                    canopy = next(nodes[i] for i in stall["children"]
                                  if nodes[i]["name"].startswith("Torn market canvas"))
                    surface, = data["meshes"][canopy["mesh"]]["primitives"]
                    assert "TEXCOORD_0" in surface["attributes"]
                    assert data["materials"][surface["material"]]["name"] == "Original rooftop artwork"
                if identifier == "stall_w":
                    tray, = [nodes[i] for i in stall["children"]
                             if nodes[i]["name"].startswith("Burned stall fallen stock tray")]
                    assert len(tray["children"]) == 2
            steel = next(node for node in nodes if node["name"] == "Occludable_stall_se")
            parts = [nodes[index]["name"] for index in steel["children"]]
            assert sum(part.startswith("Corrugated cover rib") for part in parts) == 9
            assert not any(part.startswith("Torn market canvas") for part in parts)
        if name.endswith("_ruined_downtown"):
            concrete = next(material for material in data["materials"]
                            if material["name"] == "Exposed concrete aggregate")
            assert "normalTexture" in concrete
            asset = Path("E:/CyberCity2085-3d-lab/environment-library/assets/"
                         "convoy_reconstructed_wreck/model.glb")
            if asset.is_file():
                group = next(node for node in nodes if node["name"] == "Occludable_truck_mid")
                truck, = [nodes[i] for i in group["children"]]
                assert truck["name"].startswith("Downtown reconstructed stripped truck")
                surfaces = data["meshes"][truck["mesh"]]["primitives"]
                assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                           for part in surfaces)
            for identifier in ("bus_sw", "wreck_mid_e"):
                bus = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
                parts = [nodes[index]["name"] for index in bus["children"]]
                floor = next(nodes[i] for i in bus["children"]
                             if nodes[i]["name"].startswith("Bus wreck floor"))
                top, = [part for part in data["meshes"][floor["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
                assert sum(part.startswith("Exposed bus window pillar") for part in parts) == 8
                assert "rotation" in bus
            for node in nodes:
                label = node["name"]
                if label.startswith("Occludable_") and ("ruin" in label or label.endswith("ne_corner")):
                    parts = [nodes[index]["name"] for index in node["children"]]
                    base = next(nodes[index] for index in node["children"]
                                if " rubble base" in nodes[index]["name"])
                    cap, = [part for part in data["meshes"][base["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in cap["attributes"]
                    assert sum(part.startswith("Exposed corner column") for part in parts) == 2
                    assert any(part.startswith("Broken upper floor remnant") for part in parts)
                    assert sum(part.startswith("Surviving blue facade panel") for part in parts) == 4
                    assert sum(part.startswith("Downtown collapsed floor fragment") for part in parts) == 3
                    for index in node["children"]:
                        panel = nodes[index]
                        if panel["name"].startswith(("Broken upper floor remnant", "Downtown collapsed floor fragment")):
                            top, = [part for part in data["meshes"][panel["mesh"]]["primitives"]
                                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                            assert "TEXCOORD_0" in top["attributes"]

@pytest.mark.parametrize("variant", ("03", "08"))
def test_collapsed_span_export_includes_textured_fracture_faces(variant):
    path = catalogue_environment(f"wasteland_city_{variant}_collapsed_overpass")
    if not path.is_file():
        pytest.skip("Run the local Overpass Blender batch first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
    aggregate = next(i for i, material in enumerate(data["materials"])
                     if material["name"] == "Exposed concrete aggregate")
    seam = next(material for material in data["materials"]
                if material["name"] == "Overpass exposed fracture concrete")
    assert "baseColorTexture" in seam["pbrMetallicRoughness"]
    assert "normalTexture" in seam
    assert "baseColorTexture" in data["materials"][aggregate]["pbrMetallicRoughness"]
    assert any(primitive.get("material") == aggregate and "TEXCOORD_0" in primitive["attributes"]
               for mesh in data["meshes"] for primitive in mesh["primitives"])
    nodes = data["nodes"]
    root_nodes = {nodes[index]["name"]: nodes[index]
                  for index in data["scenes"][data["scene"]]["nodes"]}
    for number in range(1, 5):
        ramp = root_nodes[f"Collapsed overpass ramp {number}"]
        primitives = data["meshes"][ramp["mesh"]]["primitives"]
        assert len(primitives) == 2
        assert all("TEXCOORD_0" in part["attributes"] for part in primitives)
        surface = data["accessors"][primitives[0]["attributes"]["POSITION"]]
        assert surface["min"][1] == pytest.approx(.008)
        assert surface["max"][1] == pytest.approx(.20)
        # Each deck section has two side quads and one underside quad.
        deck_indices = data["accessors"][primitives[0]["indices"]]["count"]
        shell_indices = data["accessors"][primitives[1]["indices"]]["count"]
        assert shell_indices == 3*deck_indices + 12  # two end caps
    for obstacle in ("collapsed_center_span", "collapsed_north_span"):
        assert f"Occludable_{obstacle}" in root_nodes
        fragment = next(nodes[index] for index in root_nodes[f"Occludable_{obstacle}"]["children"]
                        if nodes[index]["name"] == obstacle)
        assert_road_cap_above_backing(data, fragment)
        assert all("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                   for part in data["meshes"][fragment["mesh"]]["primitives"])
        parts = [nodes[index] for index in root_nodes[f"Occludable_{obstacle}"]["children"]]
        assert sum(node["name"].startswith("Overpass exposed edge reinforcement")
                   for node in parts) >= 2
        roadbed = root_nodes[f"{obstacle} retained roadbed"]
        roadbed_parts = data["meshes"][roadbed["mesh"]]["primitives"]
        assert {data["materials"][part["material"]]["name"] for part in roadbed_parts} == {
            "Overpass exposed fracture concrete", "Original rooftop artwork",
        }
        assert all("TEXCOORD_0" in part["attributes"] for part in roadbed_parts)
    guardrail_groups = [node for node in nodes if node["name"].startswith("Occludable_overpass_")
                        and "_rail" in node["name"]]
    assert len(guardrail_groups) == 4
    for group in guardrail_groups:
        assert all(" sloped guardrail" in nodes[index]["name"] for index in group["children"])
        for index in group["children"]:
            rail = nodes[index]
            assert rail["translation"][1] == pytest.approx(-.025)
            cap, = [part for part in data["meshes"][rail["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in cap["attributes"]
            assert data["accessors"][cap["indices"]]["count"] == 6
            bounds = data["accessors"][cap["attributes"]["POSITION"]]
            assert bounds["max"][1] == pytest.approx(bounds["min"][1])
    for quadrant in ("nw", "ne", "sw", "se"):
        for suffix, part in (("inner_ruin", "Fallen retaining slab"),
                             ("ruin", "Surviving corner pier")):
            ruin = root_nodes[f"Occludable_{quadrant}_{suffix}"]
            names = [nodes[index]["name"] for index in ruin["children"]]
            assert any(name.startswith(part) for name in names)
            assert sum(name.startswith("Scattered concrete fragment") for name in names) == 4
            capped_names = ("Ruined foundation", "Broken ramp-side retaining wall", "Fallen retaining slab",
                            "Fractured exterior wall", "Surviving corner pier", "Scattered concrete fragment")
            capped = [nodes[index] for index in ruin["children"]
                      if nodes[index]["name"].startswith(capped_names)]
            assert len(capped) == (8 if suffix == "inner_ruin" else 9)
            for masonry in capped:
                cap, = [part for part in data["meshes"][masonry["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in cap["attributes"]
                if masonry["name"].startswith(("Broken ramp-side retaining wall", "Fractured exterior wall")):
                    height = data["accessors"][cap["attributes"]["POSITION"]]
                    assert height["max"][1] - height["min"][1] > .04


def test_convoy_crossing_has_distinct_cargo_trucks():
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/"
                "wasteland_outdoor_11_convoy_crossing/environment.glb")
    if not path.is_file():
        pytest.skip("Build Convoy Crossing on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    barriers = [node for node in nodes if node["name"].startswith("Convoy chipped roadside barrier")]
    assert barriers
    for barrier in barriers:
        crest, = [part for part in data["meshes"][barrier["mesh"]]["primitives"]
                  if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in crest["attributes"]
        assert data["accessors"][crest["indices"]]["count"] == 18
    groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
    reconstructed_wreck = Path("E:/CyberCity2085-3d-lab/environment-library/assets/"
                               "convoy_reconstructed_wreck/model.glb")
    if reconstructed_wreck.is_file():
        for identifier in ("wreck_w", "wreck_ne", "wreck_se", "wreck_southwest"):
            truck, = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
            assert truck["name"].startswith("Convoy reconstructed stripped truck")
            surfaces = data["meshes"][truck["mesh"]]["primitives"]
            assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                       for part in surfaces)
    flatbeds = [[nodes[index]["name"] for index in children] for name, children in groups.items()
                if name.startswith("Occludable_wreck_")
                and any(nodes[index]["name"].startswith("Wreck flatbed crossmember")
                        for index in children)]
    assert len(flatbeds) == (0 if reconstructed_wreck.is_file() else 4)
    for parts in flatbeds:
        assert sum(part.startswith("Wreck flatbed crossmember") for part in parts) == 3
        assert sum(part.startswith("Wreck exposed frame rail") for part in parts) == 2
        assert sum(part.startswith("Wreck exposed rear axle") for part in parts) == 2
        assert sum(part.startswith("Wreck exposed drive shaft") for part in parts) == 1
        assert not any(part.startswith("Convoy cargo bed") for part in parts)
    for identifier, load in {
        "convoy_w": "Convoy tarpaulin load", "convoy_mw": "Convoy tanker vessel",
        "convoy_me": "Convoy strapped crate", "convoy_e": "Convoy tarpaulin load",
        "convoy_far_e": "Convoy tarpaulin load",
    }.items():
        parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
        if any(part.startswith("Convoy reconstructed") for part in parts):
            truck, = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
            kind = {"convoy_mw": "tanker", "convoy_me": "cargo truck"}.get(identifier, "canvas truck")
            assert truck["name"].startswith(f"Convoy reconstructed {kind}")
            surfaces = data["meshes"][truck["mesh"]]["primitives"]
            source_canvas = [part for part in surfaces
                             if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert len(source_canvas) == (1 if identifier == "convoy_e" else 0)
            assert all("TEXCOORD_0" in part["attributes"] for part in source_canvas)
            assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                       for part in surfaces)
            continue
        assert any(part.startswith(load) for part in parts), identifier
        for index in groups[f"Occludable_{identifier}"]:
            node = nodes[index]
            if node["name"].split(".")[0] not in {
                "Convoy cab", "Convoy tarpaulin load", "Convoy tanker vessel", "Convoy strapped crate",
            }:
                continue
            surfaces = data["meshes"][node["mesh"]]["primitives"]
            materials = {data["materials"][part["material"]]["name"] for part in surfaces}
            assert "Original rooftop artwork" in materials and len(materials) == 2
            if node["name"].split(".")[0] in {"Convoy cab", "Convoy tanker vessel"}:
                assert "Convoy worn body steel" in materials
                steel = next(material for material in data["materials"]
                             if material["name"] == "Convoy worn body steel")
                assert "normalTexture" in steel
                assert "metallicRoughnessTexture" in steel["pbrMetallicRoughness"]
        assert sum(part.startswith("Convoy grille louver") for part in parts) == 3
        assert sum(part.startswith("Convoy headlamp lens") for part in parts) == 2
        assert sum(part.startswith("Convoy wheel") for part in parts) == 6
        assert sum(part.startswith("Convoy axle hub") for part in parts) == 6
        assert sum(part.startswith("Convoy door glazing") for part in parts) == 2
        assert sum(part.startswith("Convoy front mudguard") for part in parts) == 2
        for index in groups[f"Occludable_{identifier}"]:
            wheel = nodes[index]
            if wheel["name"].startswith("Convoy wheel"):
                primitive = data["meshes"][wheel["mesh"]]["primitives"][0]
                positions = data["accessors"][primitive["attributes"]["POSITION"]]
                assert wheel["translation"][1] == pytest.approx(positions["max"][0], abs=1e-5)
        if identifier == "convoy_mw":
            assert sum(part.startswith("Convoy tanker rear fender") for part in parts) == 2
            assert any(part.startswith("Convoy tanker cradle beam") for part in parts)
            assert not any(part.startswith("Convoy cargo bed") for part in parts)
            assert sum(part.startswith("Convoy tanker dished end") for part in parts) == 2
            assert any(part.startswith("Convoy tanker inspection hatch") for part in parts)
            assert sum(part.startswith("Convoy tanker saddle bracket") for part in parts) == 4
        if identifier == "convoy_me":
            assert sum(part.startswith("Convoy crate lid batten") for part in parts) == 12


@pytest.mark.parametrize("variant", ("03", "08"))
def test_wrecked_highway_heavy_wrecks_have_exposed_flatbeds(variant):
    path = catalogue_environment(f"wasteland_outdoor_{variant}_wrecked_highway")
    if not path.is_file():
        pytest.skip("Build Wrecked Highway on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
        nodes = data["nodes"]
    groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
    reconstructed = Path("E:/CyberCity2085-3d-lab/environment-library/assets/"
                         "convoy_reconstructed_wreck/model.glb")
    for name in ("north_collapsed_span", "south_collapsed_ramp"):
        roadbed = next(node for node in nodes if node["name"] == f"{name} retained roadbed")
        roadbed_parts = data["meshes"][roadbed["mesh"]]["primitives"]
        assert {data["materials"][part["material"]]["name"] for part in roadbed_parts} == {
            "Dark fractured concrete edge", "Original rooftop artwork",
        }
        top, = [part for part in roadbed_parts
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    for identifier in ("wreck_mid_w", "wreck_mid_e", "wreck_e", "wreck_far_e", "wreck_middle5"):
        parts = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
        if reconstructed.is_file():
            truck, = [part for part in parts if part["name"].startswith("Highway reconstructed stripped truck")]
            assert truck["name"].startswith("Highway reconstructed stripped truck")
            assert sum(part["name"].startswith("Highway cargo cage upright") for part in parts) == (
                8 if identifier == "wreck_mid_e" else 0
            )
            assert sum(part["name"].startswith("Highway cargo cage crossbar") for part in parts) == (
                4 if identifier == "wreck_mid_e" else 0
            )
            sheets = [part for part in parts if part["name"].startswith("Highway buckled bed sheet")]
            assert len(sheets) == (2 if identifier == "wreck_mid_w" else 0)
            for sheet in sheets:
                top, = [part for part in data["meshes"][sheet["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            primitives = data["meshes"][truck["mesh"]]["primitives"]
            assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                       for part in primitives)
        else:
            assert sum(part["name"].startswith("Wreck flatbed crossmember") for part in parts) == 7
            assert sum(part["name"].startswith("Convoy wheel") for part in parts) == 6
    assert not any(nodes[index]["name"].startswith("Wreck flatbed")
                   for index in groups["Occludable_wreck_sw"])
    for identifier in ("north_collapsed_span", "south_collapsed_ramp"):
        assert any(nodes[index]["name"].startswith("Highway exposed edge reinforcement")
                   and "mesh" in nodes[index] for index in groups[f"Occludable_{identifier}"])
        deck = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                    if nodes[index]["name"] == identifier)
        materials = {data["materials"][primitive["material"]]["name"]
                     for primitive in data["meshes"][deck["mesh"]]["primitives"]}
        assert {"Original rooftop artwork", "Exposed concrete aggregate"} <= materials
        assert_road_cap_above_backing(data, deck)


@pytest.mark.parametrize("variant", ("04", "09"))
def test_trainyard_wagon_geometry_varies_by_reference_type(variant):
    path = catalogue_environment(f"wasteland_outdoor_{variant}_rusted_trainyard")
    if not path.is_file():
        pytest.skip("Build Rusted Trainyard on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    steel = next(material for material in data["materials"] if material["name"] == "Trainyard worn steel")
    assert "normalTexture" in steel
    color = steel["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    assert data["images"][data["textures"][color]["source"]]["name"] == "Trainyard oxidized plate color"
    groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
    for identifier in ("container_s1", "container_s2", "container_sw", "east_cargo"):
        container, = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                      if nodes[index]["name"].startswith("Warehouse shipping container")]
        materials = {data["materials"][part["material"]]["name"]
                     for part in data["meshes"][container["mesh"]]["primitives"]}
        assert {"Trainyard worn steel", "Original rooftop artwork", "Weathered undercarriage"} <= materials
    crane, = [nodes[index] for index in groups["Occludable_crane_e"]
              if nodes[index]["name"].startswith("Dockside loading crane")]
    surfaces = data["meshes"][crane["mesh"]]["primitives"]
    assert sum(data["accessors"][part["indices"]]["count"] for part in surfaces) >= 540
    footing_tops, = [part for part in surfaces
                     if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
    assert "TEXCOORD_0" in footing_tops["attributes"]
    for identifier in ("south_crane_w", "south_crane_e"):
        remnant, = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
        crest, = [part for part in data["meshes"][remnant["mesh"]]["primitives"]
                  if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in crest["attributes"]
    for identifier, component in {
        "wagon_n1": "Covered wagon roof", "wagon_n3": "Open wagon recessed floor",
        "wagon_mid": "Open wagon recessed floor", "wagon_s": "Rail tanker cylinder",
        "north_tank": "Rail tanker cylinder",
    }.items():
        parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
        assert any(part.startswith(component) for part in parts), identifier
        assert sum(part.split(".")[0] == "Wagon bogie" for part in parts) == 2
        assert sum(part.startswith("Wagon bogie wheel") for part in parts) == 8
        assert sum(part.startswith("Wagon bogie side frame") for part in parts) == 4
        assert sum(part.startswith("Wagon side sill") for part in parts) == 2
        for index in groups[f"Occludable_{identifier}"]:
            wheel = nodes[index]
            if wheel["name"].startswith("Wagon bogie wheel"):
                surface, = data["meshes"][wheel["mesh"]]["primitives"]
                assert data["materials"][surface["material"]]["name"] == "Trainyard worn wheel steel"
        if component == "Open wagon recessed floor":
            assert sum(part.startswith("Open wagon side stiffener") for part in parts) == 14
            floor, = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                      if nodes[index]["name"].startswith(component)]
            top, = [part for part in data["meshes"][floor["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
        if component == "Covered wagon roof":
            assert sum(part.startswith("Wagon sliding door pressed rib") for part in parts) == 8
        if component == "Rail tanker cylinder":
            assert sum(part.startswith("Tanker hatch lid") for part in parts) == 2
            tank, = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                     if nodes[index]["name"].startswith(component)]
            surfaces = data["meshes"][tank["mesh"]]["primitives"]
            assert {data["materials"][part["material"]]["name"] for part in surfaces} == {
                "Trainyard worn steel", "Original rooftop artwork",
            }
            assert all("TEXCOORD_0" in part["attributes"] for part in surfaces)
        if identifier == "wagon_n1":
            roof = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                        if nodes[index]["name"].startswith("Covered wagon roof"))
            top, = [part for part in data["meshes"][roof["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
            assert sum(part.startswith("Wagon sliding door runner") for part in parts) == 4
            assert sum(part.startswith("Wagon sliding door pull") for part in parts) == 2
    bridge = next(node for node in nodes if node["name"] == "Trainyard turntable bridge")
    wagon = next(node for node in nodes if node["name"] == "Occludable_wagon_turntable")
    assert bridge["rotation"] == wagon["rotation"]
    rails = [nodes[index] for index in bridge["children"]
             if nodes[index]["name"].startswith("Turntable bridge rail")]
    wheels = [nodes[index] for index in wagon["children"]
              if nodes[index]["name"].startswith("Wagon bogie wheel")]
    assert len(wheels) == 8
    assert len({wheel["mesh"] for wheel in wheels}) == 1
    assert len(rails) == 2
    assert wagon["translation"][0] == pytest.approx(bridge["translation"][0])
    assert wagon["translation"][2] == pytest.approx(bridge["translation"][2])
    wheel_offsets = sorted(wheel["translation"][2] for wheel in wheels)
    rail_offsets = sorted(rail["translation"][2] for rail in rails)
    assert wheel_offsets == pytest.approx([offset for offset in rail_offsets for _ in range(4)], abs=1e-5)
    assert wagon["translation"][1] == pytest.approx(rails[0]["translation"][1] + .024)
    parts = [nodes[index]["name"] for index in bridge["children"]]
    rim, = [nodes[index] for index in bridge["children"]
            if nodes[index]["name"].startswith("Turntable circular rim")]
    crown, = [part for part in data["meshes"][rim["mesh"]]["primitives"]
              if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
    assert "TEXCOORD_0" in crown["attributes"]
    assert data["accessors"][crown["indices"]]["count"] == 48 * 6
    assert sum(part.startswith("Turntable bridge rail") for part in parts) == 2
    deck, = [nodes[index] for index in bridge["children"]
             if nodes[index]["name"].startswith("Turntable bridge deck")]
    top, = [part for part in data["meshes"][deck["mesh"]]["primitives"]
            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
    assert "TEXCOORD_0" in top["attributes"]
    assert sum(part.startswith("Turntable bridge edge beam") for part in parts) == 2
    assert sum(part.startswith("Turntable sleeper") for part in parts) == 15
    for identifier, fragments in (("northwest_ruin", 3), ("northeast_ruin", 2)):
        parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
        assert sum(part.startswith("Workshop rear wall with fractured crest") for part in parts) == 1
        aggregate = next(mat for mat in data["materials"] if mat["name"] == "Exposed concrete aggregate")
        albedo = aggregate["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        assert data["images"][data["textures"][albedo]["source"]]["name"] == "Weathered trainyard concrete"
        wall_names = ("Workshop rear wall with fractured crest", "Workshop return wall", "Fallen workshop masonry",
                      "Broken workshop frontage")
        walls = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                 if nodes[index]["name"].startswith(wall_names)]
        assert len(walls) == fragments + 5
        rear_edges = []
        return_edges = []
        for wall in walls:
            crest, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                      if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in crest["attributes"]
            if wall["name"].startswith("Workshop rear wall"):
                assert data["accessors"][crest["indices"]]["count"] == 6 * 6
                position = data["accessors"][crest["attributes"]["POSITION"]]
                rear_edges = [position[bound][0] for bound in ("min", "max")]
            if wall["name"].startswith("Workshop return wall"):
                positions = [data["accessors"][part["attributes"]["POSITION"]]
                             for part in data["meshes"][wall["mesh"]]["primitives"]]
                x = wall["translation"][0]
                return_edges.append((x + min(pos["min"][0] for pos in positions),
                                     x + max(pos["max"][0] for pos in positions)))
        left, right = sorted(return_edges)
        assert rear_edges == pytest.approx([left[1], right[0]], abs=1e-4)
        assert not any(part.startswith("Workshop broken rear wall crest") for part in parts)
        assert sum(part.startswith("Broken workshop frontage") for part in parts) == fragments
        assert any(part.startswith("Workshop rear wall") for part in parts)
        assert any(part.startswith("Workshop service cabinet") for part in parts)
        if identifier == "northwest_ruin":
            assert any(part.startswith("Workshop parts crate") for part in parts)
            assert any(part.startswith("Workshop fan assembly") for part in parts)


def test_turntable_ballast_stays_inside_the_wagon_footprint():
    from PIL import Image
    from prepare_floor248 import restore_donor_pavement

    floor = Image.new("RGB", (24, 24))
    source = Image.new("RGB", floor.size, (180, 140, 90))
    survey = {"canvas_size": floor.size, "walls": [
        {"id": "wagon_turntable", "rect": [4, 5, 18, 20]},
    ]}
    result = restore_donor_pavement(floor, source, survey, {"wagon_turntable": (0, 0, 4, 4)})
    assert result.getbbox() == (5, 6, 17, 19)
    assert result.getpixel((11, 12))[0] > result.getpixel((5, 6))[0] > 0
