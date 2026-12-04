"""The experimental selector must cover the complete original map catalogue."""
from hashlib import sha256
import json
from pathlib import Path
import re
import struct

import pytest


def test_shared_catalogue_models_match_original_art_and_wall_traces():
    from collections import defaultdict
    import hashlib

    from catalogue_test_assets import GODOT, catalogue_environment

    maps = GODOT.parents[2] / "assets/maps"
    by_model = defaultdict(list)
    for entry in json.loads((GODOT / "preproduction_catalog.json").read_text()):
        name = entry["map"]
        by_model[catalogue_environment(name)].append(name)
    shared = [names for names in by_model.values() if len(names) > 1]
    assert shared
    for names in shared:
        signatures = set()
        for name in names:
            trace = json.loads((maps / f"{name}.wall-traces.json").read_text(encoding="utf-8"))
            walls = json.loads((maps / f"{name}.walls.json").read_text(encoding="utf-8"))
            artwork = hashlib.sha256((maps / f"{name}.png").read_bytes()).hexdigest()
            signatures.add((artwork, tuple(walls["grid"]), tuple(trace["canvas_size"]),
                            json.dumps(trace["walls"], sort_keys=True)))
        assert len(signatures) == 1, names

from catalogue_test_assets import catalogue_environment, has_mesh
from interior_batch import INTERIORS, MAPS


def test_exported_catalogue_models_are_self_contained():
    from catalogue_test_assets import GODOT

    entries = json.loads((GODOT / "preproduction_catalog.json").read_text())
    models = {catalogue_environment(entry["map"]) for entry in entries}
    if not any(model.is_file() for model in models):
        pytest.skip("Build the experimental catalogue on E: first")
    for model in sorted(models):
        assert model.is_file(), model
        with model.open("rb") as stream:
            magic, version, length, size, kind = struct.unpack("<4sIII4s", stream.read(20))
            assert (magic, version, length, kind) == (b"glTF", 2, model.stat().st_size, b"JSON"), model
            data = json.loads(stream.read(size))
        assert data.get("meshes"), model
        for item in data.get("images", []) + data.get("buffers", []):
            assert not item.get("uri") or item["uri"].startswith("data:"), (model, item["uri"])


def test_portable_index_deduplicates_exports_without_lab_paths():
    from portable_catalogue import portable_catalogue

    if not catalogue_environment("wasteland_city_01_ruined_downtown").is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    maps, assets = portable_catalogue()
    assert len(maps) == 122
    assert len(assets) == len(set(assets.values())) == 92
    source = Path(__file__).resolve().parents[2] / "assets/maps"
    geometry_by_export = {}
    for name, relative_path in maps.items():
        assert re.fullmatch(r"maps_3d/[a-z0-9_]+\.glb", relative_path)
        assert assets[relative_path] == catalogue_environment(name).resolve()
        geometry = json.loads((source / f"{name}.walls.json").read_text(encoding="utf-8"))
        geometry.pop("image")  # Aliases differ in filename, even when their board is identical.
        assert geometry_by_export.setdefault(relative_path, geometry) == geometry, name


def test_staging_uses_only_the_approved_source_and_compact_pair(tmp_path):
    import hashlib
    from portable_catalogue import select_map_exports

    destination = "maps_3d/example.glb"
    source = tmp_path / "source.glb"
    compact = tmp_path / destination
    compact.parent.mkdir()
    source.write_bytes(b"original")
    compact.write_bytes(b"compact")
    assets = {destination: source}
    approvals = {destination: {
        "source": hashlib.sha256(b"original").hexdigest(),
        "optimized": hashlib.sha256(b"compact").hexdigest(),
    }}
    assert select_map_exports(assets, tmp_path, approvals) == {destination: compact}
    compact.write_bytes(b"unreviewed")
    assert select_map_exports(assets, tmp_path, approvals) == assets
    compact.write_bytes(b"compact")
    source.write_bytes(b"rebuilt")
    assert select_map_exports(assets, tmp_path, approvals) == assets
    compact.unlink()
    assert select_map_exports(assets, tmp_path, approvals) == assets


def test_staging_selects_the_waterfront_skiff_water_revision():
    from portable_catalogue import LAB, select_map_exports

    name = "wasteland_city_12_cratered_waterfront"
    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    root = LAB / "current-catalogue"
    assert select_map_exports({key: source}, root, approvals)[key] == root / key


