"""Verify the urban batch exported lateral details under its occlusion roots."""
import json
from pathlib import Path
import struct

import pytest

from catalogue_test_assets import catalogue_environment


@pytest.mark.parametrize("name", [
    "city_exterior_waterfront_docks", "cybercity_street_02_neon_market_alley",
    "cybercity_street_08_elevated_freeway", "cybercity_street_12_industrial_district",
    "cybercity_street_14_bridge_access",
])
def test_urban_trucks_export_textured_source_silhouettes(name):
    path = catalogue_environment(name)
    library = Path("E:/CyberCity2085-3d-lab/environment-library/assets")
    if not path.is_file() or not all((library / model / "model.glb").is_file()
                                    for model in ("convoy_reconstructed_cargo", "convoy_canvas_truck", "derelict_suv275")):
        pytest.skip("Build the map and cargo models on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    maps = Path(__file__).resolve().parents[2] / "assets/maps"
    rows = json.loads((maps / f"{name}.wall-traces.json").read_text())["walls"]
    for row in rows:
        identifier = row["id"]
        if not identifier.startswith("truck_"):
            continue
        silhouette = "cargo vehicle" if (name, identifier) in {
            ("city_exterior_waterfront_docks", "truck_north"),
            ("cybercity_street_02_neon_market_alley", "truck_nw"),
        } else "SUV"
        node, = [node for node in data["nodes"] if node["name"] == f"{identifier} textured {silhouette}"]
        assert any("baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                   for part in data["meshes"][node["mesh"]]["primitives"])


def test_rooftop_trace_copings_are_continuous():
    name = "city_exterior_rooftop_access"
    path = catalogue_environment(name)
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    maps = Path(__file__).resolve().parents[2] / "assets/maps"
    traces = json.loads((maps / f"{name}.wall-traces.json").read_text())["walls"]
    nodes = data["nodes"]
    for row in traces:
        identifier = row["id"]
        if identifier.endswith(("_lift", "_plant")):
            root, = [node for node in nodes if node["name"] == f"Occludable_{identifier}"]
            feature = "rooftop lift entrance" if identifier.endswith("_lift") else "plant ventilation grille"
            assert any(nodes[index]["name"] == f"{identifier} {feature}" for index in root["children"])
    for row in traces:
        if "points" not in row:
            continue
        root, = [node for node in data["nodes"] if node["name"] == f"Occludable_{row['id']}"]
        coping, = [data["nodes"][index] for index in root["children"]
                   if " coping" in data["nodes"][index]["name"]]
        top, = [part for part in data["meshes"][coping["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert data["accessors"][top["indices"]]["count"] == 6 * (len(row["points"]) - 1)


@pytest.mark.parametrize(("map_name", "identifiers"), [
    ("city_exterior_parking_garage", ("ramp_guard", "west_guard", "east_guard")),
    ("city_district_civic_center", ("southwest_barrier", "southeast_barrier", "north_bollards")),
    ("city_exterior_parking_garage", ("north_rail", "west_rail", "east_rail")),
    ("city_exterior_elevated_freeway", ("upper_bridge_west_rail", "lower_bridge_east_rail")),
    ("cybercity_street_03_elevated_freeway", ("bridge_rail_n trim", "bridge_rail_s trim")),
    ("cybercity_street_15_billboard_avenue", ("north_barrier_w rim", "south_barrier_e rim")),
    ("city_exterior_corporate_plaza", ("planter_nw rim", "planter_se rim")),
])
def test_exterior_barriers_have_source_textured_tops(map_name, identifiers):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the experimental map on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    for identifier in identifiers:
        segments = [node for node in data["nodes"] if "mesh" in node
                    and node["name"].split(".")[0] == identifier]
        assert len(segments) == 1
        for segment in segments:
            if map_name == "city_exterior_parking_garage" and identifier.endswith("_guard"):
                group, = [node for node in data["nodes"] if node["name"] == f"Occludable_{identifier}"]
                assert [data["nodes"][index] for index in group["children"]] == [segment]
                side, = [part for part in data["meshes"][segment["mesh"]]["primitives"]
                         if data["materials"][part["material"]]["name"] == "Industrial weathered concrete"]
                assert "TEXCOORD_0" in side["attributes"]
            top, = [part for part in data["meshes"][segment["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]


@pytest.mark.parametrize("map_name", [
    "city_exterior_parking_garage",
    "city_exterior_corporate_plaza",
    "city_exterior_downtown_intersection",
    "city_district_civic_center",
    "city_district_riot_square",
    "city_exterior_waterfront_docks",
    "cybercity_street_02_neon_market_alley",
    "cybercity_street_04_waterfront_docks",
    "cybercity_street_06_downtown_intersection",
    "cybercity_street_07_neon_market_alley",
    "cybercity_street_09_waterfront_docks",
])
def test_urban_parapets_have_source_textured_caps(map_name):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the experimental map on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    parapets = [node for node in data["nodes"]
                if node["name"].endswith((" roof parapet", " civic roof coping"))]
    assert parapets
    for parapet in parapets:
        primitives = data["meshes"][parapet["mesh"]]["primitives"]
        top, = [part for part in primitives
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]


@pytest.mark.parametrize(("map_name", "crop"), [
    ("cybercity_street_06_downtown_intersection", (.25, .12, .30, .18)),
    ("city_district_tech_market", (.05, .10, .11, .17)),
    ("city_exterior_corporate_plaza", (.04, .08, .10, .18)),
    ("city_exterior_parking_garage", (.20, .11, .24, .15)),
    ("city_exterior_billboard_avenue", (.29, .07, .38, .14)),
    ("cybercity_street_15_billboard_avenue", (.04, .07, .09, .15)),
])
def test_cutaway_floor_has_neutral_detail_inside_a_building_footprint(map_name, crop):
    from PIL import Image, ImageChops, ImageFilter, ImageStat

    path = catalogue_environment(map_name).with_name("floor.png")
    if not path.is_file():
        pytest.skip(f"Build {map_name} on E: first")
    with Image.open(path) as floor:
        w, h = floor.size
        concrete = floor.crop(tuple(round(value * size) for value, size in zip(crop, (w, h, w, h)))).convert("RGB")
    red, green, blue = concrete.split()
    assert ImageStat.Stat(ImageChops.difference(red, green)).extrema[0][1] <= 5
    assert ImageStat.Stat(ImageChops.difference(green, blue)).extrema[0][1] <= 5
    center = concrete.convert("L")
    detail = ImageChops.difference(center, center.filter(ImageFilter.GaussianBlur(2)))
    assert ImageStat.Stat(detail).mean[0] > .3


@pytest.mark.parametrize("map_name", [
    "city_district_civic_center", "city_exterior_corporate_plaza",
    "city_exterior_parking_garage", "cybercity_street_05_civic_plaza",
    "cybercity_street_06_downtown_intersection", "cybercity_street_09_waterfront_docks",
])
def test_urban_parapet_sides_have_non_degenerate_uvs(map_name):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the experimental map on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
        size, _ = struct.unpack("<I4s", model.read(8))
        binary = model.read(size)
    parapets = [node for node in data["nodes"]
                if node["name"].endswith((" roof parapet", " civic roof coping"))]
    assert parapets
    for node in parapets:
        primitives = data["meshes"][node["mesh"]]["primitives"]
        sides, = [part for part in primitives
                  if data["materials"][part["material"]]["name"] != "Original rooftop artwork"]
        uv = data["accessors"][sides["attributes"]["TEXCOORD_0"]]
        view = data["bufferViews"][uv["bufferView"]]
        offset = view.get("byteOffset", 0) + uv.get("byteOffset", 0)
        coords = [struct.unpack_from("<2f", binary, offset + i * view.get("byteStride", 8))
                  for i in range(uv["count"])]
        assert len(set(coords)) > 4
        assert any(0 < abs(v - 1) < .30 for _, v in coords)


@pytest.mark.parametrize(("map_name", "prefix"), [
    ("city_exterior_downtown_intersection", "Downtown barrier steel cap"),
    ("city_exterior_downtown_intersection", "Downtown barrier concrete base"),
    ("city_district_riot_square", "Riot barricade lower rail"),
    ("cybercity_street_13_flood_prone_avenue", "Flood barrier weathered steel cap"),
    ("cybercity_street_15_billboard_avenue", "north_barrier_"),
])
def test_barrier_caps_project_source_artwork(map_name, prefix):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the experimental map on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    caps = [node for node in data["nodes"] if node["name"].startswith(prefix)]
    if prefix == "north_barrier_":
        marker_nodes = [node for node in caps if " reflector" in node["name"]]
        assert len(marker_nodes) == 18
        assert all(node["translation"][1] == pytest.approx(.33) for node in marker_nodes)
        bases = [node for node in caps if node["name"].endswith(" base")]
        assert len(bases) == 3
        for base in bases:
            surface, = data["meshes"][base["mesh"]]["primitives"]
            material = data["materials"][surface["material"]]
            assert material["name"] == "Industrial weathered concrete"
            assert "baseColorTexture" in material["pbrMetallicRoughness"]
            assert "TEXCOORD_0" in surface["attributes"]
        caps = [node for node in caps if node["name"].endswith(" rim")]
    assert len(caps) >= 2
    for cap in caps:
        top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]


@pytest.mark.parametrize("street", ("11", "12"))
def test_transit_platform_trim_uses_source_artwork(street):
    path = catalogue_environment(f"cybercity_street_{street}_transit_interchange")
    if not path.is_file():
        pytest.skip("Build the transit interchange on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    trims = [node for node in data["nodes"] if node["name"].startswith("platform_")
             and node["name"].endswith(" trim")]
    assert trims
    station_roofs = [node for node in data["nodes"] if node["name"].startswith("station_")
                     and node["name"].endswith(" roof")]
    assert station_roofs
    bus_parts = [node for node in data["nodes"] if node["name"].startswith("bus_")]
    for suffix, material in ((" chassis", "Transit bus enamel"),
                             (" glazing", "Transit bus smoked glazing")):
        pieces = [node for node in bus_parts if node["name"].endswith(suffix)]
        assert pieces
        for piece in pieces:
            primitive, = data["meshes"][piece["mesh"]]["primitives"]
            assert data["materials"][primitive["material"]]["name"] == material
    for trim in trims + station_roofs:
        top, = [part for part in data["meshes"][trim["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        if trim in trims:
            identifier = trim["name"].removesuffix(" trim")
            body = next(node for node in data["nodes"] if node["name"] == identifier)
            bottom, = data["meshes"][body["mesh"]]["primitives"]
            bounds = data["accessors"][bottom["attributes"]["POSITION"]]
            crown = data["accessors"][top["attributes"]["POSITION"]]
            for axis in (0, 2):
                assert crown["min"][axis] < bounds["min"][axis]
                assert crown["max"][axis] > bounds["max"][axis]


@pytest.mark.parametrize("street", ("06", "11", "12"))
def test_transit_rear_service_hoods_use_source_artwork(street):
    path = catalogue_environment(f"cybercity_street_{street}_transit_interchange")
    if not path.is_file():
        pytest.skip("Build the transit interchange on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    hoods = [node for node in data["nodes"] if node["name"].endswith(" transit rear service hood")]
    assert hoods
    canopies = [node for node in data["nodes"] if node["name"].endswith(" transit entry canopy")]
    assert canopies
    for canopy in canopies:
        surface, = data["meshes"][canopy["mesh"]]["primitives"]
        material = data["materials"][surface["material"]]
        assert material["name"] == "Industrial weathered concrete"
        assert "baseColorTexture" in material["pbrMetallicRoughness"]
        assert "TEXCOORD_0" in surface["attributes"]
    for hood in hoods:
        top, = [part for part in data["meshes"][hood["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]


def test_holo_square_perimeter_and_planters_use_original_tops():
    path = catalogue_environment("city_district_holo_square")
    if not path.is_file():
        pytest.skip("Build Holo Square on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = [node for node in data["nodes"] if "mesh" in node
             and node["name"].startswith(("wall_", "planter_"))]
    assert len(nodes) == 14
    for node in nodes:
        if node["name"].startswith("wall_"):
            concrete, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                         if data["materials"][part["material"]]["name"] == "Civic weathered concrete"]
            assert "TEXCOORD_0" in concrete["attributes"]
        top, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]


def test_parking_garage_retains_angled_vehicle_placements():
    path = catalogue_environment("city_exterior_parking_garage")
    if not path.is_file():
        pytest.skip("Build Parking Garage on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    for identifier in ("west_stair", "center_stair", "east_stair"):
        stair = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        parts = [nodes[index]["name"] for index in stair["children"]]
        assert sum(part.startswith("Garage stair nosing") for part in parts) == 7
        assert sum(part.startswith("Garage stair cheek wall") for part in parts) == 2
        assert sum(part.startswith("Garage stair tread") for part in parts) == 7
        for index in stair["children"]:
            wall = nodes[index]
            if wall["name"].startswith("Garage stair cheek wall"):
                top, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
            elif wall["name"].startswith("Garage stair tread"):
                tread, = data["meshes"][wall["mesh"]]["primitives"]
                assert data["materials"][tread["material"]]["name"] != "Original rooftop artwork"
    roof = next(node for node in nodes if node["name"] == "Occludable_north_roof_w")
    assert any(nodes[index]["name"] == "north_roof_w surveyed roof HVAC" for index in roof["children"])
    for identifier, angle in (("car_n4", -57), ("car_w", 19), ("car_mideast", -22)):
        import math
        car = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        expected = abs(math.sin(math.radians(angle)/2))
        assert any(abs(nodes[index].get("rotation", [0, 0])[1]) == pytest.approx(expected)
                   for index in car["children"])


def test_downtown_garden_kiosk_exports_roof_planting():
    path = catalogue_environment("city_exterior_downtown_intersection")
    if not path.is_file():
        pytest.skip("Build Downtown Intersection on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    kiosk = next(node for node in nodes if node["name"] == "Occludable_southeast_kiosk")
    slab, = [nodes[index] for index in kiosk["children"]
             if nodes[index]["name"] == "Garden kiosk roof slab"]
    top, = [part for part in data["meshes"][slab["mesh"]]["primitives"]
            if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
    assert "TEXCOORD_0" in top["attributes"]
    hoods = [node for node in nodes if node["name"].endswith("_kiosk hood")]
    assert hoods
    for hood in hoods:
        top, = [part for part in data["meshes"][hood["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    parts = [nodes[index]["name"] for index in kiosk["children"]]
    assert sum(part.startswith("Garden kiosk raised planter") for part in parts) == 2
    rims = [nodes[index] for index in kiosk["children"]
            if nodes[index]["name"].startswith("Garden kiosk planter coping")]
    assert len(rims) == 8
    for rim in rims:
        top, = [part for part in data["meshes"][rim["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    assert sum(part.startswith("Garden kiosk roof planting") for part in parts) == 10
    for identifier in ("northwest_roof", "northeast_roof", "southwest_annex"):
        roof = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        assert any(nodes[index]["name"] == f"{identifier} surveyed roof HVAC"
                   for index in roof["children"])
    for identifier in ("car_north", "car_midwest", "car_southeast"):
        car = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        components = [nodes[index] for index in car["children"]]
        assert any(.05 < abs(part.get("rotation", [0, 0])[1]) < .69 for part in components)
    for side, count in (("west", 5), ("east", 3)):
        barrier = next(node for node in nodes if node["name"] == f"Occludable_{side}_barrier")
        parts = [nodes[index] for index in barrier["children"]]
        braces = [part for part in parts if part["name"].startswith("Downtown barrier steel brace")]
        assert len(braces) == count
        for brace in braces:
            top, = [part for part in data["meshes"][brace["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]


def test_corporate_plaza_tower_entrances_face_the_square():
    path = catalogue_environment("city_exterior_corporate_plaza")
    if not path.is_file():
        pytest.skip("Build Corporate Plaza on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        nodes = json.loads(model.read(size))["nodes"]
    monument = next(node for node in nodes if node["name"] == "Occludable_monument")
    parts = [nodes[index]["name"] for index in monument["children"]]
    assert sum(part.startswith("Corporate monument diamond tier") for part in parts) == 3
    assert "Corporate monument luminous crest" in parts
    for side, inward in (("west", 1), ("east", -1)):
        for position in ("north", "middle", "south"):
            label = f"{side}_tower_{position}"
            root = next(node for node in nodes if node["name"] == f"Occludable_{label}")
            parts = {nodes[index]["name"]: nodes[index] for index in root["children"]}
            surround = parts[f"{label} plaza entrance surround"]
            light = parts[f"{label} plaza entrance light"]
            assert (light["translation"][0] - surround["translation"][0])*inward > 0
            if position == "middle":
                assert sum(part.startswith(f"{label} rooftop duct section") for part in parts) == 3


@pytest.mark.parametrize("name", [
    "city_exterior_billboard_avenue",
    "cybercity_street_15_billboard_avenue",
    "cybercity_street_16_billboard_avenue",
    "cybercity_street_02_neon_market_alley",
    "cybercity_street_07_neon_market_alley",
    "cybercity_street_08_neon_market_alley",
])
def test_lateral_facade_bands_keep_building_occlusion(name):
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Run the urban Blender batch on E: first")
    with path.open("rb") as glb:
        _, _, _, size, _ = struct.unpack("<4sIII4s", glb.read(20))
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    bands = {index for index, node in enumerate(nodes) if " side facade band" in node["name"]}
    assert bands
    grouped = {index for node in nodes if node["name"].startswith("Occludable_")
               for index in node.get("children", [])}
    assert bands <= grouped
    rear_doors = {index for index, node in enumerate(nodes) if " rear service door" in node["name"]}
    assert rear_doors and rear_doors <= grouped
    if name.endswith("_neon_market_alley"):
        for module in ("entrance", "window"):
            fixtures = {index for index, node in enumerate(nodes) if f" market flank {module}" in node["name"]}
            assert fixtures and fixtures <= grouped
        pilasters = {index for index, node in enumerate(nodes) if " rear facade pilaster" in node["name"]}
        assert len(pilasters) == 2 * len(rear_doors)
        assert pilasters <= grouped
    parapets = {index for index, node in enumerate(nodes) if " roof parapet" in node["name"]}
    assert parapets and parapets <= grouped
    for index in parapets:
        primitives = data["meshes"][nodes[index]["mesh"]]["primitives"]
        assert sum(data["accessors"][part["indices"]]["count"] for part in primitives) == 96
    for root in (node for node in nodes if node["name"].startswith("Occludable_")):
        assert len(parapets.intersection(root.get("children", []))) <= 1
    fans = {index for index, node in enumerate(nodes) if " surveyed roof HVAC" in node["name"]}
    curbs = {index for index, node in enumerate(nodes) if " roof HVAC mounting curb" in node["name"]}
    expected = 2 if name == "cybercity_street_02_neon_market_alley" else 3
    assert len(fans) == len(curbs) == expected
    assert (fans | curbs) <= grouped
    by_name = {node["name"]: node for node in nodes}
    for screen in (node for node in nodes if node["name"].endswith(" billboard screen")):
        housing = by_name[screen["name"].removesuffix("screen")+"housing"]
        outward = 1 if screen["translation"][2] > housing["translation"][2] else -1

        def front(node):
            key = "max" if outward > 0 else "min"
            return max(
                outward*(node["translation"][2]+data["accessors"][part["attributes"]["POSITION"]][key][2])
                for part in data["meshes"][node["mesh"]]["primitives"]
            )

        assert front(screen) > front(housing)+.005
    if name.endswith("_billboard_avenue"):
        expected_screens = ("north_billboard_block", "north_east_block", "south_east_block")
        if name != "city_exterior_billboard_avenue":
            expected_screens = ("nw_block", "north_block", "ne_block")
        for identifier in expected_screens:
            screen = by_name[identifier+" billboard screen"]
            part, = [part for part in data["meshes"][screen["mesh"]]["primitives"]
                     if data["materials"][part["material"]]["name"] == "Original facade billboard artwork"]
            assert "TEXCOORD_0" in part["attributes"]
            assert "emissiveTexture" in data["materials"][part["material"]]

def test_billboard_benches_export_as_grouped_panels():
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/"
                "city_exterior_billboard_avenue/environment.glb")
    if not path.is_file():
        pytest.skip("Run the urban Blender batch on E: first")
    with path.open("rb") as glb:
        _, _, _, size, _ = struct.unpack("<4sIII4s", glb.read(20))
        nodes = json.loads(glb.read(size))["nodes"]
    benches = [node for node in nodes if node["name"].startswith("Occludable_")
               and any(" seat panel" in nodes[index]["name"] for index in node.get("children", []))]
    assert len(benches) == 6
    for bench in benches:
        parts = [nodes[index]["name"] for index in bench["children"]]
        assert sum(" seat panel" in part for part in parts) in (2, 3)
        assert sum(" seat panel" in part for part in parts) == sum(" back panel" in part for part in parts)

def test_billboard_planters_export_one_two_tone_foliage_mesh_per_group():
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/"
                "city_exterior_billboard_avenue/environment.glb")
    if not path.is_file():
        pytest.skip("Run the urban Blender batch on E: first")
    with path.open("rb") as glb:
        _, _, _, size, _ = struct.unpack("<4sIII4s", glb.read(20))
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    plants = [node for node in nodes if node["name"].endswith(" shrub foliage")]
    assert plants
    grouped = {child for node in nodes if node["name"].startswith("Occludable_")
               for child in node.get("children", [])}
    for plant in plants:
        assert nodes.index(plant) in grouped
        primitives = data["meshes"][plant["mesh"]]["primitives"]
        assert len({primitive["material"] for primitive in primitives}) == 2

def test_civic_kiosk_exports_controls_under_the_occlusion_group():
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/"
                "city_district_civic_center/environment.glb")
    if not path.is_file():
        pytest.skip("Run the civic Blender batch on E: first")
    with path.open("rb") as glb:
        _, _, _, size, _ = struct.unpack("<4sIII4s", glb.read(20))
        data = json.loads(glb.read(size))
        nodes = data["nodes"]
    kiosk = next(node for node in nodes if node["name"] == "Occludable_northwest_kiosk")
    parts = {nodes[index]["name"] for index in kiosk["children"]}
    assert {f"northwest_kiosk {part}" for part in ("screen", "screen bezel", "hood", "control shelf")} <= parts
    assert sum(" service vent" in part for part in parts) == 3
    survey = Path(__file__).resolve().parents[2] / "assets/maps/city_district_civic_center.wall-traces.json"
    expected = {f"Occludable_{row['id']}" for row in json.loads(survey.read_text())["walls"]}
    roots = {node["name"]: node for node in nodes if node["name"].startswith("Occludable_") and node.get("children")}
    assert roots.keys() == expected
    landmark = [nodes[index]["name"] for index in roots["Occludable_monument_planter"]["children"]]
    assert "Civic monument beacon" in landmark
    assert any(" foliage" in part for part in landmark)
    crowns = [node for node in nodes if " foliage" in node["name"] and "mesh" in node]
    assert crowns
    for crown in crowns:
        primitives = data["meshes"][crown["mesh"]]["primitives"]
        assert {data["materials"][part["material"]]["name"] for part in primitives} == {
            "Hardy street shrubs", "New shrub growth",
        }


@pytest.mark.parametrize(("name", "identifier"), [
    ("city_district_civic_center", "monument_planter"),
    ("city_district_riot_square", "statue_planter"),
    ("city_exterior_corporate_plaza", "Corporate monument inset deck"),
    ("city_exterior_corporate_plaza", "Corporate monument stone basin"),
])
def test_square_raised_surfaces_use_source_artwork(name, identifier):
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Build the experimental square on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    planters = [node for node in data["nodes"]
                if node["name"] == identifier or node["name"].endswith(" gravel")]
    assert len(planters) > 1
    for planter in planters:
        cap, = [part for part in data["meshes"][planter["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in cap["attributes"]


def test_holo_square_exports_occludable_obstacles_and_landmark():
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/billboard_avenues/"
                "city_district_holo_square/environment.glb")
    if not path.is_file():
        pytest.skip("Run the Holo Square Blender batch on E: first")
    with path.open("rb") as glb:
        _, _, _, size, _ = struct.unpack("<4sIII4s", glb.read(20))
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    roots = {node["name"]: node["children"] for node in nodes
             if node["name"].startswith("Occludable_")}
    assert len(roots) == 39
    for building in ("building_east", "building_se"):
        child_names = [nodes[index]["name"] for index in roots[f"Occludable_{building}"]]
        assert f"{building} surveyed roof HVAC" in child_names
        assert any(name.startswith(f"{building} civic facade band") for name in child_names)
        assert any(name.startswith(f"{building} facade window") for name in child_names)
    benches = [children for name, children in roots.items() if name.startswith("Occludable_bench_")]
    assert len(benches) == 14
    assert all(any(" seat panel" in nodes[index]["name"] for index in children) for children in benches)
    platform = nodes[roots["Occludable_holo_platform"][0]]
    assert any(data["materials"][part["material"]]["name"] == "Holo Square cleaned platform artwork"
               for part in data["meshes"][platform["mesh"]]["primitives"])
    parts = {nodes[index]["name"] for index in platform["children"]}
    assert {"Holo Square emitter", "Holo Square projection core",
            "Holo Square lower plinth", "Holo Square upper plinth",
            "Holo Square rear inset trim", "Holo Square rear inset light"} <= parts
    assert sum(part.startswith("Holo Square projection ring ") for part in parts) == 4
    core, = [nodes[index] for index in platform["children"]
             if nodes[index]["name"] == "Holo Square projection core"]
    lattice, = data["meshes"][core["mesh"]]["primitives"]
    assert data["accessors"][lattice["indices"]]["count"] > 84
    for corner in ("nw", "ne", "sw", "se"):
        label = f"sign_{corner}_base"
        island = nodes[roots[f"Occludable_{label}"][0]]
        parts = [nodes[index]["name"] for index in island["children"]]
        assert f"{label} display bezel" in parts
        assert sum(part.startswith(f"{label} display") and "bezel" not in part for part in parts) == 2


def test_shared_catalogue_exports_match_the_source_art_and_geometry():
    from catalogue_test_assets import GODOT

    maps = Path(__file__).resolve().parents[2] / "assets/maps"
    entries = json.loads((GODOT / "preproduction_catalog.json").read_text())
    sources = {}
    aliases = 0
    for entry in entries:
        name = entry["map"]
        model = catalogue_environment(name)
        canonical = sources.setdefault(model, name)
        if canonical == name:
            continue
        aliases += 1
        reference = maps / canonical
        variant = maps / name
        assert reference.with_suffix(".png").read_bytes() == variant.with_suffix(".png").read_bytes(), name
        for suffix, keys in ((".wall-traces.json", ("canvas_size", "walls")), (".walls.json", ("grid",))):
            left, right = (json.loads(path.with_suffix(suffix).read_text(encoding="utf-8-sig"))
                           for path in (reference, variant))
            assert all(left[key] == right[key] for key in keys), (name, suffix)
    assert aliases > 0


def test_billboard_build_reuses_the_active_catalogue_exports():
    from catalogue_test_assets import catalogue_build_maps

    assert catalogue_build_maps([
        "cybercity_street_11_civic_plaza", "cybercity_street_10_civic_plaza",
        "wasteland_city_10_scavenger_plaza", "cybercity_street_16_billboard_avenue",
        "city_exterior_billboard_avenue",
    ], "billboard_avenues") == [
        "cybercity_street_10_civic_plaza", "wasteland_city_05_scavenger_plaza",
        "cybercity_street_15_billboard_avenue", "city_exterior_billboard_avenue",
    ]


@pytest.mark.parametrize(("variant", "count"), [("05", 10), ("10", 8), ("11", 8)])
def test_civic_plaza_polygon_planters_export_foliage(variant, count):
    name = f"cybercity_street_{variant}_civic_plaza"
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Run the Civic Plaza Blender batch on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    roots = {node["name"]: node for node in nodes if node.get("children")}
    trace_path = Path(__file__).resolve().parents[2] / "assets/maps" / f"{name}.wall-traces.json"
    traces = json.loads(trace_path.read_text())["walls"]
    assert {f"Occludable_{trace['id']}" for trace in traces} <= roots.keys()
    monuments = {"west_monument", "east_monument"} if variant == "05" else {"center_monument"}
    for identifier in monuments:
        parts = [nodes[index]["name"] for index in roots[f"Occludable_{identifier}"]["children"]]
        for label in ("outer octagon", "raised dais", "luminous core", "top cap"):
            assert f"{identifier} {label}" in parts
    polygons = [trace["id"] for trace in traces if "polygon" in trace]
    assert len(polygons) == count
    planters = [node for node in nodes if node["name"] in polygons
                or node["name"].endswith(" gravel")]
    assert len(planters) > count
    for planter in planters:
        cap, = [part for part in data["meshes"][planter["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in cap["attributes"]
    for identifier in polygons:
        plants = [nodes[index] for index in roots[f"Occludable_{identifier}"]["children"]
                  if " foliage" in nodes[index]["name"]]
        assert plants, identifier
        for plant in plants:
            parts = data["meshes"][plant["mesh"]]["primitives"]
            assert {data["materials"][part["material"]]["name"] for part in parts} == {
                "Hardy street shrubs", "New shrub growth",
            }


@pytest.mark.parametrize(("name", "folder", "fixture", "part"), [
    ("city_district_riot_square", "billboard_avenues", "bench_nw", "bench_nw seat support"),
    ("city_interior_safehouse", "interiors", "bath_showers", "Shower head"),
])
def test_riot_square_and_safehouse_export_surveyed_fixtures(name, folder, fixture, part):
    path = Path("E:/CyberCity2085-3d-lab/generated/phase2") / folder / name / "environment.glb"
    if not path.is_file():
        pytest.skip(f"Build {name} on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        nodes = json.loads(glb.read(size))["nodes"]
    groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
    trace_path = Path(__file__).resolve().parents[2] / "assets/maps" / f"{name}.wall-traces.json"
    traces = json.loads(trace_path.read_text())["walls"]
    expected = {f"Occludable_{row['id']}" for row in traces if not row["id"].startswith("outside_")}
    assert expected <= groups.keys()
    assert any(nodes[index]["name"].startswith(part) for index in groups[f"Occludable_{fixture}"])


def test_riot_square_seat_surfaces_project_the_original_artwork():
    path = catalogue_environment("city_district_riot_square")
    if not path.is_file():
        pytest.skip("Build Riot Square on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    seats = [node for node in data["nodes"] if node["name"] in {"bench_nw", "bench_se"}
             or " seat panel" in node["name"]]
    assert len(seats) >= 10
    for seat in seats:
        parts = data["meshes"][seat["mesh"]]["primitives"]
        tops = [part for part in parts if data["materials"][part["material"]]["name"]
                == "Original rooftop artwork"]
        assert len(tops) == 1 and "TEXCOORD_0" in tops[0]["attributes"]


@pytest.mark.parametrize("variant", ["08", "09"])
def test_freeway_rails_follow_survey_segments(variant):
    name = f"cybercity_street_{variant}_elevated_freeway"
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Build the freeway on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    copings = [node for node in nodes if node["name"].startswith("Freeway lower retaining coping")]
    walls = [node for node in nodes if node["name"].startswith("Freeway lower retaining wall")]
    assert len(copings) == len(walls) == 2
    concrete = next(material for material in data["materials"]
                    if material["name"] == "Industrial weathered concrete")
    assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
    assert "normalTexture" in concrete
    shafts = [node for node in nodes if node["name"].startswith("Freeway pier shaft")]
    assert len(shafts) == 16
    for shaft in shafts:
        assert all(data["materials"][part["material"]] == concrete
                   for part in data["meshes"][shaft["mesh"]]["primitives"])
    coping_centers = []
    for coping in copings:
        top, = [part for part in data["meshes"][coping["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        bounds = data["accessors"][top["attributes"]["POSITION"]]
        coping_centers.append((bounds["min"][2] + bounds["max"][2]) / 2)
    assert sorted(coping_centers) == pytest.approx(sorted(wall["translation"][2] for wall in walls))
    pier_caps = [node for node in nodes if node["name"].startswith("pillar_")
                 and node["name"].endswith(" trim")]
    assert pier_caps
    for cap in pier_caps:
        top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    slab = next(node for node in nodes if node["name"] == "Freeway structural slab")
    primitive, = data["meshes"][slab["mesh"]]["primitives"]
    bounds = data["accessors"][primitive["attributes"]["POSITION"]]
    assert bounds["max"][1] + slab["translation"][1] < -.045
    roots = {node["name"]: node["children"] for node in nodes if node.get("children")}
    maps = Path(__file__).resolve().parents[2] / "assets/maps"
    survey = json.loads((maps / f"{name}.wall-traces.json").read_text())
    gw, gh = json.loads((maps / f"{name}.walls.json").read_text())["grid"]
    cw, ch = survey["canvas_size"]
    for trace in survey["walls"]:
        if "points" not in trace:
            continue
        identifier = trace["id"]
        parts = [nodes[index] for index in roots[f"Occludable_{identifier}"]]
        beam, = [node for node in parts if " steel beam" in node["name"]]
        points = list(trace["points"])
        if identifier in {"ramp_outer_w", "ramp_outer_e"}:
            west = identifier.endswith("_w")
            end = -1 if west else 0
            boundary = "highway_south_rail" if west else "highway_north_rail"
            row = next(row for row in survey["walls"] if row["id"] == boundary)
            points[end] = (points[end][0], row["points"][0][1])
        posts = [node for node in parts if " post" in node["name"]]
        assert len(posts) >= len(points)
        if identifier in {"ramp_outer_w", "ramp_outer_e"}:
            x, y = points[end]
            expected = (x*gw/cw-gw/2, .276, y*gh/ch-gh/2)
            assert any(post["translation"] == pytest.approx(expected) for post in posts)
        for post in posts:
            top, = [part for part in data["meshes"][post["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
        top, = [part for part in data["meshes"][beam["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        assert data["accessors"][top["indices"]]["count"] == 6*(len(points)-1)
        crown = data["accessors"][top["attributes"]["POSITION"]]
        assert crown["min"][1] == crown["max"][1] == pytest.approx(.607)
        for x, y in points:
            assert crown["min"][0]-.0001 <= x*gw/cw-gw/2 <= crown["max"][0]+.0001
            assert crown["min"][2]-.0001 <= y*gh/ch-gh/2 <= crown["max"][2]+.0001


    for label, elevation in (("Freeway main deck", -.025),
                             ("North under-deck strip", -1.78), ("South under-deck strip", -1.78)):
        node = next(node for node in nodes if node["name"] == label)
        position = data["meshes"][node["mesh"]]["primitives"][0]["attributes"]["POSITION"]
        bounds = data["accessors"][position]
        assert (bounds["min"][1], bounds["max"][1]) == pytest.approx((elevation, elevation))
        if "under-deck" in label:
            tactical = json.loads((maps / f"{name}.walls.json").read_text())
            rail_ids = {"highway_north_rail", "highway_south_rail"}
            blocked = {tuple(cell) for wall in tactical["walls"] if wall["id"] in rail_ids
                       for cell in wall["cells"]}
            for row in range(gh):
                if bounds["min"][2] < row+.5-gh/2 < bounds["max"][2]:
                    assert all((column,row) in blocked for column in range(gw))
    assert sum(node["name"].startswith("Freeway pier shaft") for node in nodes) == 16
    assert sum(node["name"].startswith("Freeway transverse pier cap") for node in nodes) == 8
    rail_rows = {trace["id"]: trace["points"][0][1] for trace in survey["walls"] if "points" in trace}
    for side, rail, bound in (("West", "highway_south_rail", "min"),
                              ("East", "highway_north_rail", "max")):
        node = next(node for node in nodes if node["name"] == f"{side} feeder ramp deck")
        primitives = data["meshes"][node["mesh"]]["primitives"]
        assert len(primitives) == 2
        positions = [data["accessors"][part["attributes"]["POSITION"]] for part in primitives]
        assert min(pos["min"][1] for pos in positions) == pytest.approx(-.42)
        assert max(pos["max"][1] for pos in positions) == pytest.approx(-.012)
        for pos in positions:
            assert pos[bound][2] == pytest.approx(rail_rows[rail]*gh/ch-gh/2)


@pytest.mark.parametrize(("name", "identifier"), [
    ("city_district_riot_square", "west_north_building"),
    ("city_district_civic_center", "west_outside_building"),
    ("cybercity_street_05_civic_plaza", "northwest_building"),
    ("cybercity_street_10_civic_plaza", "nw_block"),
    ("cybercity_street_11_civic_plaza", "nw_block"),
])
def test_civic_facades_export_textured_walls_and_roofs(name, identifier):
    path = catalogue_environment(name)
    if not path.is_file():
        pytest.skip("Build the civic map on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    root = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
    parts = [nodes[index] for index in root["children"]]
    shell = next(node for node in parts if node["name"] == identifier)
    primitives = data["meshes"][shell["mesh"]]["primitives"]
    textured = {data["materials"][part["material"]]["name"] for part in primitives
                if "TEXCOORD_0" in part["attributes"]
                and "baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]}
    assert {"Civic weathered concrete", "Original rooftop artwork"} <= textured
    concrete = next(material for material in data["materials"]
                    if material["name"] == "Civic weathered concrete")
    assert "normalTexture" in concrete
    coping, = [part for part in parts if " civic roof coping" in part["name"]]
    primitives = data["meshes"][coping["mesh"]]["primitives"]
    assert sum(data["accessors"][part["indices"]]["count"] for part in primitives) >= 96
    if name == "city_district_riot_square":
        assert any(" civic facade band" in part["name"] for part in parts)
        assert any(" plaza-facing facade light" in part["name"] for part in parts)
        for side in ("west", "east"):
            barrier = next(node for node in nodes if node["name"] == f"Occludable_barricade_{side}")
            parts = [nodes[index] for index in barrier["children"]]
            uprights = [part for part in parts if part["name"].startswith("Riot barricade upright")]
            assert len(uprights) == 5
            rail, = [part for part in parts if part["name"].startswith("Riot barricade upper rail")]
            def max_height(node):
                return node["translation"][1] + max(
                    data["accessors"][part["attributes"]["POSITION"]]["max"][1]
                    for part in data["meshes"][node["mesh"]]["primitives"]
                )
            assert all(max_height(post) < max_height(rail) - .02 for post in uprights)
            for label in ("Riot barricade footing", "Riot barricade upper rail"):
                part, = [part for part in parts if part["name"].startswith(label)]
                primitives = data["meshes"][part["mesh"]]["primitives"]
                top, = [primitive for primitive in primitives
                        if data["materials"][primitive["material"]]["name"] == "Original rooftop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
        southeast = next(node for node in nodes if node["name"] == "Occludable_east_south_building")
        assert any(nodes[index]["name"] == "east_south_building surveyed roof HVAC"
                   for index in southeast["children"])
        monument = next(node for node in nodes if node["name"] == "Occludable_statue_planter")
        monument_parts = {nodes[index]["name"] for index in monument["children"]}
        assert {"Monument lower octagon", "Monument upper plinth",
                "Monument tapered bronze sculpture", "Monument bronze crest"} <= monument_parts
def test_industrial_side_pilasters_follow_independent_building_cutaways():
    path = catalogue_environment("cybercity_street_12_industrial_district")
    if not path.is_file():
        pytest.skip("Build the industrial district on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        gltf = json.loads(model.read(size))
    nodes = gltf["nodes"]
    concrete = next(material for material in gltf["materials"]
                    if material["name"] == "Industrial weathered concrete")
    assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
    assert "normalTexture" in concrete
    for side in ("w", "e"):
        label = f"central_{side}_machine"
        root = next(node for node in nodes if node["name"] == f"Occludable_{label}")
        parts = [nodes[index] for index in root["children"]]
        names = {part["name"] for part in parts}
        assert {f"{label} skid", f"{label} service panel", f"{label} service indicator"} <= names
        assert sum(name.startswith(f"{label} skid edge") for name in names) == 2
        if side == "e":
            assert "East cooling manifold" in names
        assert sum("mesh" in part for part in parts) >= 3
    clad = 0
    rear_clad = 0
    for node in nodes:
        parts = [nodes[index]["name"] for index in node.get("children", [])]
        if any(" industrial side pilaster" in part for part in parts):
            assert node["name"].startswith("Occludable_")
            assert sum(" industrial side pilaster" in part for part in parts) == 6
            assert sum(" industrial rear door panel" in part for part in parts) == 1
            assert sum(" industrial rear door lamp" in part for part in parts) == 1
            assert sum(" industrial side vent" in part for part in parts) == 2
            if any(" industrial rear cladding insert" in part for part in parts):
                assert sum(" industrial rear cladding insert" in part for part in parts) == 2
                assert sum(" industrial rear service stripe" in part for part in parts) == 2
                rear_clad += 1
            clad += 1
    assert clad >= 2
    assert rear_clad >= 2


@pytest.mark.parametrize(("factory", "count"), [
    ("nw_factory", 3), ("sw_factory", 2), ("east_middle", 2), ("west_middle", 2),
])
def test_industrial_surveyed_hvac_stays_with_its_building(factory, count):
    path = catalogue_environment("cybercity_street_12_industrial_district")
    if not path.is_file():
        pytest.skip("Build the industrial district on E: first")
    with path.open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        nodes = json.loads(model.read(size))["nodes"]
    building = next(node for node in nodes if node["name"] == f"Occludable_{factory}")
    parts = [nodes[index]["name"] for index in building["children"]]
    assert sum(part.startswith(f"{factory} surveyed roof HVAC") for part in parts) == count
    assert sum(part.startswith(f"{factory} roof HVAC mounting curb") for part in parts) == count

@pytest.mark.parametrize(("map_name", "prefix", "count"), [
    ("city_exterior_rooftop_access", "Rooftop retaining wall coping", 1),
    ("cybercity_street_14_bridge_access", "bridge fascia coping", 2),
    ("cybercity_street_15_bridge_access", "bridge fascia coping", 2),
])
def test_retaining_coping_exports_complete_cross_section(map_name, prefix, count):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the map on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
        _, chunk = struct.unpack("<I4s", glb.read(8))
        assert chunk == b"BIN\x00"
        binary_start = glb.tell()
    if map_name.endswith("_bridge_access"):
        concrete = next(material for material in data["materials"]
                        if material["name"] == "Industrial weathered concrete")
        assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
        assert "normalTexture" in concrete
    copings = [node for node in data["nodes"] if prefix in node["name"]]
    assert len(copings) == count
    for coping in copings:
        primitives = data["meshes"][coping["mesh"]]["primitives"]
        top, = [part for part in primitives
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        sides, = [part for part in primitives if part is not top]
        if map_name.endswith("_bridge_access"):
            assert data["materials"][sides["material"]]["name"] == "Bridge weathered concrete"
            uv = data["accessors"][sides["attributes"]["TEXCOORD_0"]]
            view = data["bufferViews"][uv["bufferView"]]
            with path.open("rb") as glb:
                glb.seek(binary_start + view.get("byteOffset", 0) + uv.get("byteOffset", 0))
                coords = list(struct.iter_unpack("<ff", glb.read(8 * uv["count"])))
            assert len({u for u, _ in coords}) > 1
            assert len({v for _, v in coords}) > 1
        # Every top segment has an inner side, outer side and underside.
        assert data["accessors"][sides["indices"]]["count"] >= 3 * data["accessors"][top["indices"]]["count"]
