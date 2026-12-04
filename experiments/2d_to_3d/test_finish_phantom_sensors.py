from copy import deepcopy

import pytest
from PIL import Image

from finish_phantom_sensors import finish_sensors, sensor_mask
from glb_document import Glb
from portable_catalogue import LAB


def test_sensor_mask_excludes_white_armor_and_dark_hardware():
    atlas = Image.new("RGB", (4, 1))
    atlas.putdata([(18, 220, 245), (210, 216, 225), (10, 52, 70), (155, 94, 29)])
    assert [pixel[0] for pixel in sensor_mask(atlas).getdata()] == [255, 0, 0, 0]


def test_sensor_material_is_scoped_to_phantom_hull():
    source = LAB / "current-catalogue/actors_3d/individual/robot_support.glb"
    if not source.is_file():
        pytest.skip("External Phantom GLB is unavailable")
    model = Glb(source)
    original = deepcopy(model.doc)
    data = bytes(model.bin)
    finish_sensors(model)
    assert bytes(model.bin[:len(data)]) == data
    for key in ("nodes", "animations", "accessors"):
        assert model.doc[key] == original[key]
    changed = [i for i, mesh in enumerate(model.doc["meshes"]) if mesh != original["meshes"][i]]
    hull, = [node for node in original["nodes"] if node.get("name") == "TaxiHull"]
    assert changed == [hull["mesh"]]
    assert model.doc["materials"][:-1] == original["materials"]
    assert model.doc["materials"][-1]["emissiveFactor"] == [.015, .42, .62]
