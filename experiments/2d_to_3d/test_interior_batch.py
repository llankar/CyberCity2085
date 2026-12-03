from pathlib import Path

import pytest

from catalogue_test_assets import catalogue_environment, has_mesh
from interior_batch import AGED_CONCRETE_INTERIORS, INTERIORS, fixtures


def test_interior_build_resolves_shared_catalogue_exports():
    from catalogue_test_assets import catalogue_build_maps

    assert catalogue_build_maps([
        "wasteland_inner_07_collapsed_tunnel",
        "wasteland_inner_02_collapsed_tunnel",
        "wasteland_inner_08_ruined_clinic",
        "city_interior_blacksite_lab",
    ], "interiors") == [
        "wasteland_inner_02_collapsed_tunnel",
        "wasteland_inner_03_ruined_clinic",
        "city_interior_blacksite_lab",
    ]


def test_standalone_interiors_export_service_wall_caps():
    import json
    import struct

    for map_name in ("city_industrial_warehouse_floor", "city_industrial_power_substation"):
        with catalogue_environment(map_name).open("rb") as model:
            size = struct.unpack("<4sIII4s", model.read(20))[3]
            data = json.loads(model.read(size))
        modules = [node for node in data["nodes"]
                   if " model" in node["name"] and "wall" in node["name"] and "mesh" in node]
        assert modules, map_name
        for module in modules:
            crown, = [part for part in data["meshes"][module["mesh"]]["primitives"]
                      if data["materials"][part["material"]]["name"]
                      == "Original interior service wall artwork"]
            assert "TEXCOORD_0" in crown["attributes"]
            material = data["materials"][crown["material"]]
            assert "baseColorTexture" in material["pbrMetallicRoughness"], (map_name, module["name"])


def test_shared_interior_service_wall_caps():
    import json
    import struct

    from interior_batch import OUTPUT

    checked = 0
    for map_name in INTERIORS:
        path = catalogue_environment(map_name)
        if path.parent != OUTPUT / map_name:
            continue
        walls = [name for name, kind in fixtures(map_name)[1].items() if kind == "wall"]
        if not walls:
            continue
        with path.open("rb") as model:
            size = struct.unpack("<4sIII4s", model.read(20))[3]
            data = json.loads(model.read(size))
        nodes = {node["name"]: node for node in data["nodes"]}
        for name in walls:
            root = nodes[f"Occludable_{name}"]
            modules = [data["nodes"][index] for index in root["children"]
                       if data["nodes"][index]["name"].startswith(f"Occludable_{name} model")]
            assert modules, (map_name, name)
            for module in modules:
                parts = data["meshes"][module["mesh"]]["primitives"]
                caps = [part for part in parts if data["materials"][part["material"]]["name"]
                        .startswith("Original ")]
                assert caps and all("TEXCOORD_0" in cap["attributes"] for cap in caps), (map_name, name)
                for cap in caps:
                    material = data["materials"][cap["material"]]
                    assert "baseColorTexture" in material["pbrMetallicRoughness"], (map_name, module["name"])
        checked += 1
    assert checked


def test_modular_perimeter_wall_coping_has_a_textured_clearance():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    library = OUTPUT.parents[2] / "environment-library/assets"
    for variant in ("factory", "metro"):
        path = library / f"service_wall269_{variant}/model.glb"
        if not path.is_file():
            pytest.skip(f"Build the {variant} wall module on E: first")
        with path.open("rb") as model:
            size = struct.unpack("<4sIII4s", model.read(20))[3]
            data = json.loads(model.read(size))
        surfaces = [
            (data["accessors"][part["attributes"]["POSITION"]]["max"][1], part)
            for node in data["nodes"] if "mesh" in node
            for part in data["meshes"][node["mesh"]]["primitives"]
        ]
        surfaces.sort(key=lambda surface: surface[0], reverse=True)
        height, coping = surfaces[0]
        assert height > surfaces[1][0] + .01
        assert "TEXCOORD_0" in coping["attributes"]
        material = data["materials"][coping["material"]]
        assert "baseColorTexture" in material["pbrMetallicRoughness"]


def test_all_selected_interior_obstacles_have_exported_geometry():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    if not OUTPUT.is_dir():
        pytest.skip("Local experimental interior exports are unavailable")

    for name in INTERIORS:
        with catalogue_environment(name).open("rb") as model:
            size = struct.unpack("<4sIII4s", model.read(20))[3]
            nodes = json.loads(model.read(size))["nodes"]
        geometry = {
            node["name"].removeprefix("Occludable_").removeprefix("Floor_")
            for index, node in enumerate(nodes) if has_mesh(index, nodes)
        }
        _, selected = fixtures(name)
        assert set(selected) <= geometry, (name, sorted(set(selected) - geometry))


def test_wasteland_concrete_exports_with_a_normal_texture():
    import json
    import struct

    import pytest

    models = {catalogue_environment(name) for name in INTERIORS if name.endswith(AGED_CONCRETE_INTERIORS)}
    if not any(model.is_file() for model in models):
        pytest.skip("Local Wasteland exports are unavailable")
    for model in models:
        with model.open("rb") as stream:
            _, _, _, length, _ = struct.unpack("<4sIII4s", stream.read(20))
            document = json.loads(stream.read(length))
        material = next(item for item in document["materials"] if item["name"] == "Wasteland aged concrete")
        assert "normalTexture" in material, model
        assert "baseColorTexture" in material["pbrMetallicRoughness"], model
        if not model.parent.name.endswith("_collapsed_tunnel"):
            _, selected = fixtures(model.parent.name)
            groups = {node["name"]: node for node in document["nodes"]}
            for identifier, kind in selected.items():
                if kind != "partition":
                    continue
                group = groups[f"Occludable_{identifier}"]
                partition = next(document["nodes"][index] for index in group["children"]
                                 if document["nodes"][index]["name"] == identifier)
                finish = {document["materials"][part["material"]]["name"]
                          for part in document["meshes"][partition["mesh"]]["primitives"]}
                assert finish == {"Wasteland aged concrete", "Original Wasteland wall top artwork"}, identifier


def test_underground_market_stalls_export_as_independent_meshes():
    import json
    import struct

    import pytest

    name = "wasteland_inner_09_underground_market"
    model = catalogue_environment(name)
    if not model.is_file():
        pytest.skip("Local Underground Market export is unavailable")
    with model.open("rb") as stream:
        magic, _, _, length, chunk = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, chunk) == (b"glTF", b"JSON")
        data = json.loads(stream.read(length))
    nodes = data["nodes"]
    groups = {node["name"]: node for node in nodes}
    _, selected = fixtures(name)
    stalls = [identifier for identifier, kind in selected.items() if kind == "stall"]
    assert stalls
    for identifier in stalls:
        child, = groups[f"Occludable_{identifier}"]["children"]
        assert nodes[child]["name"].startswith("Salvage market stall")
        assert "mesh" in nodes[child]
        materials = {data["materials"][part["material"]]["name"]
                     for part in data["meshes"][nodes[child]["mesh"]]["primitives"]}
        assert {"Interior service steel", "Partition cap"} <= materials, identifier
        assert ("Original underground market worktop artwork" in materials) == (
            identifier in {"stall_center_e", "stall_sc", "south_stall_mid", "south_stall_far"}
        ), identifier


def test_interior_batch_limits_replacements_to_modelled_footprints():
    for name in INTERIORS:
        survey, selected = fixtures(name)
        assert {"wall", "partition"} & set(selected.values())
        assert set(selected) <= {row["id"] for row in survey["walls"]}
        assert not any(identifier.startswith("outside_") for identifier in selected)

    _, clinic = fixtures("cybercity_inner_04_medical_clinic")
    _, lab = fixtures("cybercity_inner_06_blacksite_lab")
    _, warehouse = fixtures("cybercity_inner_13_warehouse_floor")
    assert clinic["east_bed1"] == "bed"
    assert lab["west_pods"] == "pod"
    assert warehouse["shelf_mid"] == "rack"
    assert lab["west_partition_n"] == "partition"
    _, lobby = fixtures("cybercity_inner_07_corporate_lobby")
    assert lobby["gate_1"] == "gate"
    assert lobby["sofa_ne"] == "sofa"
    assert lobby["planter_nw"] == "planter"
    _, vault = fixtures("city_industrial_data_vault")
    assert vault["west_server_rack"] == "cabinet"
    assert vault["vault_core"] == "data_core"
    _, tunnel = fixtures("city_industrial_service_tunnel")
    assert tunnel["ne_room_pipe_elbow"] == "pipe"
    assert tunnel["nw_room_floor_grate"] == "floor_grate"
    _, metro = fixtures("city_transit_metro_interchange")
    assert metro["east_top_tracks"] == "track"
    assert metro["north_stairs_w"] == "stair"