def test_windows_payload_audit_rejects_same_size_asset_corruption(tmp_path, monkeypatch):
    import verify_windows_3d_payload as audit

    destination = "maps_3d/example.glb"
    source = tmp_path / "source.glb"
    source.write_bytes(b"native")
    maps = {"example": destination}
    monkeypatch.setattr(audit, "portable_catalogue", lambda: (maps, {destination: source}))
    monkeypatch.setattr(audit, "portable_actor_exports", dict)
    monkeypatch.setattr(audit, "DONORS", {})
    source_tree = tmp_path / "source"
    monkeypatch.setattr(audit, "REPO", source_tree)
    survey_path = Path("assets/maps/example.walls.json")
    (source_tree / survey_path).parent.mkdir(parents=True)
    (source_tree / survey_path).write_bytes(b"survey")
    (tmp_path / survey_path).parent.mkdir(parents=True)
    (tmp_path / survey_path).write_bytes(b"survey")
    (tmp_path / "maps_3d.json").write_text(json.dumps(maps), encoding="utf-8")
    installed = tmp_path / destination
    installed.parent.mkdir()
    installed.write_bytes(b"native")
    report = audit.verify(tmp_path)
    assert report["map_files"] == 1 and report["wall_surveys"] == 1
    (tmp_path / survey_path).write_bytes(b"broken")
    with pytest.raises(ValueError, match=survey_path.name):
        audit.verify(tmp_path)
    (tmp_path / survey_path).write_bytes(b"survey")
    installed.write_bytes(b"broken")
    with pytest.raises(ValueError, match=destination):
        audit.verify(tmp_path)


def test_selector_contains_a_preview_for_each_original_tactical_map():
    experiment = Path(__file__).resolve().parent
    godot = experiment / "godot"
    maps = experiment.parents[1] / "assets/maps"
    entries = json.loads((godot / "preproduction_catalog.json").read_text())
    originals = {path.name.removesuffix(".wall-traces.json")
                 for path in maps.glob("*.wall-traces.json")
                 if (maps / path.name.replace(".wall-traces.json", ".png")).is_file()}
    assert len(entries) == len(originals) == 122
    assert {entry["map"] for entry in entries} == originals
    for entry in entries:
        assert entry["status"] == "preview", entry["map"]
        assert entry["scene"].startswith("res://"), entry["map"]
        assert (godot / entry["scene"].removeprefix("res://")).is_file(), entry["map"]


def test_production_map_paths_resolve_to_catalogue_stems(monkeypatch):
    from catalogue_test_assets import GODOT
    from game.battle_maps import build_battle_map_catalog

    monkeypatch.chdir(GODOT.parents[2])
    catalogue = json.loads((GODOT / "preproduction_catalog.json").read_text())
    maps = {entry["map"] for entry in catalogue}
    # The handoff sends the original asset path as well as a separate mission selection key.
    assert {Path(entry.path).stem for entry in build_battle_map_catalog()} == maps


def test_production_maps_have_reviewed_geometry_for_the_3d_grid(monkeypatch):
    from catalogue_test_assets import GODOT
    from game.battle_maps import build_battle_map_catalog
    from game.map_geometry import load_map_geometry

    monkeypatch.chdir(GODOT.parents[2])
    for entry in build_battle_map_catalog():
        geometry = load_map_geometry(entry.path)
        assert geometry["reviewed"], entry.path
        assert geometry["method"] == "manual_wall_traces_v1", entry.path
        assert geometry["grid"] == [40, 28], entry.path
        assert geometry["coordinates"] == "texture_top_left", entry.path


