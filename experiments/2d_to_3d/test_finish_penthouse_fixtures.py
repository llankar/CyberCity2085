from finish_penthouse_fixtures import finish_fixtures


def test_penthouse_fixtures_use_distinct_finishes_and_keep_other_meshes():
    materials = [{"name": name, "pbrMetallicRoughness": {}} for name in
                 ("Treatment linen", "Interior service steel", "Original artwork")]
    meshes = [{"primitives": [{"material": index} for index in range(3)]} for _ in range(5)]
    nodes = [{"mesh": index} for index in range(5)]
    for index, name in enumerate(("bed_sw", "bed_se", "bath_sw", "bath_se")):
        nodes.append({"name": f"Occludable_{name}", "children": [index]})

    finish_fixtures({"materials": materials, "meshes": meshes, "nodes": nodes})

    assert [[part["material"] for part in mesh["primitives"]] for mesh in meshes] == [
        [3, 1, 2], [3, 1, 2], [4, 5, 2], [4, 5, 2], [0, 1, 2],
    ]
