import json
import math
import struct

import pytest
from shapely import union_all
from shapely.geometry import LineString, Point, Polygon

from catalogue_test_assets import catalogue_environment
from rooftop_terrain import FLOODED_AVENUES, MAPS, ROOFTOPS, WATERFRONTS, terrain


@pytest.mark.parametrize("map_name", sorted(ROOFTOPS | WATERFRONTS))
def test_rooftop_deck_has_no_faces_across_surveyed_voids(map_name):
    survey = json.loads((MAPS / f"{map_name}.wall-traces.json").read_text())
    geometry = terrain(survey)
    deck = union_all([Polygon(triangle) for triangle in geometry["deck"]])
    street = union_all([Polygon(triangle) for triangle in geometry["street"]])
    expected = union_all([Polygon(row["polygon"]) for row in survey["walls"]
                          if row.get("kind") == "water"])
    assert street.symmetric_difference(expected).area < 1e-7
    assert deck.intersection(street).area < 1e-7
    width, height = survey["canvas_size"]
    assert deck.area + street.area == pytest.approx(width * height)
    walls = union_all([LineString(edge) for edge in geometry["edges"]])
    assert walls.length == pytest.approx(deck.boundary.intersection(street.boundary).length)
    for (ax, ay), (bx, by) in geometry["edges"]:
        dx, dy = bx-ax, by-ay
        length = math.hypot(dx, dy)
        assert street.contains(Point((ax+bx)/2-.001*dy/length, (ay+by)/2+.001*dx/length))