def test_identical_map_variants_share_visual_assets():
    experiment = Path(__file__).resolve().parent
    godot = experiment / "godot"
    maps = experiment.parents[1] / "assets/maps"
    catalogue = {entry["map"]: entry["scene"].removeprefix("res://")
                 for entry in json.loads((godot / "preproduction_catalog.json").read_text())}
    canonical_by_folder = {}
    model_by_image = {}
    image_by_model = {}
    for name, scene in catalogue.items():
        image_digest = sha256((maps / f"{name}.png").read_bytes()).digest()
        model = catalogue_environment(name)
        assert model_by_image.setdefault(image_digest, model) == model, name
        assert image_by_model.setdefault(model, image_digest) == image_digest, name
        survey = json.loads((maps / f"{name}.wall-traces.json").read_text())
        folder = re.search(r'^review_folder = "([^"]+)"$', (godot / scene).read_text(), re.MULTILINE)
        if folder:
            canonical = Path(survey.get("same_pixels_as", name)).stem
            assert canonical_by_folder.setdefault(folder[1], canonical) == canonical, name
    for survey_path in maps.glob("*.wall-traces.json"):
        survey = json.loads(survey_path.read_text())
        if "same_pixels_as" not in survey:
            continue
        variant = survey_path.name.removesuffix(".wall-traces.json")
        original = Path(survey["same_pixels_as"]).stem
        base_survey = json.loads((maps / f"{original}.wall-traces.json").read_text())
        assert survey["walls"] == base_survey["walls"], variant
        assert survey["canvas_size"] == base_survey["canvas_size"], variant
        variant_grid = json.loads((maps / f"{variant}.walls.json").read_text())["grid"]
        original_grid = json.loads((maps / f"{original}.walls.json").read_text())["grid"]
        assert variant_grid == original_grid, variant
        assert (maps / f"{variant}.png").read_bytes() == (maps / f"{original}.png").read_bytes(), variant
        assert catalogue[variant] != catalogue[original], variant
        folders = [re.search(r'^review_folder = "([^"]+)"$', (godot / catalogue[name]).read_text(),
                             re.MULTILINE).group(1) for name in (variant, original)]
        assert folders[0] == folders[1], variant
    assert len(model_by_image) == len(image_by_model) == 92


def test_local_catalogue_exports_exist():
    godot = Path(__file__).resolve().parent / "godot"
    entries = json.loads((godot / "preproduction_catalog.json").read_text())
    if not Path("E:/CyberCity2085-3d-lab/generated/phase2").is_dir():
        pytest.skip("Local experimental exports are unavailable")
    missing = [entry["map"] for entry in entries
               if not catalogue_environment(entry["map"]).is_file()]
    assert not missing, missing


def test_non_interior_survey_obstacles_have_exported_geometry():
    godot = Path(__file__).resolve().parent / "godot"
    entries = json.loads((godot / "preproduction_catalog.json").read_text())
    if not Path("E:/CyberCity2085-3d-lab/generated/phase2").is_dir():
        pytest.skip("Local experimental exports are unavailable")
    for entry in entries:
        name = entry["map"]
        if name in INTERIORS:
            continue
        survey = json.loads((MAPS / f"{name}.wall-traces.json").read_text())
        with catalogue_environment(name).open("rb") as model:
            size = struct.unpack("<4sIII4s", model.read(20))[3]
            nodes = json.loads(model.read(size))["nodes"]
        geometry = {node["name"].removeprefix("Occludable_").removeprefix("Floor_")
                    for index, node in enumerate(nodes) if has_mesh(index, nodes)}
        if name == "city_district_apartment_block":
            roof = next(node for node in nodes if node["name"] == "Occludable_northwest_building")
            if any(nodes[index]["name"] == "Northwest rooftop cargo" and has_mesh(index, nodes)
                   for index in roof["children"]):
                geometry.add("northwest_crate")
        expected = {row["id"] for row in survey["walls"] if row.get("kind") != "water"}
        assert expected <= geometry, (name, sorted(expected - geometry))


def test_freeway_feeder_ramps_have_closed_decks():
    model = catalogue_environment("cybercity_street_08_elevated_freeway")
    if not model.is_file():
        pytest.skip("Local freeway export is unavailable")
    with model.open("rb") as stream:
        magic, _, _, size, chunk = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, chunk) == (b"glTF", b"JSON")
        data = json.loads(stream.read(size))
    for label in ("West feeder ramp deck", "East feeder ramp deck"):
        ramp = next(node for node in data["nodes"] if node["name"] == label)
        top, shell = data["meshes"][ramp["mesh"]]["primitives"]
        top_triangles = data["accessors"][top["indices"]]["count"] // 3
        shell_indices = data["accessors"][shell["indices"]]["count"]
        assert shell_indices == 3*top_triangles + 6*(top_triangles+2), label


