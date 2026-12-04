from types import SimpleNamespace

import pytest

from finish_transit_fittings import CAFE_CABINETS, PENTHOUSE_FITTINGS, finish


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
