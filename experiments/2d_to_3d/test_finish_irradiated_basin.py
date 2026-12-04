from copy import deepcopy

import pytest
from PIL import Image

from finish_wasteland_surfaces import finish_irradiated_basin_water, grade_basin_contamination
from glb_document import Glb
from portable_catalogue import LAB


def test_basin_grade_preserves_neutral_ground_and_reduces_green_glare():
    image = Image.new("RGB", (2, 1))
    image.putdata([(90, 90, 85), (155, 225, 28)])
    result = grade_basin_contamination(image)
    assert result.getpixel((0, 0)) == (90, 90, 85)
    assert result.getpixel((1, 0))[1] < 185


def test_irradiated_basin_finish_preserves_pool_and_map_geometry():
    path = LAB / "current-catalogue/maps_3d/wasteland_outdoor_05_irradiated_basin.glb"
    if not path.is_file():
        pytest.skip("External Irradiated Basin GLB is unavailable")
    model = Glb(path)
    index = next(i for i, material in enumerate(model.doc["materials"])
                 if material["name"] == "Irradiated basin water")
    model.doc["materials"][index]["pbrMetallicRoughness"]["roughnessFactor"] = .31
    before = deepcopy(model.doc)
    data = bytes(model.bin)
    finish_irradiated_basin_water(model)
    material = model.doc["materials"][index]["pbrMetallicRoughness"]
    assert material["roughnessFactor"] == .53 and material["metallicFactor"] == .04
    pools = [node for node in model.doc["nodes"] if node.get("name", "").startswith("Irradiated basin pool ")]
    assert len(pools) == 4
    assert all(primitive["material"] == index for pool in pools
               for primitive in model.doc["meshes"][pool["mesh"]]["primitives"])
    def payload(binary, view):
        begin = view.get("byteOffset", 0)
        return binary[begin:begin + view["byteLength"]]

    views = zip(before["bufferViews"], model.doc["bufferViews"], strict=True)
    changed = {i for i, (a, b) in enumerate(views) if payload(data, a) != payload(model.bin, b)}
    assert len(changed) == 2 and changed <= {image["bufferView"] for image in before["images"]}
    before["materials"][index] = model.doc["materials"][index]
    for key in before.keys() - {"buffers", "bufferViews", "images"}:
        assert model.doc[key] == before[key]