@pytest.mark.parametrize("street", ("14", "15"))
def test_bridge_deck_and_river_are_separated_in_height(street):
    model = catalogue_environment(f"cybercity_street_{street}_bridge_access")
    if not model.is_file():
        pytest.skip("Local bridge export is unavailable")
    with model.open("rb") as stream:
        magic, _, _, size, chunk = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, chunk) == (b"glTF", b"JSON")
        data = json.loads(stream.read(size))
    nodes = {node["name"]: node for node in data["nodes"]}
    river = nodes["North river surface"]
    suv = nodes["truck_ne textured SUV"]
    river_bounds = [data["accessors"][part["attributes"]["POSITION"]]
                    for part in data["meshes"][river["mesh"]]["primitives"]]
    suv_bounds = [data["accessors"][part["attributes"]["POSITION"]]
                  for part in data["meshes"][suv["mesh"]]["primitives"]]
    # The quarter turn maps the SUV's local +Z to world +X.
    assert suv["rotation"] == pytest.approx((0, 2**-.5, 0, 2**-.5), abs=1e-5)
    assert suv["translation"][0] + suv["scale"][2] * max(
        bound["max"][2] for bound in suv_bounds
    ) < min(bound["min"][0] for bound in river_bounds)
    for label, low, high in (
        ("Bridge pavement and approach", -.025, -.025),
        ("North river surface", -1.35, -1.35),
        ("South river surface", -1.35, -1.35),
        ("North bridge fascia", -1.35, -.025),
        ("South bridge fascia", -1.35, -.025),
        ("North bridge fascia coping", -.037, .041),
        ("South bridge fascia coping", -.037, .041),
    ):
        node = next(node for node in data["nodes"] if node["name"] == label)
        primitives = data["meshes"][node["mesh"]]["primitives"]
        bounds = [data["accessors"][part["attributes"]["POSITION"]] for part in primitives]
        assert (min(bound["min"][1] for bound in bounds),
                max(bound["max"][1] for bound in bounds)) == pytest.approx((low, high))
        if label.endswith(" coping"):
            top, = [part for part in primitives if data["materials"][part["material"]]["name"]
                    == "Original rooftop artwork"]
            assert "TEXCOORD_0" in top["attributes"]
        if label.endswith(" fascia"):
            face, = primitives
            material = data["materials"][face["material"]]
            assert material["name"] == "Bridge weathered concrete"
            assert "baseColorTexture" in material["pbrMetallicRoughness"]
            assert "TEXCOORD_0" in face["attributes"]
            supports = [node for node in data["nodes"]
                        if node["name"].startswith(label+" bearing support")]
            assert len(supports) == 2
            for support in supports:
                assert low < support["translation"][1] < high

@pytest.mark.parametrize("name", ["city_exterior_rooftop_access", "city_rooftop_skybridge_spine"])
def test_rooftop_wall_finish_is_selected_and_preserves_wall_and_deck_geometry(name):
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    root = LAB / "current-catalogue"
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    before, after = Glb(source), Glb(selected)
    for label in ("Rooftop canyon retaining walls", "Rooftop retaining wall coping", "Rooftop deck"):
        original, revised = (
            next(node for node in model.doc["nodes"] if node.get("name") == label)
            for model in (before, after)
        )
        old_parts = before.doc["meshes"][original["mesh"]]["primitives"]
        new_parts = after.doc["meshes"][revised["mesh"]]["primitives"]
        for old, new in zip(old_parts, new_parts, strict=True):
            for attribute in ("POSITION", "NORMAL", "TEXCOORD_0"):
                assert before.values(old["attributes"][attribute]) == after.values(new["attributes"][attribute])
            assert before.values(old["indices"]) == after.values(new["indices"])
            if label == "Rooftop canyon retaining walls":
                finish = after.doc["materials"][new["material"]]
                assert finish["name"] == "Rooftop weathered blue-grey concrete"
                assert finish["pbrMetallicRoughness"]["baseColorFactor"] == pytest.approx((.39, .50, .59, 1))


def test_salt_flat_ground_finish_changes_only_selected_surface_color():
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    name = "wasteland_outdoor_12_salt_flat_ambush"
    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    root = LAB / "current-catalogue"
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    before, after = Glb(source), Glb(selected)
    assert before.bin == after.bin
    ground, = [node for node in before.doc["nodes"] if node.get("name") == "Plane"]
    surface, = before.doc["meshes"][ground["mesh"]]["primitives"]
    material = after.doc["materials"][surface["material"]]["pbrMetallicRoughness"]
    assert material.pop("baseColorFactor") == [.50, .56, .63, 1]
    assert before.doc == after.doc

