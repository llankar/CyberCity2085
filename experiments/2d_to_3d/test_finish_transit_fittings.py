from types import SimpleNamespace

import pytest

from finish_transit_fittings import CAFE_CABINETS, CONTROL_RACKS, PENTHOUSE_FITTINGS, finish
from finish_transit_fittings import finish_maintenance_conduits, finish_signal_panels, finish_warehouse_storage


def test_maintenance_conduit_material_does_not_change_wall_caps():
    steel = {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}
    doc = {
        "materials": [
            {"name": "Wall269 worn steel PBR", "pbrMetallicRoughness": steel},
            {"name": "Tunnel aged conduit steel"},
            {"name": "Partition cap"},
        ],
        "nodes": [{"name": name, "mesh": index} for index, name in enumerate(
            ("center_pipe", "center_pipe bolted coupling", "unrelated wall cap"))],
        "meshes": [{"primitives": [{"material": material, "attributes": {"TEXCOORD_0": 0}}]}
                   for material in (1, 2, 2)],
    }

    assert finish_maintenance_conduits(SimpleNamespace(doc=doc)) == 2
    assert [mesh["primitives"][0]["material"] for mesh in doc["meshes"]] == [3, 4, 2]
    assert doc["materials"][3]["pbrMetallicRoughness"]["baseColorTexture"] == steel["baseColorTexture"]


@pytest.mark.parametrize(("profile", "cabinets"), [
    ("cafe", CAFE_CABINETS),
    ("inner-cafe", {"north_server"}),
    ("inner-penthouse", PENTHOUSE_FITTINGS),
])
def test_cafe_weathering_only_changes_selected_cabinet_shells(profile, cabinets):
    materials = [
        {"name": "Wall269 worn steel PBR", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}},
        {"name": "Cabinet worn enamel", "pbrMetallicRoughness": {"baseColorFactor": [.1, .2, .3, 1]}},
        {"name": "Terminal display"},
    ]
    names = [*sorted(cabinets), "another cabinet"]
    doc = {
        "materials": materials,
        "nodes": [{"name": name, "mesh": index} for index, name in enumerate(names)],
        "meshes": [{"primitives": [
            {"material": 1, "attributes": {"TEXCOORD_0": 0}},
            {"material": 2, "attributes": {"TEXCOORD_0": 0}},
        ]} for _ in names],
    }

    assert finish(SimpleNamespace(doc=doc), profile) == len(cabinets)
    assert [mesh["primitives"][0]["material"] for mesh in doc["meshes"]] == [3] * len(cabinets) + [1]
    assert all(mesh["primitives"][1]["material"] == 2 for mesh in doc["meshes"])
    assert materials[3]["pbrMetallicRoughness"]["baseColorTexture"] == {"index": 0}


@pytest.mark.parametrize(("profile", "map_id", "enamel"), [
    ("inner-control-racks", "", [.42, .47, .49, 1]),
    ("interior-racks", "city_interior_police_records", [.45, .40, .32, 1]),
])
def test_control_rack_material_stays_local_to_the_rack_meshes(profile, map_id, enamel):
    materials = [
        {"name": "Wall269 worn steel PBR", "pbrMetallicRoughness": {
            "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}},
        {"name": "Equipment enamel", "pbrMetallicRoughness": {"baseColorFactor": [.05, .21, .28, 1]}},
        {"name": "Interior service steel", "pbrMetallicRoughness": {"baseColorFactor": [.13, .19, .22, 1]}},
        {"name": "Archive paper spine label"},
    ]
    names = [*sorted(CONTROL_RACKS), "Nearby equipment"]
    doc = {
        "materials": materials,
        "nodes": [{"name": name, "mesh": index} for index, name in enumerate(names)],
        "meshes": [{"primitives": [
            {"material": slot, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}}
            for slot in (1, 2, 3)
        ]} for _ in names],
    }

    assert finish(SimpleNamespace(doc=doc), profile, map_id) == 6
    assert [[part["material"] for part in mesh["primitives"]] for mesh in doc["meshes"]] == [[4, 5, 3]] * 3 + [[1, 2, 3]]
    assert materials[4]["pbrMetallicRoughness"]["baseColorTexture"] == {"index": 0}
    assert materials[4]["pbrMetallicRoughness"]["baseColorFactor"] == enamel


def test_blacksite_worktop_finish_preserves_original_artwork(monkeypatch):
    import finish_wasteland_surfaces

    monkeypatch.setattr(finish_wasteland_surfaces, "add_surface_wear", lambda *args: 3)
    doc = {
        "materials": [
            {"name": "Wall269 worn steel PBR", "pbrMetallicRoughness": {
                "baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}},
            {"name": "Brushed equipment worktop", "pbrMetallicRoughness": {"baseColorFactor": [.1, .2, .3, 1]}},
            {"name": "Original Blacksite worktop artwork"},
        ],
        "meshes": [{"primitives": [
            {"material": 1, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}},
            {"material": 2, "attributes": {"POSITION": 3, "TEXCOORD_0": 4}},
        ]}],
    }

    assert finish(SimpleNamespace(doc=doc), "blacksite-worktops") == 1
    worktop, artwork = doc["meshes"][0]["primitives"]
    assert worktop == {"material": 3, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}}
    assert artwork["material"] == 2
    assert doc["materials"][3]["pbrMetallicRoughness"]["baseColorTexture"] == {"index": 3}


def test_warehouse_storage_separates_rack_and_case_finishes(monkeypatch):
    import finish_wasteland_surfaces

    monkeypatch.setattr(finish_wasteland_surfaces, "add_surface_wear", lambda *args: 1)
    names = ["Warehouse pallet rack", "Warehouse rack cargo case.001", "Actual wall cap"]
    doc = {
        "nodes": [{"name": name, "mesh": index} for index, name in enumerate(names)],
        "materials": [
            {"name": "Wall269 worn steel PBR", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}},
            {"name": "Partition cap"}, {"name": "Rail steel"}, {"name": "Original warehouse worktop artwork"},
        ],
        "meshes": [{"primitives": [
            {"material": slot, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}}
            for slot in slots
        ]} for slots in ((1, 2), (1, 3), (1,))],
    }

    assert finish_warehouse_storage(SimpleNamespace(doc=doc)) == 3
    assert [[p["material"] for p in mesh["primitives"]] for mesh in doc["meshes"]] == [[4, 5], [7, 3], [1]]


@pytest.mark.parametrize(("map_id", "prefix"), [
    ("city_transit_train_tunnel", "Trackside signal cabinet"),
    ("city_transit_metro_interchange", "Metro column maintenance panel"),
])
def test_signal_enamel_preserves_displays_and_nearby_geometry(map_id, prefix):
    doc = {
        "materials": [{"name": "Partition cap weathered", "pbrMetallicRoughness": {}},
                      {"name": "Terminal display"}],
        "nodes": [{"name": prefix, "mesh": 0}, {"name": "Nearby cabinet", "mesh": 1}],
        "meshes": [{"primitives": [
            {"material": 0, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}},
            {"material": 1, "attributes": {"POSITION": 3}},
        ]} for _ in range(2)],
        "bufferViews": [], "textures": [], "images": [],
    }
    assert finish_signal_panels(SimpleNamespace(doc=doc, bin=bytearray()), map_id) == 1
    panel, display = doc["meshes"][0]["primitives"]
    assert panel == {"material": 2, "attributes": {"POSITION": 1, "TEXCOORD_0": 2}}
    assert display["material"] == 1 and doc["meshes"][1]["primitives"][0]["material"] == 0
    assert len(doc["images"]) == 1
