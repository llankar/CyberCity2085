"""Check that staged experimental actors actually use embedded colour textures."""

import json
from pathlib import Path
import struct

import pytest


def test_individual_actor_catalogue_has_embedded_colour_textures():
    lab = Path("E:/CyberCity2085-3d-lab")
    staged = lab / "current-catalogue/actors_3d/individual"
    index = lab / "generated/actor_catalogue/review-catalogue.json"
    if not staged.is_dir() and not index.is_file():
        pytest.skip("Experimental actor catalogue is not installed")

    expected = json.loads(index.read_text(encoding="utf-8"))
    assert expected
    assert set(expected) == {model.stem for model in staged.glob("*.glb")}

    for key in sorted(expected):
        path = staged / f"{key}.glb"
        with path.open("rb") as stream:
            magic, version, size, json_size, chunk_type = struct.unpack("<4s4I", stream.read(20))
            assert (magic, version, size, chunk_type) == (b"glTF", 2, path.stat().st_size, 0x4E4F534A), key
            model = json.loads(stream.read(json_size))
        material_ids = {
            primitive["material"]
            for mesh in model["meshes"]
            for primitive in mesh["primitives"]
            if "material" in primitive
        }
        colour_images = [
            model["images"][model["textures"][slot["index"]]["source"]]
            for material_id in material_ids
            if (slot := model["materials"][material_id].get("pbrMetallicRoughness", {}).get("baseColorTexture"))
        ]
        assert colour_images, key
        assert all(image.get("bufferView") is not None and "uri" not in image for image in colour_images), key