@pytest.mark.parametrize(("name", "floor_node", "color", "roughness"), [
    ("city_interior_research_lab", "OriginalFloor", [.62, .60, .52, 1], .79),
    ("city_interior_police_records", "Plane", [.49, .55, .63, 1], .88),
    ("city_interior_medical_clinic", "Plane", [.70, .69, .66, 1], .93),
    ("city_interior_control_center", "Plane", [.73, .71, .66, 1], .91),
    ("wasteland_inner_03_ruined_clinic", "Plane", [.63, .64, .62, 1], .92),
    ("wasteland_city_05_scavenger_plaza", "Plane", [.67, .69, .71, 1], .93),
])
def test_floor_finish_preserves_walkable_surface(name, floor_node, color, roughness):
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    root = LAB / "current-catalogue"
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    before, after = Glb(source), Glb(selected)
    parts = []
    for model in (before, after):
        ground, = [node for node in model.doc["nodes"] if node.get("name") == floor_node]
        part, = model.doc["meshes"][ground["mesh"]]["primitives"]
        parts.append(part)
    for attribute in ("POSITION", "NORMAL", "TEXCOORD_0"):
        assert before.values(parts[0]["attributes"][attribute]) == after.values(parts[1]["attributes"][attribute])
    assert before.values(parts[0]["indices"]) == after.values(parts[1]["indices"])
    material = after.doc["materials"][parts[1]["material"]]["pbrMetallicRoughness"]
    assert material["baseColorFactor"] == color
    assert material["roughnessFactor"] == roughness

@pytest.mark.parametrize("name", [
    "wasteland_outdoor_02_ashfield_ruins", "wasteland_inner_03_ruined_clinic",
    "wasteland_inner_06_maintenance_depot",
    "wasteland_inner_01_abandoned_safehouse", "wasteland_inner_10_detention_block",
    "wasteland_inner_09_underground_market", "wasteland_inner_11_emergency_medbay",
    "wasteland_inner_08_data_relay_room", "wasteland_inner_04_bunker_command_post",
    "wasteland_outdoor_01_dust_road_ambush",
    "city_exterior_corporate_plaza",
])
def test_wasteland_surface_finish_preserves_geometry(name):
    from hashlib import file_digest
    from finish_interior_ground import grade_floor
    from finish_wasteland_surfaces import finish_surfaces
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    root = LAB / "current-catalogue"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    if name == "wasteland_inner_10_detention_block":
        source = LAB / "outputs/batched-interiors" / key
        if not source.is_file():
            pytest.skip("Previously approved batched detention block is not installed")
        with source.open("rb") as stream:
            assert file_digest(stream, "sha256").hexdigest() == "46e41b356a805a0afbd39c0ac1a943c4cc9662c7788c7ab62860bd9494ec868a"
    expected, actual = Glb(source), Glb(selected)
    if name == "wasteland_inner_03_ruined_clinic":
        grade_floor(expected, name)
    finish_surfaces(expected, name)
    if name == "wasteland_inner_04_bunker_command_post":
        from finish_wasteland_surfaces import repair_embedded_floor
        from prepare_floor248 import restore_bunker_sandbag_floor

        # The retrofit starts from the saved cabinet revision, including GLB padding.
        expected.bin.extend(b"\0" * (-len(expected.bin) % 4))
        repair_embedded_floor(expected, "Original interior floor", restore_bunker_sandbag_floor)
    appended_wear = name in {
        "wasteland_inner_11_emergency_medbay", "wasteland_outdoor_01_dust_road_ambush",
        "city_exterior_corporate_plaza", "wasteland_inner_08_data_relay_room",
        "wasteland_inner_04_bunker_command_post",
    }
    if appended_wear:
        expected.doc["buffers"][0]["byteLength"] = len(expected.bin)
        expected.bin.extend(b"\0" * (-len(expected.bin) % 4))
    assert actual.doc == expected.doc
    assert actual.bin == expected.bin
    if name in {"wasteland_inner_03_ruined_clinic", "wasteland_inner_06_maintenance_depot"}:
        original = Glb(source)
        for section in ("nodes", "meshes", "accessors", "images", "scenes"):
            assert actual.doc[section] == original.doc[section]
        assert actual.bin == original.bin
    if appended_wear:
        original = Glb(source)
        for section in ("nodes", "accessors", "scenes"):
            assert actual.doc[section] == original.doc[section]
        if name != "wasteland_inner_04_bunker_command_post":
            assert actual.bin[:len(original.bin)] == original.bin
        assert len(actual.doc["images"]) == len(original.doc["images"]) + 1
        if name == "city_exterior_corporate_plaza":
            changed_meshes = []
            for index, (previous, current) in enumerate(zip(original.doc["meshes"], actual.doc["meshes"], strict=True)):
                for before, after in zip(previous["primitives"], current["primitives"], strict=True):
                    assert {**after, "material": before["material"]} == before
                    if before["material"] != after["material"]:
                        changed_meshes.append(index)
                        assert actual.doc["materials"][after["material"]]["name"] == "Corporate Plaza weathered ceramic"
            assert len(set(changed_meshes)) == 6
        else:
            assert actual.doc["meshes"] == original.doc["meshes"]
    if name == "wasteland_inner_01_abandoned_safehouse":
        original = Glb(source).doc
        tub, = [node for node in original["nodes"] if node["name"] == "Tub enamel shell"]
        for index, mesh in enumerate(actual.doc["meshes"]):
            previous = original["meshes"][index]
            if index == tub["mesh"]:
                old_part, = previous["primitives"]
                new_part, = mesh["primitives"]
                assert {**new_part, "material": old_part["material"]} == old_part
            else:
                assert mesh == previous


