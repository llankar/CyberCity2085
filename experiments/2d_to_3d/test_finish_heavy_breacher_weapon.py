from copy import deepcopy

import pytest
from PIL import Image

from finish_heavy_breacher_weapon import WEAPONS, finish_weapon, grade_weapon
from glb_document import Glb
from portable_catalogue import LAB


def test_weapon_grade_lifts_steel_and_keeps_dark_crevices():
    atlas = Image.new("RGB", (4, 1))
    atlas.putdata([(66, 63, 55), (123, 86, 21), (8, 8, 8), (166, 150, 133)])
    output = list(grade_weapon(atlas).getdata())
    assert output[0][0] > 90
    assert output[1:] == [(123, 86, 21), (8, 8, 8), (166, 150, 133)]


@pytest.mark.parametrize("key", WEAPONS)
def test_only_the_weapon_gets_the_new_material(key):
    path = LAB / "current-catalogue/actors_3d/individual" / f"{key}.glb"
    if not path.is_file():
        pytest.skip("External actor GLB is unavailable")
    model = Glb(path)
    original = deepcopy(model.doc)
    binary = bytes(model.bin)
    finish_weapon(model, key)
    assert bytes(model.bin[:len(binary)]) == binary
    for field in ("nodes", "skins", "animations", "accessors"):
        assert model.doc[field] == original[field]
    for field in ("images", "textures", "materials"):
        assert model.doc[field][:-1] == original[field]
    meshes = deepcopy(model.doc["meshes"])
    node, = [node for node in model.doc["nodes"] if node.get("name") == WEAPONS[key][0]]
    weapon, = meshes[node["mesh"]]["primitives"]
    assert weapon["material"] == len(original["materials"])
    weapon["material"] = original["meshes"][node["mesh"]]["primitives"][0]["material"]
    assert meshes == original["meshes"]