@pytest.mark.parametrize("map_name", sorted(ROOFTOPS | WATERFRONTS | FLOODED_AVENUES))
def test_native_export_preserves_terrain_levels(map_name):
    path = catalogue_environment(map_name)
    if not path.is_file():
        pytest.skip("Build the rooftop environments on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = {node["name"]: node for node in data["nodes"]}
    if map_name in WATERFRONTS:
        deck, lower, boundary = "Waterfront quay deck", "Waterfront basin surface", "Waterfront quay retaining walls"
        depth = -1.35
        assert any(name.startswith("Quay rubber fender") for name in nodes)
        coping, = [node for name, node in nodes.items() if name.startswith("Quay steel coping")]
        top, = [part for part in data["meshes"][coping["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        assert sum(name.startswith("Quay steel mooring bollard") for name in nodes) == sum(
            name.startswith("Quay rubber fender") for name in nodes
        )
    elif map_name in FLOODED_AVENUES:
        concrete = next(material for material in data["materials"]
                        if material["name"] == "Industrial weathered concrete")
        assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
        assert "normalTexture" in concrete
        for car in ("car_mid", "car_e", "car_s", "car_nw"):
            parts = [data["nodes"][index] for index in nodes[f"Occludable_{car}"]["children"]]
            assert any(.10 < abs(part.get("rotation", [0, 0])[1]) < .65 for part in parts)
        for identifier in ("barrier_nw", "barrier_nw2", "barrier_sw", "barrier_sw2", "barrier_e", "barrier_ne"):
            parts = [data["nodes"][index]["name"] for index in nodes[f"Occludable_{identifier}"]["children"]]
            sections = sum(part.startswith("Flood barrier concrete section") for part in parts)
            assert sections in (2, 3)
            assert sum(part.startswith("Flood barrier amber reflector") for part in parts) == 2*sections
            for index in nodes[f"Occludable_{identifier}"]["children"]:
                part = data["nodes"][index]
                if part["name"].startswith(("Flood barrier concrete section", "Flood barrier weathered steel cap")):
                    top, = [primitive for primitive in data["meshes"][part["mesh"]]["primitives"]
                            if data["materials"][primitive["material"]]["name"] == "Original rooftop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
                    if part["name"].startswith("Flood barrier concrete section"):
                        sides, = [primitive for primitive in data["meshes"][part["mesh"]]["primitives"]
                                  if data["materials"][primitive["material"]] == concrete]
                        assert "TEXCOORD_0" in sides["attributes"]
        for building in ("nw_block", "se_block"):
            root = nodes[f"Occludable_{building}"]
            assert any(data["nodes"][index]["name"] == f"{building} surveyed roof HVAC"
                       for index in root["children"])
        deck, lower, boundary = "Flooded avenue sidewalk", "Flooded avenue water surface", "Flooded avenue curb edges"
        depth = -.075

        coping = nodes["Flooded avenue curb coping"]
        top, = [part for part in data["meshes"][coping["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        bounds = data["accessors"][top["attributes"]["POSITION"]]
        assert bounds["max"][1] == pytest.approx(-.014)
        assert not any(name.startswith("Quay rubber fender") for name in nodes)
        assert not any(name.startswith("Quay steel coping") for name in nodes)
    else:
        deck, lower, boundary = "Rooftop deck", "Rooftop street", "Rooftop canyon retaining walls"
        depth = -3.6
        wall, = data["meshes"][nodes[boundary]["mesh"]]["primitives"]
        concrete = data["materials"][wall["material"]]
        assert concrete["name"] == "Industrial weathered concrete"
        assert "baseColorTexture" in concrete["pbrMetallicRoughness"]
        assert "normalTexture" in concrete
        coping = nodes["Rooftop retaining wall coping"]
        housings = [nodes[f"{name.removeprefix('Occludable_')} housing"] for name in nodes
                    if name.startswith("Occludable_") and name.endswith(
                        ("_lift", "_plant", "_box", "_boxes", "_dish", "_antenna"))]
        assert housings
        for housing in housings:
            finishes = {data["materials"][part["material"]]["name"]: part["attributes"]
                        for part in data["meshes"][housing["mesh"]]["primitives"]}
            assert "TEXCOORD_0" in finishes["Original rooftop artwork"]
            assert "TEXCOORD_0" in finishes["Industrial weathered concrete"]
        parts = data["meshes"][coping["mesh"]]["primitives"]
        bounds = [data["accessors"][part["attributes"]["POSITION"]] for part in parts]
        assert min(bound["min"][1] for bound in bounds) == pytest.approx(-.037)
        assert max(bound["max"][1] for bound in bounds) == pytest.approx(.041)
        top, = [part for part in parts if data["materials"][part["material"]]["name"]
                == "Original rooftop artwork"]
        assert "TEXCOORD_0" in top["attributes"]
    if map_name in ROOFTOPS:
        facade = nodes["Canyon facade details"]
        details = [data["nodes"][index] for index in facade["children"]]
        columns = [node for node in details if node["name"].startswith("Canyon structural column")]
        plates = [node for node in details if node["name"].startswith("Canyon column tie plate")]
        assert columns and len(plates) == 3 * len(columns)
        for node in columns + plates:
            height = node["translation"][1]
            primitives = data["meshes"][node["mesh"]]["primitives"]
            positions = [data["accessors"][part["attributes"]["POSITION"]] for part in primitives]
            assert min(accessor["min"][1] for accessor in positions) + height > -3.6
            assert max(accessor["max"][1] for accessor in positions) + height < -.025
    for name, low, high in ((deck,-.025,-.025), (lower,depth,depth), (boundary,depth,-.025)):
        primitives = data["meshes"][nodes[name]["mesh"]]["primitives"]
        positions = [data["accessors"][part["attributes"]["POSITION"]] for part in primitives]
        assert min(accessor["min"][1] for accessor in positions) == pytest.approx(low)
        assert max(accessor["max"][1] for accessor in positions) == pytest.approx(high)
    survey = json.loads((MAPS / f"{map_name}.wall-traces.json").read_text())
    for trace in survey["walls"]:
        identifier = trace["id"]
        if "points" in trace and map_name in ROOFTOPS:
            parts = [data["nodes"][index]["name"] for index in nodes[f"Occludable_{identifier}"]["children"]]
            assert parts.count(f"{identifier} parapet body") == 1
            assert parts.count(f"{identifier} coping") == 1
        if trace.get("kind") == "water":
            assert f"Occludable_{identifier}" not in nodes