@pytest.mark.parametrize("active", [False, True], ids=["source", "active-catalogue"])
def test_train_tunnel_exports_edge_to_edge_rails_and_two_sleeper_beds(active):
    import json
    import struct

    lab = Path("E:/CyberCity2085-3d-lab")
    map_id = "city_transit_train_tunnel"
    if active:
        catalogue = lab / "current-catalogue"
        index = catalogue / "maps_3d.json"
        if not index.is_file():
            pytest.skip("The native catalogue is unavailable on E:")
        path = catalogue / json.loads(index.read_text(encoding="utf-8-sig"))[map_id]
    else:
        path = lab / "generated/phase2/interiors" / map_id / "environment.glb"
        if not path.is_file():
            pytest.skip("Build the experimental Train Tunnel on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
    assert_level_service_wall_caps(
        data, ("north_wall", "south_wall", "west_n_wall", "west_s_wall", "east_n_wall", "east_s_wall"),
        "Original industrial wall top artwork",
    )
    survey, _ = fixtures("city_transit_train_tunnel")
    grid_path = Path(__file__).resolve().parents[2] / "assets/maps/city_transit_train_tunnel.walls.json"
    grid_depth = json.loads(grid_path.read_text())["grid"][1]
    canvas_height = survey["canvas_size"][1]
    nodes = data["nodes"]
    for side in ("west", "east"):
        for end, original_edge, extreme in (("n", 3, max), ("s", 1, min)):
            wall_id = f"{side}_{end}_wall"
            rect = next(row["rect"] for row in survey["walls"] if row["id"] == wall_id)
            group = next(node for node in nodes if node["name"] == f"Occludable_{wall_id}")
            depths = []
            for index in group["children"]:
                node = nodes[index]
                for part in data["meshes"][node["mesh"]]["primitives"]:
                    position = data["accessors"][part["attributes"]["POSITION"]]
                    depths.extend(node["translation"][2] - node["scale"][0] * position[bound][0]
                                  for bound in ("min", "max"))
            assert extreme(depths) == pytest.approx(
                (rect[original_edge] / canvas_height - .5) * grid_depth, abs=1e-4
            )
    rails = [node for node in data["nodes"] if node["name"].startswith("Running rail ")]
    beds = [node for node in data["nodes"] if node["name"].endswith(" sleeper bed")]
    assert len(rails) == 4
    assert len(beds) == 2
    signals = [node for node in data["nodes"] if node["name"].startswith("Trackside signal cabinet")]
    assert len(signals) == 5
    assert all("mesh" in signal for signal in signals)
    nodes = data["nodes"]
    for identifier in ("north_utility_w", "south_utility_e"):
        group = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        room, = [nodes[index] for index in group["children"]
                 if nodes[index]["name"].startswith("Open rail service room")]
        top, = [part for part in data["meshes"][room["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original industrial wall top artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        facade, = [part for part in data["meshes"][room["mesh"]]["primitives"]
                   if data["materials"][part["material"]]["name"] == "Wall269 worn steel PBR"]
        assert "TEXCOORD_0" in facade["attributes"]
        assert "baseColorTexture" in data["materials"][facade["material"]]["pbrMetallicRoughness"]
    decks = [node for node in data["nodes"] if node["name"].startswith("Maintenance crossing ")
             and node["name"].endswith(" deck")]
    assert len(decks) == 2
    for deck in decks:
        mesh = data["meshes"][deck["mesh"]]
        top, = [part for part in mesh["primitives"] if data["materials"][part["material"]]["name"]
                == "Original industrial wall top artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        assert min(data["accessors"][p["attributes"]["POSITION"]]["max"][1]
                   + deck["translation"][1] for p in mesh["primitives"]) > .107
    for rail in rails:
        mesh = data["meshes"][rail["mesh"]]
        positions = [data["accessors"][p["attributes"]["POSITION"]] for p in mesh["primitives"]]
        assert min(p["min"][0] for p in positions) <= -19.99
        assert max(p["max"][0] for p in positions) >= 19.99

def test_research_lab_partition_crowns_separate_at_intersections():
    import json
    from pathlib import Path
    import struct

    import pytest

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/lab291/environment.glb")
    if not path.is_file():
        pytest.skip("Build the experimental Research Lab on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
    nodes = {node["name"]: node for node in data["nodes"]}
    for name, expected in (
        ("west_room_midpartition0", 2.109),
        ("west_room_midpartition1", 2.118),
        ("west_room_midpartition2", 2.1135),
        ("north_partitionpartition0", 2.118),
        ("north_partitionpartition1", 2.109),
    ):
        node = nodes[name]
        crown, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                  if data["materials"][part["material"]]["name"] == "Original research lab wall top artwork"]
        assert "TEXCOORD_0" in crown["attributes"]
        height = data["accessors"][crown["attributes"]["POSITION"]]["max"][1] + node["translation"][1]
        assert height == pytest.approx(expected, abs=1e-4)


def test_subway_platform_wall_crowns_stop_at_both_track_exits():
    import os
    import json
    from pathlib import Path
    import struct

    import pytest

    catalogue = os.environ.get("CYBERCITY_3D_TEST_CATALOGUE")
    path = (Path(catalogue) / "maps_3d/city_transit_subway_platform.glb" if catalogue else
            Path("E:/CyberCity2085-3d-lab/generated/phase2/metro293/environment.glb"))
    if catalogue:
        assert path.is_file(), f"Production Subway Platform missing from {catalogue}"
    if not path.is_file():
        pytest.skip("Build the experimental Subway Platform on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
        binary_size, _ = struct.unpack("<I4s", model.read(8))
        binary = model.read(binary_size)
    nodes = data["nodes"]
    # The track bed spans source rows 236–304 on the 540 px, 28-cell map.
    track_min, track_max = [(row / 540 - .5) * 28 for row in (236, 304)]
    for side in ("west", "east"):
        group, = [node for node in nodes if node["name"] == f"Occludable_{side}_wall"]
        flanks = set()
        for index in group["children"]:
            node = nodes[index]
            if "mesh" not in node:
                continue
            for part in data["meshes"][node["mesh"]]["primitives"]:
                positions = data["accessors"][part["attributes"]["POSITION"]]
                view = data["bufferViews"][positions["bufferView"]]
                offset = view.get("byteOffset", 0) + positions.get("byteOffset", 0)
                stride = view.get("byteStride", 12)
                depths = [struct.unpack_from("<f", binary, offset + vertex * stride + 8)[0]
                          for vertex in range(positions["count"])]
                assert all(depth <= track_min or depth >= track_max for depth in depths)
                indices = data["accessors"][part["indices"]]
                view = data["bufferViews"][indices["bufferView"]]
                offset = view.get("byteOffset", 0) + indices.get("byteOffset", 0)
                code = {5121: "B", 5123: "H", 5125: "I"}[indices["componentType"]]
                corners = struct.unpack_from(f"<{indices['count']}{code}", binary, offset)
                for start in range(0, len(corners), 3):
                    triangle = [depths[corner] for corner in corners[start:start+3]]
                    assert max(triangle) <= track_min or min(triangle) >= track_max
                if data["materials"][part["material"]]["name"] == "Original subway wall top artwork":
                    assert "TEXCOORD_0" in part["attributes"]
                    flanks.update(depth <= track_min for depth in depths)
        assert flanks == {True, False}


def test_metro_column_and_stair_details_keep_independent_visibility():
    import json
    from pathlib import Path
    import struct

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/interiors/"
                "city_transit_metro_interchange/environment.glb")
    if not path.is_file():
        import pytest
        pytest.skip("Build the experimental Metro Interchange on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
    nodes = data["nodes"]
    # Each perimeter crown must keep the artwork across every turn in its trace.
    for boundary in ("northwest", "northeast", "southwest", "southeast"):
        wall, = [node for node in nodes if node["name"] == f"{boundary}_boundary"]
        crown, = [part for part in data["meshes"][wall["mesh"]]["primitives"]
                  if data["materials"][part["material"]]["name"] == "Original industrial wall top artwork"]
        assert "TEXCOORD_0" in crown["attributes"]
        positions = data["accessors"][crown["attributes"]["POSITION"]]
        assert positions["min"][1] == positions["max"][1] == 1.5
        assert data["accessors"][crown["indices"]]["count"] > 6
    columns = [node for node in nodes if node["name"].startswith("Occludable_column_")]
    assert len(columns) == 10
    fixtures_top = [node for node in nodes if node["name"].split(".")[0] in {
        "Metro platform bench", "Metro ticket machine", "Metro information kiosk",
    }]
    assert {node["name"].split(".")[0] for node in fixtures_top} == {
        "Metro platform bench", "Metro ticket machine", "Metro information kiosk",
    }
    for fixture in fixtures_top:
        top, = [part for part in data["meshes"][fixture["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original industrial wall top artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        if fixture["name"] == "Metro information kiosk":
            material_triangles = {
                data["materials"][part["material"]]["name"]: data["accessors"][part["indices"]]["count"] // 3
                for part in data["meshes"][fixture["mesh"]]["primitives"]
            }
            assert material_triangles["Rail steel"] >= 100
            assert material_triangles["Console low-light display"] >= 100
    for column in columns:
        parts = [nodes[index]["name"] for index in column["children"]]
        cap, = [nodes[index] for index in column["children"] if nodes[index]["name"].endswith(" cap")]
        top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original industrial wall top artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        assert sum(" station marker" in name for name in parts) == 1
        assert sum(" cooling louver" in name for name in parts) == 3
    stairs = [node for node in nodes if node["name"].startswith(("Occludable_north_stairs_", "Occludable_south_stairs_"))]
    assert len(stairs) == 4
    for stair in stairs:
        parts = [nodes[index]["name"] for index in stair["children"]]
        assert sum(" tread nosing" in name for name in parts) == 8
        treads = [nodes[index] for index in stair["children"]
                  if nodes[index]["name"].split(".")[0].endswith(" tread")]
        assert len(treads) == 8
        for tread in treads:
            top, = [part for part in data["meshes"][tread["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original industrial wall top artwork"]
            assert "TEXCOORD_0" in top["attributes"]
        assert sum(" handrail" in name and " post" not in name for name in parts) == 2
    tracks = [node for node in nodes if node["name"].startswith("Occludable_")
              and node["name"].endswith("_tracks")]
    assert len(tracks) == 6
    for track in tracks:
        parts = [nodes[index]["name"] for index in track["children"]]
        assert len(parts) == 4
        assert sum(" sleeper bed" in name for name in parts) == 1
        assert sum(" rail" in name for name in parts) == 2
        for index in track["children"]:
            node = nodes[index]
            materials = {data["materials"][part["material"]]["name"]
                         for part in data["meshes"][node["mesh"]]["primitives"]}
            if " sleeper bed" in node["name"]:
                assert "Original industrial wall top artwork" in materials
            elif " rail" in node["name"]:
                assert materials == {"Metro polished railhead"}

def assert_level_service_wall_caps(
    data, walls=("north_wall", "south_wall", "west_wall", "east_wall"),
    material="Original interior service wall artwork",
):
    nodes = data["nodes"]
    heights = []
    for wall in walls:
        group = next(node for node in nodes if node["name"] == f"Occludable_{wall}")
        group_heights = []
        for index in group["children"]:
            node = nodes[index]
            if node["name"].startswith("Boarded opening recess"):
                continue
            for part in data["meshes"][node["mesh"]]["primitives"]:
                if data["materials"][part["material"]]["name"] != material:
                    continue
                assert "TEXCOORD_0" in part["attributes"]
                positions = data["accessors"][part["attributes"]["POSITION"]]
                group_heights.append(positions["max"][1] * node.get("scale", [1, 1, 1])[1]
                                     + node.get("translation", [0, 0, 0])[1])
        assert group_heights, wall
        heights.extend(group_heights)
    assert max(heights) - min(heights) < 1e-4


def test_overlapping_partition_caps_have_distinct_heights():
    import json
    import struct

    for map_name, first, second in (
        ("city_interior_blacksite_lab", "west_partition", "nw_door_return"),
        ("city_interior_safehouse", "nw_room", "north_lounge_w"),
        ("city_industrial_service_tunnel", "nw_room_southeast_wall", "west_mid_north_wall"),
        ("city_industrial_data_vault", "outer_west", "west_outer_bay_north"),
        ("cybercity_inner_04_medical_clinic", "west_room_n", "west_room_s"),
        ("wasteland_inner_06_maintenance_depot", "north_partition1", "nw_cross2"),
        ("wasteland_inner_10_detention_block", "west_partition", "west_cross_n"),
    ):
        with catalogue_environment(map_name).open("rb") as model:
            _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
            data = json.loads(model.read(size))
        heights = []
        for name in (first, second):
            node = next(node for node in data["nodes"] if node["name"] == name)
            caps = ("wall top artwork", "partition coping")
            cap, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"].endswith(caps)]
            material = data["materials"][cap["material"]]
            assert "baseColorTexture" in material["pbrMetallicRoughness"]
            assert "TEXCOORD_0" in cap["attributes"]
            heights.append(data["accessors"][cap["attributes"]["POSITION"]]["max"][1])
        assert .0039 <= abs(heights[0] - heights[1]) < .03


def test_modular_perimeters_have_level_textured_crowns():
    import json
    from pathlib import Path
    import struct

    import pytest

    directory = Path("E:/CyberCity2085-3d-lab/generated/phase2/interiors")
    if not directory.is_dir():
        pytest.skip("Build the experimental interiors on E: first")
    base_walls = {"west_wall", "east_wall", "south_wall"}
    north_split_maps = {
        "city_interior_corporate_lobby", "cybercity_inner_03_research_lab",
        "cybercity_inner_04_medical_clinic", "cybercity_inner_07_corporate_lobby",
        "cybercity_inner_12_maintenance_tunnel",
    }
    double_split = {"west_wall", "east_wall", "north_wall_w", "north_wall_e",
                    "south_wall_w", "south_wall_e"}
    atypical_walls = {
        "city_interior_penthouse_atrium": {"west_edge", "east_edge", "north_edge_w", "north_edge_e", "south_edge"},
        "city_interior_command_deck": {"west_wall", "east_wall", "south_wall_w", "south_wall_e"},
        "city_industrial_security_checkpoint": {"west_wall", "east_wall"},
        "city_interior_police_records": {"west_wall", "east_wall"},
    }
    checked = 0
    for manifest in directory.glob("*/fixtures.json"):
        selected = json.loads(manifest.read_text())["selected"]
        walls = atypical_walls.get(manifest.parent.name, base_walls | {"north_wall"})
        if manifest.parent.name in north_split_maps:
            walls = base_walls | {name for name, kind in selected.items()
                                  if name.startswith("north_wall_") and kind == "wall"}
        if all(selected.get(wall) == "wall" for wall in double_split):
            walls = double_split | {wall for wall in ("north_wall_c", "south_wall_c")
                                    if selected.get(wall) == "wall"}
        if not all(selected.get(wall) == "wall" for wall in walls):
            continue
        survey, _ = fixtures(manifest.parent.name)
        if not walls <= {row["id"] for row in survey["walls"] if "rect" in row}:
            continue
        with manifest.with_name("environment.glb").open("rb") as model:
            _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
            data = json.loads(model.read(size))
        material = next(item["name"] for item in data["materials"]
                        if item["name"].endswith("wall top artwork")
                        or item["name"] == "Original penthouse worktop artwork")
        if any(item["name"] == "Illustrated steel partition coping" for item in data["materials"]):
            material = "Illustrated steel partition coping"
        assert_level_service_wall_caps(data, sorted(walls), material)
        checked += 1
    assert checked >= 39


def test_split_perimeters_have_level_textured_crowns_and_open_entrances():
    import json
    from pathlib import Path
    import struct

    import pytest

    for name in ("city_interior_blacksite_lab", "city_interior_control_center",
                 "cybercity_inner_06_blacksite_lab", "cybercity_inner_14_detention_block"):
        path = Path("E:/CyberCity2085-3d-lab/generated/phase2/interiors") / name / "environment.glb"
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as model:
            _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
            data = json.loads(model.read(size))
        assert_level_service_wall_caps(
            data, ("north_wall", "south_wall_w", "south_wall_e", "west_wall", "east_wall"),
            "Illustrated steel partition coping" if name != "cybercity_inner_14_detention_block"
            else "Original interior wall top artwork",
        )
        survey, _ = fixtures(name)
        canvas_width = survey["canvas_size"][0]
        grid_path = Path(__file__).resolve().parents[2] / "assets/maps" / f"{name}.walls.json"
        grid_width = json.loads(grid_path.read_text())["grid"][0]
        nodes = data["nodes"]
        for side, bound, rect_index, extreme in (("w", "max", 2, max), ("e", "min", 0, min)):
            wall_id = f"south_wall_{side}"
            rect = next(row["rect"] for row in survey["walls"] if row["id"] == wall_id)
            group = next(node for node in nodes if node["name"] == f"Occludable_{wall_id}")
            edges = []
            for index in group["children"]:
                node = nodes[index]
                for part in data["meshes"][node["mesh"]]["primitives"]:
                    position = data["accessors"][part["attributes"]["POSITION"]]
                    edges.append(position[bound][0] * node.get("scale", [1, 1, 1])[0]
                                 + node.get("translation", [0, 0, 0])[0])
            assert extreme(edges) == pytest.approx((rect[rect_index] / canvas_width - .5) * grid_width, abs=1e-4)


def test_warehouse_racks_export_stock_under_each_rack_occluder():
    import json
    from pathlib import Path
    import struct

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/warehouse333/environment.glb")
    if not path.is_file():
        import pytest
        pytest.skip("Build the experimental Warehouse on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
        nodes = data["nodes"]
    import pytest

    def wall_depth_bounds(name, vertical):
        group = next(node for node in nodes if node["name"] == f"Occludable_{name}_wall")
        depths = []
        for index in group["children"]:
            module = nodes[index]
            axis, direction = (0, -1) if vertical else (2, 1)
            for part in data["meshes"][module["mesh"]]["primitives"]:
                bounds = data["accessors"][part["attributes"]["POSITION"]]
                depths.extend(module["translation"][2] + direction * module["scale"][axis] * bounds[side][axis]
                              for side in ("min", "max"))
        return min(depths), max(depths)

    assert_level_service_wall_caps(data)
    north = wall_depth_bounds("north", False)
    south = wall_depth_bounds("south", False)
    for side in ("west", "east"):
        assert wall_depth_bounds(side, True) == pytest.approx((north[1], south[0]), abs=1e-4)
    racks = [node for node in nodes if node["name"].startswith("Occludable_row")]
    containers = [node for node in nodes if node["name"].startswith("Warehouse shipping container")]
    assert containers
    for container in containers:
        roof, = [part for part in data["meshes"][container["mesh"]]["primitives"]
                 if data["materials"][part["material"]]["name"] == "Original interior service wall artwork"]
        assert "TEXCOORD_0" in roof["attributes"]
    assert len(racks) == 10
    for rack in racks:
        shelves, = [nodes[index] for index in rack["children"]
                    if nodes[index]["name"].startswith("Warehouse pallet rack")]
        top, = [part for part in data["meshes"][shelves["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Office raised service floor"]
        assert "TEXCOORD_0" in top["attributes"]
        cargo = [nodes[index] for index in rack["children"] if " shelf cargo" in nodes[index]["name"]]
        assert len(cargo) == 6
        assert len({round(item["translation"][1], 2) for item in cargo}) == 3
    forklifts = [node for node in nodes if node["name"].startswith("Occludable_forklift_")]
    assert len(forklifts) == 4
    for forklift in forklifts:
        parts = [nodes[index]["name"] for index in forklift["children"]]
        assert sum(" fork" in part for part in parts) == 2
        assert sum(part.split(".")[0].endswith(" wheel") for part in parts) == 4
        assert sum(" wheel hub" in part for part in parts) == 4
    by_name = {node["name"]: node for node in nodes}
    for room, feature in (("east_office", " worktop"), ("east_stair", " nosing"), ("east_bay", " dock lip")):
        group = by_name[f"Occludable_{room}"]
        assert any(feature in nodes[index]["name"] for index in group["children"])
    root_names = {nodes[index]["name"] for index in data["scenes"][data["scene"]]["nodes"]}
    assert "east_office service floor" in root_names
    office = by_name["Occludable_east_office"]
    partitions = [nodes[index] for index in office["children"] if " partition" in nodes[index]["name"]]
    assert len(partitions) == 3
    inner, = [node for node in partitions if "inner partition" in node["name"]]
    north = min((node for node in partitions if node is not inner),
                key=lambda node: node["translation"][2])
    assert inner["translation"][2] + min(
        data["accessors"][part["attributes"]["POSITION"]]["min"][2]
        for part in data["meshes"][inner["mesh"]]["primitives"]
    ) == pytest.approx(north["translation"][2] + .06, abs=1e-4)
    for partition in partitions:
        top, = [part for part in data["meshes"][partition["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original interior service wall artwork"]
        assert "TEXCOORD_0" in top["attributes"]

def test_substation_exports_all_surveyed_equipment_groups():
    import json
    from pathlib import Path
    import struct

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/substation334/environment.glb")
    if not path.is_file():
        import pytest
        pytest.skip("Build the experimental Power Substation on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
        nodes = data["nodes"]
    survey_path = Path(__file__).resolve().parents[2] / "assets/maps/city_industrial_power_substation.wall-traces.json"
    assert_level_service_wall_caps(data)
    surveyed = {f"Occludable_{row['id']}" for row in json.loads(survey_path.read_text())["walls"]}
    exported = {node["name"] for node in nodes if node["name"].startswith("Occludable_") and node.get("children")}
    assert surveyed == exported
    roots = [nodes[index] for index in data["scenes"][data["scene"]]["nodes"]]
    pads = [node for node in roots if node["name"].endswith(" retained service pad")]
    assert len(pads) == 8
    pad_material = next(material for material in data["materials"]
                        if material["name"] == "Substation bolted service pad")
    assert "normalTexture" in pad_material
    by_name = {node["name"]: node for node in nodes}
    tank_groups = [node for node in roots if node["name"].endswith("_tanks")]
    assert tank_groups
    for group in tank_groups:
        parts = [nodes[index]["name"] for index in group["children"]]
        assert sum(" flanged lid" in part for part in parts) == 2
        assert sum(" retaining band" in part for part in parts) == 2
        assert sum(" crossover manifold" in part for part in parts) == 1
    for identifier in ("north_pipes", "central_trunk_n", "central_trunk_s", "south_pipes"):
        group = by_name[f"Occludable_{identifier}"]
        (bundle_index,) = group["children"]
        bundle = nodes[bundle_index]
        assert bundle["name"] == f"{identifier} conduit bundle"
        assert "mesh" in bundle
    for identifier in ("west_substation", "east_substation"):
        group = by_name[f"Occludable_{identifier}"]
        breakers = [nodes[index] for index in group["children"]
                    if nodes[index]["name"].startswith(f"{identifier} breaker module")]
        assert len(breakers) == 3
        for breaker in breakers:
            top, = [part for part in data["meshes"][breaker["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Substation source equipment tops"]
            assert "TEXCOORD_0" in top["attributes"]
        duct, = [nodes[index] for index in group["children"]
                 if nodes[index]["name"] == f"{identifier} bus duct"]
        top, = [part for part in data["meshes"][duct["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Substation source equipment tops"]
        assert "TEXCOORD_0" in top["attributes"]

    pads = [node for node in nodes if " retained service pad" in node["name"]]
    assert len(pads) == 8
    for node, finish in [(node, "Substation bolted service pad") for node in pads] + [
        (by_name["central_control operator cabinet"], "Substation source equipment tops"),
        (by_name["central_control telemetry screen"], "Substation source equipment tops"),
    ]:
        top, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == finish]
        assert "TEXCOORD_0" in top["attributes"]


def test_factory_console_and_shelf_groups_are_native_geometry():
    import json
    from pathlib import Path
    import struct

    import pytest

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/factory330/environment.glb")
    if not path.is_file():
        pytest.skip("Build the experimental Factory Floor on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        data = json.loads(model.read(size))
        nodes = data["nodes"]
    groups = {node["name"]: node for node in nodes if node.get("children")}
    roots = [nodes[index] for index in data["scenes"][data["scene"]]["nodes"]]
    assert sum(" retained pipe shoe" in node["name"] for node in roots) == 8
    wall_bounds = {}
    crown_heights = []
    for side in ("west", "east", "north", "south_west", "south_east"):
        wall = groups[f"Occludable_{side}_wall"]
        crowns = [
            part
            for index in wall["children"]
            if nodes[index]["name"].startswith("Wall269 framed panel")
            for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
            if data["materials"][part["material"]]["name"] == "Original factory wall top artwork"
        ]
        assert crowns and all("TEXCOORD_0" in part["attributes"] for part in crowns)
        crown_heights.extend(data["accessors"][part["attributes"]["POSITION"]]["max"][1] for part in crowns)
        bounds = []
        for index in wall["children"]:
            panel = nodes[index]
            if not panel["name"].startswith("Wall269 framed panel"):
                continue
            scale = panel.get("scale", [1, 1, 1])[2]
            offset = panel.get("translation", [0, 0, 0])[2]
            for part in data["meshes"][panel["mesh"]]["primitives"]:
                position = data["accessors"][part["attributes"]["POSITION"]]
                bounds.extend((position["min"][2] * scale + offset, position["max"][2] * scale + offset))
        wall_bounds[side] = min(bounds), max(bounds)
    assert max(crown_heights) == pytest.approx(min(crown_heights), abs=1e-4)
    for side in ("west", "east"):
        assert wall_bounds[side] == pytest.approx(
            (wall_bounds["north"][1], wall_bounds[f"south_{side}"][0]), abs=1e-4
        )
    for identifier in ("west_console", "east_console", "mid_console", "north_left_shelf", "north_right_shelf"):
        group = groups[f"Occludable_{identifier}"]
        assert any("mesh" in nodes[index] for index in group["children"])
        if identifier.endswith("_console"):
            parts = [nodes[index]["name"] for index in group["children"]]
            assert sum(part.startswith(f"{identifier} deck crossbar") for part in parts) == 4

def test_dockside_exports_all_surveyed_obstacle_groups():
    import json
    from pathlib import Path
    import struct

    path = Path("E:/CyberCity2085-3d-lab/generated/phase2/dockside338/environment.glb")
    if not path.is_file():
        import pytest
        pytest.skip("Build the experimental Dockside Terminal on E: first")
    with path.open("rb") as model:
        _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
        gltf = json.loads(model.read(size))
    nodes = gltf["nodes"]
    cranes = [node for node in nodes if node["name"].startswith("Dockside loading crane")]
    assert len(cranes) == 2
    for crane in cranes:
        primitives = gltf["meshes"][crane["mesh"]]["primitives"]
        assert sum(gltf["accessors"][part["indices"]]["count"] for part in primitives) >= 540
    survey_path = Path(__file__).resolve().parents[2] / "assets/maps/city_industrial_dockside_terminal.wall-traces.json"
    survey = json.loads(survey_path.read_text())
    expected = {f"Occludable_{row['id']}" for row in survey["walls"]
                if row.get("kind") == "floor_detail"
                or (row.get("kind") != "water" and row.get("collision") is not False)}
    exported = {node["name"] for node in nodes if node["name"].startswith("Occludable_") and node.get("children")}
    assert exported == expected
    office_walls = [row["id"] for row in survey["walls"]
                    if row["id"].startswith("office_")
                    and (row["id"].endswith("_wall") or "_outer_" in row["id"])]
    assert office_walls
    by_name = {node["name"]: node for node in nodes}
    for identifier in ("south_cargo_blue", "south_cargo_red"):
        root = by_name[f"Occludable_{identifier}"]
        container, = [nodes[i] for i in root["children"]
                      if nodes[i]["name"].startswith("Warehouse shipping container")]
        roof, = [part for part in gltf["meshes"][container["mesh"]]["primitives"]
                 if gltf["materials"][part["material"]]["name"] == "Dockside source upper surfaces"]
        assert "TEXCOORD_0" in roof["attributes"]
    quay_barriers = [row["id"] for row in survey["walls"]
                     if row["id"].startswith("quay_barrier_")]
    assert len(quay_barriers) == 3
    for identifier in office_walls + quay_barriers:
        sections = by_name[f"Occludable_{identifier}"]["children"]
        for index in sections:
            parts = gltf["meshes"][nodes[index]["mesh"]]["primitives"]
            crown, = [part for part in parts if gltf["materials"][part["material"]]["name"]
                      == "Dockside source upper surfaces"]
            assert "TEXCOORD_0" in crown["attributes"]
    for identifier in office_walls:
        intervals = []
        for index in by_name[f"Occludable_{identifier}"]["children"]:
            node = nodes[index]
            vertical = "rotation" in node
            axis, direction = (2, -1) if vertical else (0, 1)
            bounds = [gltf["accessors"][part["attributes"]["POSITION"]]
                      for part in gltf["meshes"][node["mesh"]]["primitives"]]
            positions = [node["translation"][axis] + direction * node["scale"][0] * bound[edge][0]
                         for bound in bounds for edge in ("min", "max")]
            intervals.append((min(positions), max(positions)))
        intervals.sort()
        assert all(abs(end - start) < 1e-4 for (_, end), (start, _) in zip(intervals, intervals[1:]))
    def assert_source_top(node):
        surface, = [part for part in gltf["meshes"][node["mesh"]]["primitives"]
                    if gltf["materials"][part["material"]]["name"] == "Dockside source upper surfaces"]
        assert "TEXCOORD_0" in surface["attributes"]
        assert "baseColorTexture" in gltf["materials"][surface["material"]]["pbrMetallicRoughness"]

    trim_nodes = [node for node in nodes if node["name"].endswith(" trim") and "mesh" in node]
    assert trim_nodes
    for trim in trim_nodes:
        assert_source_top(trim)

    for label in ("North moored cargo vessel", "South moored cargo vessel"):
        vessel = next(node for node in nodes if node["name"] == label)
        assert_source_top(vessel)
        for label_prefix in ("Wheelhouse roof", "Forward hatch"):
            detail = next(nodes[index] for index in vessel["children"]
                          if nodes[index]["name"].startswith(label_prefix))
            assert_source_top(detail)
        parts = [nodes[index]["name"] for index in vessel["children"]]
        assert sum(part.startswith("Warehouse shipping container") for part in parts) == 3
        rail, = [nodes[index] for index in vessel["children"]
                 if nodes[index]["name"].startswith("Vessel perimeter handrail")]
        assert_source_top(rail)
        top, = [part for part in gltf["meshes"][rail["mesh"]]["primitives"]
                if gltf["materials"][part["material"]]["name"] == "Dockside source upper surfaces"]
        assert gltf["accessors"][top["indices"]]["count"] == 60
        assert sum(part.startswith("Vessel deck stanchion") for part in parts) > 10
        assert sum(part.startswith("Vessel cargo hold cover") for part in parts) == 3
        assert sum(part.startswith("Vessel cargo guide rail") for part in parts) == 6
        for component in ("Bridge glazing", "Forward hatch", "Aft mooring winch"):
            assert any(part.startswith(component) for part in parts)
    for identifier in ("northwest_storage_rack", "north_right_crate_rack"):
        group = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        rack, = [nodes[index] for index in group["children"]
                 if nodes[index]["name"].startswith("Warehouse pallet rack")]
        assert_source_top(rack)
    for identifier in ("east_upper_cabin", "east_lower_cabin"):
        cabin = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        parts = [nodes[index]["name"] for index in cabin["children"]]
        assert sum(f"{identifier} front window" in part for part in parts) == 2
        assert f"{identifier} roof vent" in parts
        panel = next(nodes[index] for index in cabin["children"]
                     if nodes[index]["name"] == f"{identifier} recessed roof panel")
        assert_source_top(panel)
    grate = next(node for node in nodes if node["name"] == "Occludable_east_center_grate")
    bars = [nodes[index] for index in grate["children"]
            if nodes[index]["name"].startswith("Drain grate bar")]
    assert len(bars) == 10
    assert all(node["translation"][1] < .02 for node in bars)
    forklifts = [node for node in nodes if node["name"].startswith("Occludable_")
                 and node["name"].endswith("_forklift")]
    assert len(forklifts) == 8
    for forklift in forklifts:
        parts = [nodes[index]["name"] for index in forklift["children"]]
        assert sum(part.endswith("guard post") or "guard post." in part for part in parts) == 4
        assert sum(" mast rail" in part for part in parts) == 2
        assert sum(" fork" in part for part in parts) == 2
        assert sum(part.split(".")[0].endswith(" wheel") for part in parts) == 4
        assert sum(" wheel hub" in part for part in parts) == 4


def test_showcase_clinic_and_blacksite_cover_all_surveyed_fixtures():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    for name in ("city_interior_medical_clinic", "city_interior_blacksite_lab"):
        survey, selected = fixtures(name)
        expected = {row["id"] for row in survey["walls"]}
        assert set(selected) == expected
        path = OUTPUT / name / "environment.glb"
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as model:
            _, _, _, size, _ = struct.unpack("<4sIII4s", model.read(20))
            data = json.loads(model.read(size))
        nodes = data["nodes"]
        groups = {node["name"] for node in nodes
                  if node["name"].startswith("Occludable_") and node.get("children")}
        assert groups == {f"Occludable_{identifier}" for identifier in expected}

        for identifier, kind in selected.items():
            if kind != "cabinet":
                continue
            cabinet = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
            assert len(cabinet["children"]) == 1
            mesh = nodes[cabinet["children"][0]]["mesh"]
            materials = [data["materials"][part["material"]] for part in data["meshes"][mesh]["primitives"]]
            assert len({material["name"] for material in materials}) == 3
            texture_dir = OUTPUT.parents[2] / "sources/environment169/blue_metal_plate"
            if all((texture_dir / filename).is_file() for filename in ("nor_gl.jpg", "rough.jpg")):
                finish = next(material for material in materials if material["name"] == "Cabinet worn enamel")
                assert "normalTexture" in finish
                assert "metallicRoughnessTexture" in finish["pbrMetallicRoughness"]

        for node in nodes:
            if selected.get(node["name"]) != "partition":
                continue
            primitives = data["meshes"][node["mesh"]]["primitives"]
            assert any(
                "TEXCOORD_0" in part["attributes"]
                and "baseColorTexture" in data["materials"][part["material"]]["pbrMetallicRoughness"]
                for part in primitives
            ), node["name"]

        if name == "city_interior_blacksite_lab":
            for console in ("central_ne_console", "central_w_console", "south_console"):
                group = next(node for node in nodes if node["name"] == f"Occludable_{console}")
                group_meshes = (data["meshes"][nodes[child]["mesh"]] for child in group["children"])
                assert any(
                    data["materials"][part["material"]]["name"] == "Original blacksite display"
                    and "emissiveTexture" in data["materials"][part["material"]]
                    for mesh in group_meshes for part in mesh["primitives"]
                ), console
            for table in ("west_lab_table", "nw_desk", "nw_bench", "ne_table", "se_table", "sw_table"):
                group = next(node for node in nodes if node["name"] == f"Occludable_{table}")
                worktop = next(nodes[child] for child in group["children"]
                               if nodes[child]["name"] == f"{table} worktop")
                materials = [data["materials"][part["material"]]
                             for part in data["meshes"][worktop["mesh"]]["primitives"]]
                assert any(
                    material["name"] == "Original Blacksite worktop artwork"
                    and "baseColorTexture" in material["pbrMetallicRoughness"]
                    for material in materials
                ), table
            for machine in ("central_nw_machine", "central_se_machine", "east_machine"):
                group = next(node for node in nodes if node["name"] == f"Occludable_{machine}")
                parts = [nodes[child] for child in group["children"]]
                deck = next(part for part in parts if part["name"].startswith("Blacksite instrument deck"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original Blacksite worktop artwork"
                    for part in data["meshes"][deck["mesh"]]["primitives"]
                ), machine
            for pod, expected_material in (
                ("central_ne_pods", "Lab cyan instrumentation"),
                ("east_pods", "Blacksite teal specimen instrumentation"),
                ("se_pods", "Blacksite teal specimen instrumentation"),
            ):
                group = next(node for node in nodes if node["name"] == f"Occludable_{pod}")
                assert expected_material in {
                    data["materials"][part["material"]]["name"]
                    for child in group["children"]
                    for part in data["meshes"][nodes[child]["mesh"]]["primitives"]
                }, pod
            identifier = "central_chamber"
            required_parts = {"Containment footprint deck", "Containment specimen tray"}
        else:
            identifier = "northeast_scanner"
            for furniture_id, model_name in (
                ("north_lab_table", "Medbay triage supply table"),
                ("central_north_desk", "Medbay care desk"),
                ("sw_desk", "Medbay care desk"),
                ("se_desk", "Medbay care desk"),
            ):
                group = next(node for node in nodes if node["name"] == f"Occludable_{furniture_id}")
                assert len(group["children"]) == 1
                assert nodes[group["children"][0]]["name"].startswith(model_name)
            for seat_id in ("central_sofa_n", "central_sofa_s"):
                seat_group = next(node for node in nodes if node["name"] == f"Occludable_{seat_id}")
                assert len(seat_group["children"]) == 1
                assert nodes[seat_group["children"][0]]["name"].startswith("Clinic waiting island")
            required_parts = {"Scanner gantry shell", "Scanner patient table", "Scanner table lift",
                              "Scanner table foot", "Scanner table end cap", "Scanner diagnostic lens"}
            beds = [node for node in nodes if node["name"].startswith("Clinic treatment bed")]
            assert beds
            for bed in beds:
                primitives = data["meshes"][bed["mesh"]]["primitives"]
                if (OUTPUT / "clinic_blanket_source.png").is_file():
                    blanket = next(data["materials"][part["material"]] for part in primitives
                                   if data["materials"][part["material"]]["name"] == "Original clinic blanket")
                    assert "baseColorTexture" in blanket["pbrMetallicRoughness"]
                top = max(data["accessors"][part["attributes"]["POSITION"]]["max"][1]
                          for part in primitives)
                assert top + bed["translation"][1] > .76
        fixture = next(node for node in nodes if node["name"] == f"Occludable_{identifier}")
        assert required_parts <= {nodes[index]["name"] for index in fixture["children"]}
        if identifier == "central_chamber":
            chamber_parts = [nodes[index] for index in fixture["children"]]
            assert sum(part["name"].startswith("Containment status strip")
                       for part in chamber_parts) == 10
            tray = next(part for part in chamber_parts if part["name"] == "Containment specimen tray")
            assert any(
                data["materials"][part["material"]]["name"] == "Original Blacksite worktop artwork"
                for part in data["meshes"][tray["mesh"]]["primitives"]
            )
        if identifier == "northeast_scanner":
            assert all(nodes[index]["name"] != "Scanner chassis" for index in fixture["children"])


def test_checkpoint_bays_export_open_rooms_under_individual_cutaways():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    name = "city_industrial_security_checkpoint"
    survey, selected = fixtures(name)
    expected = {row["id"] for row in survey["walls"]}
    assert set(selected) == expected
    bays = {identifier for identifier, kind in selected.items() if kind == "security_bay"}
    assert len(bays) == 10
    model = OUTPUT / name / "environment.glb"
    if not model.is_file():
        pytest.skip("Build Security Checkpoint on E: first")
    with model.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = data["nodes"]
    roots = {node["name"]: node["children"] for node in nodes if node.get("children")}
    assert {f"Occludable_{identifier}" for identifier in expected} <= roots.keys()

    for identifier, kind in selected.items():
        if kind != "barrier":
            continue
        pieces = [nodes[index] for index in roots[f"Occludable_{identifier}"]
                  if nodes[index]["name"].startswith(("Barrier anchor post", "Barrier top rail"))]
        assert any(piece["name"].startswith("Barrier anchor post") for piece in pieces)
        for piece in pieces:
            top, = [part for part in data["meshes"][piece["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original checkpoint worktop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
    for identifier in bays:
        parts = [nodes[index]["name"] for index in roots[f"Occludable_{identifier}"]]
        for component in ("floor pan", "doorway threshold", "worktop", "monitor"):
            assert any(part.startswith(f"Security bay {component}") for part in parts)
        assert all("roof" not in part.lower() for part in parts)
        for label, material in (("floor pan", "Original interior floor"),
                                ("worktop", "Original checkpoint worktop artwork")):
            surface, = [nodes[index] for index in roots[f"Occludable_{identifier}"]
                        if nodes[index]["name"].startswith(f"Security bay {label}")]
            top, = [part for part in data["meshes"][surface["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == material]
            assert "TEXCOORD_0" in top["attributes"]

    for identifier in expected:
        parts = [nodes[index]["name"] for index in roots[f"Occludable_{identifier}"]]
        if identifier.startswith("barrier_"):
            assert sum(part.startswith("Barrier anchor post") for part in parts) >= 3
            rails = [nodes[index] for index in roots[f"Occludable_{identifier}"]
                     if nodes[index]["name"].startswith("Barrier top rail")]
            assert rails
            for rail in rails:
                primitives = data["meshes"][rail["mesh"]]["primitives"]
                top, = [part for part in primitives if data["materials"][part["material"]]["name"]
                        == "Original checkpoint worktop artwork"]
                assert "TEXCOORD_0" in top["attributes"]
        elif identifier.startswith("scanner_"):
            assert sum(part.startswith("Scanner conveyor slat") for part in parts) == 8
            assert sum(part.startswith("Scanner arch upright") for part in parts) == 2
            cap, = [nodes[index] for index in roots[f"Occludable_{identifier}"]
                    if nodes[index]["name"].startswith("Scanner arch cap")]
            top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                    if data["materials"][part["material"]]["name"] == "Original checkpoint worktop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
        elif identifier.startswith("security_booth_"):
            assert any(part.startswith("Checkpoint reader display") for part in parts)


def test_interior_maps_export_remaining_fixture_groups():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    additions = {
        "cybercity_inner_15_data_vault": {
            "nw_fans": "Vent fan deck", "ne_fans": "Vent fan deck",
            "sw_fans": "Vent fan deck", "se_fans": "Vent fan deck",
            "east_control": "east_control display",
        },
        "cybercity_inner_05_server_room": {
            "nw_fans": "Vent fan deck", "ne_fans": "Vent fan deck",
            "south_fans": "Vent fan deck", "nw_generator": "Server backup power unit",
            "west_storage": "Server cabinet bank",
        },
        "cybercity_inner_13_warehouse_floor": {
            "bench_mid": "Workbench steel top", "bench_e": "Workbench steel top",
            "bench_w": "Workbench steel top", "bench_sw": "Workbench steel top",
            "barrel_s": "Warehouse service drum", "stair_e": "stair_e tread nosing",
        },
        "city_industrial_service_tunnel": {
            "nw_room_corner_fan": "Vent fan deck",
            "central_north_equipment_alcove": None,
            "ne_room_west_terminal": "ne_room_west_terminal display",
            "east_outer_equipment": None,
            "southeast_terminal": "southeast_terminal display",
            "south_inner_room_valve": "Service valve handwheel",
        },
    }
    additions.update({
        "city_interior_medical_clinic": {"east_operating_table": "Surgery operating table"},
        "cybercity_inner_04_medical_clinic": {
            "operating_table": "Surgery operating table",
            "west_scan": "Clinic diagnostic bench", "west_scan_s": "Clinic diagnostic bench",
        },
        "city_interior_command_deck": {
            "north_display": "Command vertical display",
            "south_crate_w": "Command equipment case",
            "south_crate_e": "Command equipment case",
            **{f"rack_{side}": "Server cabinet bank" for side in ("nw", "ne", "sw", "se")},
        },
        "city_interior_police_records": {"south_control": "Command map display"},
        "cybercity_inner_11_cyber_cafe": {"east_office_counter": "Workbench steel top"},
        "wasteland_inner_05_looted_vault": {"sw_utility": "sw_utility panel"},
        "wasteland_inner_10_looted_vault": {"sw_utility": "sw_utility panel"},
        "city_interior_penthouse_atrium": {
            "bath_sw": "Tub basin inset", "bath_se": "Tub basin inset", "south_lounge": "south_lounge cushions",
            "center_fountain": "center_fountain inset water",
        },
        "cybercity_inner_10_penthouse_atrium": {"sw_plant": "sw_plant foliage"},
        "cybercity_inner_12_maintenance_tunnel": {
            "se_fans": "Vent fan deck", "south_inner_storage": "Warehouse pallet rack",
        },
        "cybercity_inner_14_detention_block": {
            "east_weapons": "Warehouse pallet rack", "east_tools": "Workbench steel top",
            "north_cells_front": "Detention cell frontage", "south_cells_front": "Detention cell frontage",
        },
        "wasteland_inner_10_detention_block": {
            "cells_n_front": "Detention cell frontage", "cells_s_front": "Detention cell frontage",
        },
        "cybercity_inner_09_apartment_block": {
            "sofa_s3": "sofa_s3 cushions", "chair_s3": "chair_s3 back",
            "bath_s": "Tub basin inset", "south_monitor": "south_monitor display",
        },
        "city_interior_control_center": {
            "north_display": "Command vertical display", "sw_sofa": "sw_sofa cushions",
        },
        "cybercity_inner_01_control_center": {
            "north_display": "Command vertical display", "west_sofa": "west_sofa cushions",
            "west_coffee": "west_coffee worktop",
        },
        "city_interior_cyber_cafe": {
            "bath_sinks": "Washbasin bowl", "bath_cubicles": "Stall privacy divider",
            "west_storage": "Warehouse pallet rack",
        },
        "cybercity_inner_06_blacksite_lab": {
            "nw_bench": "nw_bench worktop", "nw_sink": "Washbasin bowl",
        },
    })
    additions["city_industrial_data_vault"] = {
        "vault_core": "Industrial data core",
        **{f"{side}_crate_{position}": "Vault service case"
           for side in ("west", "east") for position in ("north", "mid")},
    }
    additions["cybercity_inner_08_police_records"] = {}
    additions["city_interior_server_room"] = {"center_core": "Central server assembly plinth"}
    additions["city_interior_corporate_lobby"] = {
        "west_meeting": "Meeting table top", "east_meeting": "Meeting table top",
        "west_south_utility": None, "east_south_utility": None,
    }
    additions["wasteland_inner_11_emergency_medbay"] = {
        "central_machine": "Medbay telemetry station",
        "south_machine_w": "Clinic diagnostic bench",
        "bed_center": "Clinic treatment bed",
        "west_n_table": "Medbay triage supply table",
        "ne_table": "Medbay triage supply table",
        "north_e_desk": "Medbay care desk",
        "east_desk": "Medbay care desk",
        "south_console": "Medbay care desk",
    }
    for index in ("06", "11"):
        additions[f"wasteland_inner_{index}_maintenance_depot"] = {
            "west_pit_n": "Inspection pit curb warning strip", "west_pit_s": "Inspection pit end cap",
            "ne_tires": "Stacked spare tire",
            "east_machine_n": "Depot machine carriage stop",
            "east_machine_s": "Depot machine stop marker",
            "nw_workbench": "Depot workbench vise base",
            "middle_workbench": "Depot workbench parts tray",
        }
    for index in ("04", "09"):
        additions[f"wasteland_inner_{index}_bunker_command_post"] = {
            identifier: "Command map display" for identifier in ("north_map", "west_control", "east_control")
        }
        additions[f"wasteland_inner_{index}_bunker_command_post"]["command_console"] = "Bunker upright terminal"
        additions[f"wasteland_inner_{index}_bunker_command_post"].update({
            "central_wall_w": "Bunker flank sandbags", "central_wall_e": "Bunker flank sandbags",
            "central_table": "Operations map corner clamp",
        })
    for index in ("05", "10"):
        additions[f"wasteland_inner_{index}_looted_vault"] = {
            "core": "Vault lid locking boss",
            "table_nw": "Vault broken glazing",
            "table_se": "Vault broken glazing",
            "ne_desk": "Vault salvage sorting table",
            "sw_desk": "Vault salvage sorting table",
            "se_desk": "Vault salvage sorting table",
            "sw_utility": "Looted open utility cabinet",
            **{f"vault_wall_{side}": "Vault ring marker lens" for side in ("nw", "ne", "sw", "se")},
        }
    for index in ("07", "12"):
        additions[f"wasteland_inner_{index}_apartment_shelter"] = {
            "north_table": "Salvaged shelter table",
            "table_center": "Salvaged shelter table",
            "west_cabinet": "Shelter improvised pantry",
            "sofa_center": "Shelter patched sofa",
        }
    for index in ("02", "07"):
        additions[f"wasteland_inner_{index}_collapsed_tunnel"] = {
            "collapsed_span_n": "Tunnel exposed slab reinforcement",
            "collapsed_span_s": "Tunnel exposed slab reinforcement",
        }
    for name, fixtures_to_check in additions.items():
        path = (catalogue_environment(name) if name.startswith("wasteland_inner_")
                else OUTPUT / name / "environment.glb")
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as glb:
            size = struct.unpack("<4sIII4s", glb.read(20))[3]
            data = json.loads(glb.read(size))
        nodes = data["nodes"]
        groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
        for identifier, component in fixtures_to_check.items():
            parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
            assert parts
            if component:
                assert any(part.startswith(component) for part in parts), identifier
            if component in {"Clinic diagnostic bench", "Medbay telemetry station"}:
                fixture = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                               if nodes[index]["name"].startswith(component))
                primitives = data["meshes"][fixture["mesh"]]["primitives"]
                assert len({primitive["material"] for primitive in primitives}) == 3
                if (OUTPUT / "clinic_display_source.png").is_file():
                    materials = [data["materials"][part["material"]] for part in primitives]
                    display = next(material for material in materials
                                   if material["name"] == "Original clinic display")
                    assert "baseColorTexture" in display["pbrMetallicRoughness"]
                    assert "emissiveTexture" in display
                if component == "Clinic diagnostic bench":
                    top = max(data["accessors"][part["attributes"]["POSITION"]]["max"][1]
                              for part in primitives)
                    assert top + fixture.get("translation", [0, 0, 0])[1] > .90, identifier
        if name == "city_interior_server_room":
            core = [nodes[index]["name"] for index in groups["Occludable_center_core"]]
            assert sum(part.startswith("Server cabinet bank") for part in core) == 2
        if name.endswith("_server_room"):
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind != "cabinet":
                    continue
                index, = groups[f"Occludable_{identifier}"]
                if nodes[index]["name"].startswith("Server cabinet bank"):
                    continue
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][nodes[index]["mesh"]]["primitives"]}
                assert {"Original server room worktop artwork", "Server bank graphite"} <= materials

            for identifier, kind in selected.items():
                if kind not in {"console", "table"}:
                    continue
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"] == f"{identifier} worktop")
                assert any(
                    data["materials"][part["material"]]["name"] == "Original server room worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith(("_data_vault", "_server_room")):
            banks = [node for node in nodes if node["name"].startswith("Server cabinet bank")]
            assert banks, name
            for bank in banks:
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][bank["mesh"]]["primitives"]}
                assert {"Partition cap", "Server bank graphite"} <= materials
                assert materials & {"Terminal display", "Console low-light display"}
        if name == "city_industrial_data_vault":
            index, = groups["Occludable_vault_core"]
            assert any(
                data["materials"][part["material"]]["name"] == "Original data vault worktop artwork"
                for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
            )
        if name == "cybercity_inner_15_data_vault":
            core = [nodes[index]["name"] for index in groups["Occludable_core"]]
            assert {"Vault octagonal base", "Vault central processor housing",
                    "Vault central processor cap"} <= set(core)
            assert sum(part.startswith("Vault processor rim indicator") for part in core) == 8
            for identifier in ("east_control", "west_console", "north_console_w", "north_console_e"):
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"] == f"{identifier} worktop")
                assert any(
                    data["materials"][part["material"]]["name"] == "Original data vault worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith(("_service_tunnel", "_maintenance_tunnel")):
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind == "machine":
                    deck = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                                if nodes[index]["name"].startswith("Tunnel instrument deck"))
                    materials = {data["materials"][part["material"]]["name"]
                                 for part in data["meshes"][deck["mesh"]]["primitives"]}
                    assert "Original service tunnel worktop artwork" in materials, identifier
                if kind == "crate":
                    index, = groups[f"Occludable_{identifier}"]
                    assert nodes[index]["name"].startswith("Tunnel maintenance case"), identifier
                    materials = {data["materials"][part["material"]]["name"]
                                 for part in data["meshes"][nodes[index]["mesh"]]["primitives"]}
                    assert "Original service tunnel worktop artwork" in materials, identifier
                if kind == "pipe":
                    pieces = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
                    materials = {data["materials"][part["material"]]["name"]
                                 for piece in pieces for part in data["meshes"][piece["mesh"]]["primitives"]}
                    assert "Tunnel aged conduit steel" in materials, identifier
                if kind != "console":
                    continue
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"] == f"{identifier} worktop")
                assert any(
                    data["materials"][part["material"]]["name"] == "Original service tunnel worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith(("_control_center", "_command_deck")):
            wall = groups["Occludable_north_display"]
            screens = [nodes[index] for index in wall
                       if nodes[index]["name"].startswith("Command vertical display")]
            assert len(screens) == 5
            for monitor in screens:
                primitive, = data["meshes"][monitor["mesh"]]["primitives"]
                material = data["materials"][primitive["material"]]
                assert material["name"] == "Original command wall display"
                assert "emissiveTexture" in material
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind not in {"table", "console"}:
                    continue
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"] == f"{identifier} worktop")
                assert any(
                    data["materials"][part["material"]]["name"] == "Original command interior worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith("_penthouse_atrium"):
            planters = [node for node in nodes if node["name"].endswith(" vessel")]
            assert planters
            for planter in planters:
                primitive, = data["meshes"][planter["mesh"]]["primitives"]
                assert data["materials"][primitive["material"]]["name"] == "Atrium graphite planter"
            if name == "city_interior_penthouse_atrium":
                fountain = [nodes[index] for index in groups["Occludable_center_fountain"]]
                surface = next(node for node in fountain if node["name"] == "center_fountain inset water")
                assert any(
                    data["materials"][part["material"]]["name"] == "Original penthouse fountain water"
                    for part in data["meshes"][surface["mesh"]]["primitives"]
                )
                coping = [node for node in fountain if " coping" in node["name"]]
                assert len(coping) == 4
                for cap in coping:
                    top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original penthouse worktop artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind == "bed":
                    index, = groups[f"Occludable_{identifier}"]
                    assert any(
                        data["materials"][part["material"]]["name"] == "Original penthouse worktop artwork"
                        for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                    ), identifier
                if kind not in {"table", "sofa"}:
                    continue
                label = f"{identifier} worktop" if kind == "table" else f"{identifier} cushions"
                surface = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                               if nodes[index]["name"] == label)
                assert any(
                    data["materials"][part["material"]]["name"] == "Original penthouse worktop artwork"
                    for part in data["meshes"][surface["mesh"]]["primitives"]
                ), identifier
        if name == "city_interior_corporate_lobby":
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind not in {"table", "sofa"}:
                    continue
                pieces = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
                surface = next(piece for piece in pieces if piece["name"] == (
                    f"{identifier} worktop" if kind == "table" else f"{identifier} cushions"
                ))
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][surface["mesh"]]["primitives"]}
                assert "Original corporate lobby worktop artwork" in materials, identifier
                if kind == "sofa":
                    assert "Corporate lobby blue upholstery" in materials, identifier
            for identifier in ("west_meeting", "east_meeting"):
                parts = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
                for label in ("Meeting seat cushion", "Meeting back cushion"):
                    cushions = [part for part in parts if part["name"].startswith(label)]
                    assert len(cushions) == 4, identifier
                    assert all(
                        data["materials"][primitive["material"]]["name"] == "Lobby meeting vinyl"
                        for cushion in cushions
                        for primitive in data["meshes"][cushion["mesh"]]["primitives"]
                    ), identifier
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"].startswith("Meeting table top"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original corporate lobby worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith("_apartment_block"):
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind not in {"bed", "table", "console", "sofa"}:
                    continue
                assert any(
                    data["materials"][part["material"]]["name"] == "Original apartment block worktop artwork"
                    for index in groups[f"Occludable_{identifier}"]
                    for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                ), identifier
        if name.endswith("_police_records"):
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind == "rack":
                    index, = groups[f"Occludable_{identifier}"]
                    materials = {data["materials"][part["material"]]["name"]
                                 for part in data["meshes"][nodes[index]["mesh"]]["primitives"]}
                    assert "Archive paper spine label" in materials, identifier
                    assert "Original police records worktop artwork" in materials, identifier
                if kind not in {"records_desk", "table"}:
                    continue
                assert any(
                    data["materials"][part["material"]]["name"] == "Original police records worktop artwork"
                    for index in groups[f"Occludable_{identifier}"]
                    for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                ), identifier
        if name == "cybercity_inner_13_warehouse_floor":
            for identifier, label, expected in (
                ("barrel_s", "Warehouse service drum", "Warehouse dark drum enamel"),
                ("stair_e", "stair_e tread nosing", "Warehouse worn stair marking"),
            ):
                fixture = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                               if nodes[index]["name"] == label)
                primitive, = data["meshes"][fixture["mesh"]]["primitives"]
                assert data["materials"][primitive["material"]]["name"] == expected
            _, selected = fixtures(name)
            cargo_cases = [identifier for identifier, kind in selected.items() if kind == "crate"]
            assert cargo_cases
            for identifier in cargo_cases:
                index, = groups[f"Occludable_{identifier}"]
                assert nodes[index]["name"].startswith("Warehouse freight case")
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][nodes[index]["mesh"]]["primitives"]}
                assert "Original warehouse worktop artwork" in materials, identifier
            for shelf in ("shelf_n1", "shelf_n2", "shelf_n3", "shelf_n4", "shelf_mid",
                          "shelf_w", "west_shelf", "south_shelf"):
                cargo = [nodes[index] for index in groups[f"Occludable_{shelf}"]
                         if nodes[index]["name"].startswith("Warehouse rack cargo case")]
                assert len(cargo) >= 6, shelf
                assert any(
                    data["materials"][part["material"]]["name"] == "Original warehouse worktop artwork"
                    for case in cargo for part in data["meshes"][case["mesh"]]["primitives"]
                ), shelf
            for bench in ("bench_mid", "bench_e", "bench_w", "bench_sw"):
                top = next(nodes[index] for index in groups[f"Occludable_{bench}"]
                           if nodes[index]["name"].startswith("Workbench steel top"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original warehouse worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), bench
        if name.endswith("_detention_block"):
            is_wasteland = name.startswith("wasteland_")
            fronts = ("cells_n_front", "cells_s_front") if is_wasteland else (
                "north_cells_front", "south_cells_front",
            )
            for identifier in fronts:
                index, = groups[f"Occludable_{identifier}"]
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][nodes[index]["mesh"]]["primitives"]}
                expected = "Wasteland cell oxidized steel" if is_wasteland else "Interior service steel"
                assert expected in materials, identifier
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind == "bed":
                    index, = groups[f"Occludable_{identifier}"]
                    assert any(
                        data["materials"][part["material"]]["name"] == "Original detention block surface artwork"
                        for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                    ), identifier
                if kind not in {"table", "workbench"}:
                    continue
                label = "Workbench steel top" if kind == "workbench" else f"{identifier} worktop"
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"].startswith(label))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original detention block surface artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
        if name.endswith("_bunker_command_post"):
            for identifier in ("west_crates", "east_crates", "south_crates_w", "south_crates_e"):
                index, = groups[f"Occludable_{identifier}"]
                crate = nodes[index]
                assert crate["name"].startswith("Bunker olive crate pair")
                materials = {data["materials"][part["material"]]["name"]
                             for part in data["meshes"][crate["mesh"]]["primitives"]}
                assert {"Bunker olive crate enamel", "Original bunker worktop artwork"} <= materials
            for identifier, label in (
                ("central_table", "Operations table armor rim"), ("west_desk", "Command workstation desk"),
                ("east_desk", "Command workstation desk"), ("sw_table", "sw_table worktop"),
            ):
                top = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                           if nodes[index]["name"].startswith(label))
                assert any(
                    data["materials"][part["material"]]["name"] == "Bunker dark furniture steel"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), identifier
            tops = [nodes[index] for index in groups["Occludable_command_console"]
                    if nodes[index]["name"].startswith(("Command workstation desk", "Command map display",
                                                         "Command input bank"))]
            assert len(tops) == 4
            for top in tops:
                assert any(
                    data["materials"][part["material"]]["name"] == "Original bunker worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), top["name"]
        if name.endswith("_looted_vault"):
            core = [nodes[index]["name"] for index in groups["Occludable_core"]]
            assert sum(part.startswith("Vault lid hinge barrel") for part in core) == 4
            assert "Vault handwheel raised collar" in core
            plate = next(nodes[index] for index in groups["Occludable_core"]
                         if nodes[index]["name"] == "Vault locking plate")
            assert any(
                data["materials"][part["material"]]["name"] == "Original vault worktop artwork"
                for part in data["meshes"][plate["mesh"]]["primitives"]
            )
            for identifier in ("table_nw", "table_ne", "table_sw", "table_se"):
                parts = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
                assert sum(part.startswith("Vault display cabinet corner guard") for part in parts) == 4
                tray = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                            if nodes[index]["name"].startswith("Vault display tray"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original vault worktop artwork"
                    for part in data["meshes"][tray["mesh"]]["primitives"]
                ), identifier
            for side in ("nw", "ne", "sw", "se"):
                caps = [nodes[index] for index in groups[f"Occludable_vault_wall_{side}"]
                        if nodes[index]["name"].startswith("Vault ring armor cap")]
                skirting = [nodes[index] for index in groups[f"Occludable_vault_wall_{side}"]
                            if nodes[index]["name"].startswith("Vault ring steel skirting")]
                assert len(skirting) >= 4
                assert len(caps) == 4
                for cap in caps:
                    top, = [part for part in data["meshes"][cap["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original Wasteland wall top artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
        if name.endswith("_detention_block"):
            _, selected = fixtures(name)
            fronts = [identifier for identifier, kind in selected.items() if kind == "cell_front"]
            assert len(fronts) == 2
            for identifier in fronts:
                front, = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                          if nodes[index]["name"] == "Detention cell frontage"
                          or nodes[index]["name"].startswith("Detention cell frontage.")]
                primitives = data["meshes"][front["mesh"]]["primitives"]
                cap, = [part for part in primitives if data["materials"][part["material"]]["name"]
                        == "Original detention block surface artwork"]
                assert "TEXCOORD_0" in cap["attributes"]
                bounds = data["accessors"][cap["attributes"]["POSITION"]]
                floor_height = front.get("translation", (0, 0, 0))[1]
                assert bounds["min"][1] + floor_height < .25
                assert bounds["max"][1] + floor_height > 1.45
        if name.endswith("_collapsed_tunnel"):
            _, selected = fixtures(name)
            for identifier, kind in selected.items():
                if kind not in {"partition", "rubble"}:
                    continue
                parts = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
                if kind == "rubble":
                    assert sum(part["name"].startswith("Tunnel exposed slab reinforcement") for part in parts) == 3
                slab = next(part for part in parts if part["name"] == identifier)
                materials = {data["materials"][primitive["material"]]["name"]
                             for primitive in data["meshes"][slab["mesh"]]["primitives"]}
                assert materials == {"Wasteland aged concrete", "Original tunnel slab artwork"}
        if name.endswith("_maintenance_depot"):
            for bench in ("nw_workbench", "ne_workbench", "middle_workbench", "east_s_workbench"):
                top = next(nodes[index] for index in groups[f"Occludable_{bench}"]
                           if nodes[index]["name"].startswith("Workbench steel top"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original maintenance depot worktop artwork"
                    for part in data["meshes"][top["mesh"]]["primitives"]
                ), bench
            for identifier in ("west_pit_n", "west_pit_s"):
                pit = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
                assert sum(part.startswith("Inspection pit drain grate bar") for part in pit) == 9
                assert sum(part.startswith("Inspection pit curb joint") for part in pit) == 6
                for label, material_name in (
                    ("Inspection pit curb warning strip", "Depot worn yellow paint"),
                    ("Inspection pit drain grate bar", "Depot dark inspection steel"),
                ):
                    mesh = next(nodes[index]["mesh"] for index in groups[f"Occludable_{identifier}"]
                                if nodes[index]["name"].startswith(label))
                    material = data["materials"][data["meshes"][mesh]["primitives"][0]["material"]]
                    assert material["name"] == material_name
                    assert max(material["pbrMetallicRoughness"]["baseColorFactor"][:3]) < .3
                    assert not any(material.get("emissiveFactor", ()))
            for identifier in ("east_machine_n", "east_machine_s"):
                machine = [nodes[index]["name"] for index in groups[f"Occludable_{identifier}"]]
                assert sum(part.startswith("Depot machine bed crossmember") for part in machine) == 3
                plates = [nodes[index] for index in groups[f"Occludable_{identifier}"]
                          if nodes[index]["name"].startswith("Depot carriage inspection plate")]
                assert len(plates) == 3
                for plate in plates:
                    assert any(
                        data["materials"][part["material"]]["name"] == "Original maintenance depot worktop artwork"
                        for part in data["meshes"][plate["mesh"]]["primitives"]
                    ), identifier
        if name.endswith("_bunker_command_post"):
            for side in ("w", "e"):
                wall_parts = [nodes[index]["name"]
                              for index in groups[f"Occludable_central_wall_{side}"]]
                assert sum(part.startswith("Bunker command wall conduit") for part in wall_parts) == 1
                assert sum(part.startswith("Bunker command wall junction") for part in wall_parts) == 3
            table_parts = [nodes[index]["name"] for index in groups["Occludable_central_table"]]
            assert sum(part.startswith("Operations map control display") for part in table_parts) == 2
            assert sum(part.startswith("Operations map command key") for part in table_parts) == 6
            terminal = next(nodes[index] for index in groups["Occludable_command_console"]
                            if nodes[index]["name"].startswith("Bunker upright terminal"))
            primitive, = data["meshes"][terminal["mesh"]]["primitives"]
            assert data["materials"][primitive["material"]]["name"] == "Bunker dim terminal glass"
        if name.endswith("_apartment_shelter"):
            for identifier in ("bed_ne1", "bed_ne2", "bed_ne3"):
                blanket = next(nodes[index] for index in groups[f"Occludable_{identifier}"]
                               if nodes[index]["name"].startswith("Shelter folded blanket"))
                assert any(
                    data["materials"][part["material"]]["name"] == "Original shelter surface artwork"
                    for part in data["meshes"][blanket["mesh"]]["primitives"]
                ), identifier
            worktops = [nodes[index] for index in groups["Occludable_north_kitchen"]
                        if nodes[index]["name"].startswith("Shelter kitchen worktop")]
            assert len(worktops) == 2
            for worktop in worktops:
                assert any(
                    data["materials"][part["material"]]["name"] == "Original shelter surface artwork"
                    for part in data["meshes"][worktop["mesh"]]["primitives"]
                )
            sofa_index, = groups["Occludable_sofa_center"]
            sofa = data["meshes"][nodes[sofa_index]["mesh"]]
            assert any(
                data["materials"][part["material"]]["name"] == "Original shelter surface artwork"
                for part in sofa["primitives"]
            )
            table_index, = groups["Occludable_table_center"]
            table = nodes[table_index]
            roof = max(data["accessors"][item["attributes"]["POSITION"]]["max"][1]
                       for item in data["meshes"][table["mesh"]]["primitives"])
            assert roof + table["translation"][1] > .85
        if name.endswith("_emergency_medbay"):
            bed_index, = groups["Occludable_bed_center"]
            bed = nodes[bed_index]
            primitives = data["meshes"][bed["mesh"]]["primitives"]
            height = max(data["accessors"][item["attributes"]["POSITION"]]["max"][1]
                         for item in primitives)
            assert height + bed["translation"][1] > 1.4


def test_server_banks_export_as_grouped_cabinets_with_power_indicators():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    for map_name, expected in (
        ("cybercity_inner_05_server_room", 11),
        ("cybercity_inner_15_data_vault", 8),
        ("city_interior_server_room", 15),
        ("wasteland_inner_08_data_relay_room", 7),
        ("wasteland_inner_13_data_relay_room", 7),
    ):
        path = OUTPUT / map_name / "environment.glb"
        if not path.is_file():
            pytest.skip(f"Build {map_name} on E: first")
        with path.open("rb") as glb:
            size = struct.unpack("<4sIII4s", glb.read(20))[3]
            data = json.loads(glb.read(size))
        nodes = data["nodes"]
        banks = {index for index, node in enumerate(nodes)
                 if node["name"].startswith("Server cabinet bank")}
        assert len(banks) == expected
        assert banks <= {index for node in nodes if node["name"].startswith("Occludable_")
                         for index in node.get("children", [])}
        if map_name.endswith("_data_relay_room"):
            for side in ("west", "east"):
                threshold = next(node for node in nodes if node["name"] == f"Relay {side} doorway threshold")
                assert "mesh" in threshold
                assert threshold["translation"][1] < .02
            core = next(node for node in nodes if node["name"] == "Occludable_relay_core")
            array, = [nodes[index] for index in core["children"]
                      if nodes[index]["name"] == "Wasteland relay processor array"]
            assert any(
                data["materials"][part["material"]]["name"] == "Original relay room worktop artwork"
                for part in data["meshes"][array["mesh"]]["primitives"]
            )
            cooling, = [nodes[index] for index in core["children"]
                        if nodes[index]["name"] == "Relay processor heatsinks"]
            assert len(data["meshes"][cooling["mesh"]]["primitives"]) == 2
            harness, = [nodes[index] for index in core["children"]
                        if nodes[index]["name"] == "Relay cable harness"]
            assert len(data["meshes"][harness["mesh"]]["primitives"]) == 1
            workstations = {
                node["name"] for node in nodes
                if any(nodes[index]["name"].startswith("Relay service workstation")
                       for index in node.get("children", []))
            }
            assert workstations == {f"Occludable_{identifier}" for identifier in (
                "west_desk", "east_desk", "south_e_desk", "south_w_desk", "south_console",
            )}
            for workstation in (node for node in nodes if node["name"] in workstations):
                index, = workstation["children"]
                primitives = data["meshes"][nodes[index]["mesh"]]["primitives"]
                assert any(
                    data["materials"][part["material"]]["name"] == "Original relay room worktop artwork"
                    for part in primitives
                ), workstation["name"]
        if map_name.endswith("_data_relay_room"):
            _, selected = fixtures(map_name)
            roots = {node["name"]: node for node in nodes}
            for identifier, kind in selected.items():
                if kind != "partition":
                    continue
                group = roots[f"Occludable_{identifier}"]
                assert any(nodes[index]["name"].startswith("Relay partition kickplate")
                           for index in group["children"])
        for index in banks:
            parts = data["meshes"][nodes[index]["mesh"]]["primitives"]
            materials = {data["materials"][part["material"]]["name"] for part in parts}
            assert "Server bank graphite" in materials
            assert materials & {"Terminal display", "Console low-light display"}
            if map_name.endswith("_data_relay_room"):
                assert "Relay oxidized cabinet frame" in materials
                assert "Interior service steel" not in materials
                lid, = [part for part in parts if data["materials"][part["material"]]["name"]
                        == "Original Wasteland wall top artwork"]
                assert "TEXCOORD_0" in lid["attributes"]
                assert len(parts) == 4
                roof = max(data["accessors"][part["attributes"]["POSITION"]]["max"][1]
                           for part in parts)
                assert roof + nodes[index]["translation"][1] > 1.85


def test_clinic_and_shelter_plumbing_is_exported_as_geometry():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    parts = {
        "bath_sink": "Washbasin bowl", "bath_shower": "Shower head",
        "bath_tub": "Tub basin inset", "bath_toilet": "Toilet cistern", "stove": "Stove burner",
    }
    maps = {
        "cybercity_inner_04_medical_clinic": 2,
        "cybercity_inner_02_safehouse": 3,
        **{f"wasteland_inner_{index}_{family}": count for family, variants, count in (
            ("apartment_shelter", ("07", "12"), 3),
            ("ruined_clinic", ("03", "08"), 2),
            ("abandoned_safehouse", ("01", "06"), 4),
        ) for index in variants},
    }
    for name, expected in maps.items():
        path = (catalogue_environment(name) if name.startswith("wasteland_inner_")
                else OUTPUT / name / "environment.glb")
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as glb:
            size = struct.unpack("<4sIII4s", glb.read(20))[3]
            data = json.loads(glb.read(size))
        nodes = data["nodes"]
        groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
        if name.endswith("_ruined_clinic"):
            reception_index, = groups["Occludable_reception"]
            reception = data["meshes"][nodes[reception_index]["mesh"]]
            assert any(
                data["materials"][part["material"]]["name"] == "Original ruined clinic surface artwork"
                for part in reception["primitives"]
            ), name
        _, selected = fixtures(name)
        if name.endswith("_abandoned_safehouse"):
            stove_parts = [nodes[index]["name"] for index in groups["Occludable_kitchen_nw"]]
            for label, count in (("Stove oven door", 1), ("Stove oven handle", 1),
                                 ("Stove control knob", 4), ("Stove burner grate", 6)):
                assert sum(part.startswith(label) for part in stove_parts) == count, name
            seat_parts = [nodes[index]["name"] for index in groups["Occludable_sofa_nw"]]
            for label, count in (("foot", 4), ("armrest", 2), ("seat cushion", 3), ("back cushion", 3)):
                assert sum(part.startswith(f"sofa_nw {label}") for part in seat_parts) == count, name
            for wall, openings in (("north_wall", 4), ("south_wall", 3)):
                frames = [nodes[index] for index in groups[f"Occludable_{wall}"]
                          if nodes[index]["name"].startswith("Boarded opening recess")]
                assert len(frames) == openings
                for frame in frames:
                    top, = [part for part in data["meshes"][frame["mesh"]]["primitives"]
                            if data["materials"][part["material"]]["name"] == "Original Wasteland wall top artwork"]
                    assert "TEXCOORD_0" in top["attributes"]
            for identifier, kind in selected.items():
                if kind not in {"bed", "table", "sofa"}:
                    continue
                assert any(
                    data["materials"][part["material"]]["name"] == "Original abandoned safehouse surface artwork"
                    for index in groups[f"Occludable_{identifier}"]
                    for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                ), identifier
        modeled = {identifier: parts[kind] for identifier, kind in selected.items() if kind in parts}
        if name.endswith("_ruined_clinic"):
            beds = [identifier for identifier, kind in selected.items() if kind == "bed"]
            assert len(beds) == 8
            for identifier in beds:
                index, = groups[f"Occludable_{identifier}"]
                assert any(
                    data["materials"][part["material"]]["name"] == "Original ruined clinic surface artwork"
                    for part in data["meshes"][nodes[index]["mesh"]]["primitives"]
                ), identifier
        assert len(modeled) == expected, name
        for identifier, part in modeled.items():
            assert any(nodes[index]["name"].startswith(part)
                       for index in groups[f"Occludable_{identifier}"])



def test_penthouse_atrium_has_physical_recess_in_export():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    path = OUTPUT / "cybercity_inner_10_penthouse_atrium/environment.glb"
    if not path.is_file():
        pytest.skip("Build Penthouse Atrium 10 on E: first")
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = {node["name"]: node for node in data["nodes"]}
    assert "Occludable_central_void" not in nodes
    for label, low, high in (
        ("Atrium upper floor", -.025, -.025),
        ("Atrium recessed level", -1.85, -1.85),
        ("Atrium shaft sides", -1.85, -.025),
    ):
        mesh = data["meshes"][nodes[label]["mesh"]]
        accessor = data["accessors"][mesh["primitives"][0]["attributes"]["POSITION"]]
        assert (accessor["min"][1], accessor["max"][1]) == pytest.approx((low,high))


def test_extended_interior_partitions_use_worn_steel():
    import json
    import struct

    import pytest
    from interior_batch import OUTPUT

    for name in (
        "city_interior_safehouse", "city_interior_cyber_cafe", "city_industrial_service_tunnel",
        "cybercity_inner_05_server_room", "city_interior_penthouse_atrium",
        "cybercity_inner_10_penthouse_atrium",
        "cybercity_inner_13_warehouse_floor", "cybercity_inner_12_maintenance_tunnel",
        "cybercity_inner_14_detention_block",
        "city_interior_police_records", "cybercity_inner_08_police_records",
        "city_interior_control_center", "cybercity_inner_01_control_center",
        "cybercity_inner_03_research_lab", "cybercity_inner_06_blacksite_lab",
        "cybercity_inner_02_safehouse", "cybercity_inner_04_medical_clinic",
        "cybercity_inner_11_cyber_cafe", "city_interior_command_deck",
        "city_interior_corporate_lobby", "cybercity_inner_07_corporate_lobby",
        "city_interior_server_room", "city_industrial_data_vault", "cybercity_inner_15_data_vault",
    ):
        path = OUTPUT / name / "environment.glb"
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as glb:
            size = struct.unpack("<4sIII4s", glb.read(20))[3]
            data = json.loads(glb.read(size))
        nodes = {node["name"]: node for node in data["nodes"]}
        _, selected = fixtures(name)
        if name.endswith("_cyber_cafe"):
            consoles = [identifier for identifier, kind in selected.items() if kind == "console"]
            assert consoles
            for identifier in consoles:
                group = nodes[f"Occludable_{identifier}"]
                parts = {data["nodes"][index]["name"] for index in group["children"]}
                assert {f"{identifier} monitor foot", f"{identifier} monitor stand"} <= parts
            for identifier, kind in selected.items():
                if kind not in {"table", "console"}:
                    continue
                desktop = nodes[f"{identifier} worktop"]
                surfaces = data["meshes"][desktop["mesh"]]["primitives"]
                assert {data["materials"][surface["material"]]["name"] for surface in surfaces} == {
                    "Brushed equipment worktop", "Original cafe worktop artwork",
                }
        partitions = [identifier for identifier, kind in selected.items() if kind == "partition"]
        assert partitions, name
        for identifier in partitions:
            mesh = data["meshes"][nodes[identifier]["mesh"]]
            assert any(
                "TEXCOORD_0" in part["attributes"]
                and data["materials"][part["material"]]["name"] == "Wall269 worn steel PBR"
                for part in mesh["primitives"]
            ), (name, identifier)


def test_steel_partition_tops_export_with_textures():
    import json
    import struct

    import pytest
    for name in INTERIORS:
        if name.endswith(AGED_CONCRETE_INTERIORS):
            continue
        _, selected = fixtures(name)
        partitions = [identifier for identifier, kind in selected.items() if kind == "partition"]
        if not partitions:
            continue
        path = catalogue_environment(name)
        if not path.is_file():
            pytest.skip(f"Build {name} on E: first")
        with path.open("rb") as stream:
            length = struct.unpack("<4sIII4s", stream.read(20))[3]
            data = json.loads(stream.read(length))
        nodes = {node["name"]: node for node in data["nodes"]}
        projected = name.endswith(("_service_tunnel", "_maintenance_tunnel", "_data_vault")) or (
            name == "city_transit_metro_interchange"
        )
        finish = "Original industrial wall top artwork" if projected else "Original interior wall top artwork"
        if name.endswith("_penthouse_atrium"):
            finish = "Original penthouse worktop artwork"
        if name == "city_industrial_data_vault":
            banks = [node for node in nodes.values() if node["name"].startswith("Server cabinet bank")]
            assert banks
            for bank in banks:
                lid, = [part for part in data["meshes"][bank["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == finish]
                assert "TEXCOORD_0" in lid["attributes"]
        for identifier in partitions:
            mesh = data["meshes"][nodes[identifier]["mesh"]]
            top, = (
                part for part in mesh["primitives"]
                if data["materials"][part["material"]]["name"] == finish
            )
            assert "TEXCOORD_0" in top["attributes"]
            assert "baseColorTexture" in data["materials"][top["material"]]["pbrMetallicRoughness"]
            if name.endswith("_apartment_block"):
                plaster, = [data["materials"][part["material"]] for part in mesh["primitives"]
                            if data["materials"][part["material"]]["name"] == "Residential worn plaster"]
                assert "normalTexture" in plaster

            if name == "city_industrial_data_vault" and identifier.startswith("north_barrier_"):
                group = nodes[f"Occludable_{identifier}"]
                crest, = [data["nodes"][index] for index in group["children"]
                          if data["nodes"][index]["name"].startswith("Vault barrier armored crest")]
                top, = [part for part in data["meshes"][crest["mesh"]]["primitives"]
                        if data["materials"][part["material"]]["name"] == finish]
                assert "TEXCOORD_0" in top["attributes"]


def test_console_uses_separate_metal_worktop_and_recessed_display():
    import json
    import struct

    from interior_batch import OUTPUT

    path = OUTPUT / "city_industrial_service_tunnel" / "environment.glb"
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
    nodes = {node["name"]: node for node in data["nodes"]}
    terminal = "southeast_terminal"
    root = nodes[f"Occludable_{terminal}"]
    parts = [data["nodes"][index]["name"] for index in root["children"]]
    assert f"{terminal} display bezel" in parts
    assert sum(name.startswith(f"{terminal} control key") for name in parts) == 4
    for label, expected in (
        ("worktop", "Brushed equipment worktop"), ("display", "Console low-light display"),
    ):
        mesh = data["meshes"][nodes[f"{terminal} {label}"]["mesh"]]
        material = data["materials"][mesh["primitives"][0]["material"]]
        assert material["name"] == expected
        assert max(material.get("emissiveFactor", [0])) < .25


def test_service_tunnel_decor_is_exported_without_tactical_obstacles():
    import json
    import struct

    from interior_batch import MAPS, OUTPUT, decorative_fixtures

    name = "city_industrial_service_tunnel"
    decor = {row["id"] for row in decorative_fixtures(name)}
    assert len(decor) == 3
    tactical = json.loads((MAPS / f"{name}.walls.json").read_text())
    assert decor.isdisjoint(row["id"] for row in tactical["walls"])
    with (OUTPUT / name / "environment.glb").open("rb") as model:
        size = struct.unpack("<4sIII4s", model.read(20))[3]
        nodes = json.loads(model.read(size))["nodes"]
    groups = {node["name"]: node["children"] for node in nodes if node.get("children")}
    for identifier in decor:
        children = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
        assert sum("mesh" in child for child in children) == 2

    survey = json.loads((MAPS / f"{name}.wall-traces.json").read_text())
    grates = {row["id"] for row in survey["walls"]
              if row.get("kind") == "floor_detail" and row.get("collision") is False}
    assert len(grates) == 3
    floor_details = {row["id"] for row in tactical["walls"]
                     if row["kind"] == "floor_detail" and not row["blocks_sight"]}
    assert grates <= floor_details
    for identifier in grates:
        children = [nodes[index] for index in groups[f"Occludable_{identifier}"]]
        bars = [node for node in children if node["name"].startswith("Drain grate bar")]
        assert len(bars) == 10
        assert all(node["translation"][1] < .02 for node in bars)


def test_penthouse_ripple_exports_only_a_local_scale_animation():
    import json
    import struct

    from interior_batch import OUTPUT

    path = OUTPUT / "city_interior_penthouse_atrium" / "environment.glb"
    with path.open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
        binary_size, _ = struct.unpack("<I4s", glb.read(8))
        binary = glb.read(binary_size)
    animation = next(clip for clip in data["animations"] if clip["name"] == "AtriumWaterRipple")
    channel, = animation["channels"]
    target = channel["target"]
    assert target["path"] == "scale"
    assert data["nodes"][target["node"]]["name"] == "center_fountain ripple"
    sampler = animation["samplers"][channel["sampler"]]
    values = data["accessors"][sampler["output"]]
    view = data["bufferViews"][values["bufferView"]]
    offset = view.get("byteOffset", 0) + values.get("byteOffset", 0)
    scales = [struct.unpack_from("<3f", binary, offset+index*12)[0] for index in range(values["count"])]
    assert min(scales) < 1.0 < max(scales)