@pytest.mark.parametrize("name", [
    "city_industrial_power_substation", "city_industrial_service_tunnel",
    "city_rooftop_skybridge_spine", "city_exterior_rooftop_access", "city_district_apartment_block",
    "cybercity_street_07_neon_market_alley", "cybercity_street_08_elevated_freeway",
    "cybercity_street_11_transit_interchange",
])
def test_map_batch_keeps_triangle_count_and_cutaway_groups(name):
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    root = LAB / "current-catalogue"
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    before, after = [Glb(path).doc for path in (source, selected)]

    def stats(document):
        mesh_nodes = [node for node in document["nodes"] if "mesh" in node]
        primitives = [part for node in mesh_nodes for part in document["meshes"][node["mesh"]]["primitives"]]
        index_count = sum(document["accessors"][part["indices"]]["count"] for part in primitives)
        groups = {node["name"] for node in document["nodes"] if node["name"].startswith("Occludable_") and "mesh" not in node}
        return len(mesh_nodes), index_count, groups

    old_nodes, old_indices, old_groups = stats(before)
    new_nodes, new_indices, new_groups = stats(after)
    assert new_nodes < old_nodes
    assert new_indices == old_indices
    assert new_groups == old_groups

def test_neon_market_floor_is_embedded_in_portable_map():
    from glb_document import Glb
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment("city_exterior_neon_market_alley")
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = "maps_3d/city_exterior_neon_market_alley.glb"
    root = LAB / "current-catalogue"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    selected = select_map_exports({key: source}, root, approvals)[key]
    assert selected == root / key
    model = Glb(selected)
    doc = model.doc
    ground, = [node for node in doc["nodes"] if node.get("name") == "Neon Market source pavement"]
    surface, = doc["meshes"][ground["mesh"]]["primitives"]
    positions = doc["accessors"][surface["attributes"]["POSITION"]]
    assert positions["min"] == [-20, -.03, -14]
    assert positions["max"] == [20, -.03, 14]
    assert positions["count"] == 6 and "TEXCOORD_0" in surface["attributes"]
    texture = doc["materials"][surface["material"]]["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    image = doc["images"][doc["textures"][texture]["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    assert model.bin[view["byteOffset"]:view["byteOffset"] + 8] == b"\x89PNG\r\n\x1a\n"


@pytest.mark.parametrize("name", [
    "city_district_holo_square",
    "city_interior_corporate_lobby",
    "city_interior_cyber_cafe",
    "cybercity_inner_11_cyber_cafe",
    "city_interior_penthouse_atrium",
    "cybercity_inner_10_penthouse_atrium",
    "city_district_civic_center",
    "city_district_riot_square",
    "city_exterior_billboard_avenue",
    "city_transit_freight_yard",
    "cybercity_street_05_civic_plaza",
    "cybercity_street_10_civic_plaza",
    "cybercity_street_15_billboard_avenue",
    "wasteland_city_04_flooded_civic_square",
    "city_exterior_elevated_freeway",
    "cybercity_street_03_elevated_freeway",
    "wasteland_city_03_collapsed_overpass",
])
def test_portable_selects_reviewed_urban_surfaces(name):
    from portable_catalogue import LAB, select_map_exports

    source = catalogue_environment(name)
    if not source.is_file():
        pytest.skip("Build the experimental catalogue on E: first")
    key = f"maps_3d/{name}.glb"
    root = LAB / "current-catalogue"
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    assert select_map_exports({key: source}, root, approvals)[key] == root / key
