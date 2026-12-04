from copy import deepcopy

import pytest
from PIL import Image

from finish_convoy_trucks import PROFILES, finish_trucks, grade_paint
from glb_document import Glb
from portable_catalogue import LAB


def test_truck_grade_preserves_glass_tires_and_steel():
    pixels = [(100, 88, 52), (42, 84, 125), (13, 12, 10), (110, 110, 110)]
    atlas = Image.new("RGB", (4, 1))
    atlas.putdata(pixels)
    colors = [grade_paint(atlas, profile) for profile in PROFILES.values()]
    assert len({image.getpixel((0, 0)) for image in colors}) == len(PROFILES)
    for image in colors:
        assert [image.getpixel((i, 0)) for i in range(1, 4)] == pixels[1:]


def test_grade_changes_only_four_truck_albedo_images():
    path = LAB / "current-catalogue/maps_3d/wasteland_outdoor_11_convoy_crossing.glb"
    if not path.is_file():
        pytest.skip("External Convoy Crossing GLB is unavailable")
    model = Glb(path)
    original = deepcopy(model.doc)
    binary = bytes(model.bin)
    changed = set(finish_trucks(model).values())
    assert len(changed) == 4
    for section in original.keys() - {"bufferViews", "images"}:
        assert model.doc[section] == original[section]
    assert bytes(model.bin[:len(binary)]) == binary
    before_views = original["bufferViews"]
    after_views = model.doc["bufferViews"]
    assert {
        i for i, image in enumerate(model.doc["images"])
        if after_views[image["bufferView"]] != before_views[original["images"][i]["bufferView"]]
    } == changed
