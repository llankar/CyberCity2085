from copy import deepcopy

from finish_penthouse_fountain import fit_nozzle
from glb_document import Glb


def test_nozzle_reuses_housing_transform_and_leaves_water_mesh_alone():
    model = Glb.__new__(Glb)
    model.bin = bytearray()
    model.doc = {
        "nodes": [
            {"name": "center_fountain central jet housing", "mesh": 0, "translation": [0, .38, 1.53]},
            {"name": "center_fountain inset water", "mesh": 1},
        ],
        "meshes": [{}, {}],
        "materials": [{"name": name} for name in
                      ("Console low-light display", "Partition cap", "Rail steel")],
        "accessors": [], "bufferViews": [],
    }
    original = deepcopy(model.doc)

    fit_nozzle(model)

    assert model.doc["nodes"][0] == {**original["nodes"][0], "mesh": 2}
    assert model.doc["nodes"][1] == original["nodes"][1]
    assert model.doc["meshes"][:2] == original["meshes"]
    parts = model.doc["meshes"][2]["primitives"]
    assert {part["material"] for part in parts} == {0, 1, 2}
    assert len(parts) == 3
