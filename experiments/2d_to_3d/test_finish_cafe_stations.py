from finish_cafe_stations import COMPONENTS, ROWS, split_gaming_rows


def test_stations_keep_their_occlusion_parent_and_worktop():
    doc = {"nodes": [], "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
           "accessors": [{"min": [-5, 0, -1], "max": [5, 0, 1]}]}
    groups = []
    for row in ROWS:
        group = {"name": f"Occludable_{row}", "children": []}
        groups.append(group)
        doc["nodes"].append(group)
        for component in (*COMPONENTS, "worktop"):
            group["children"].append(len(doc["nodes"]))
            doc["nodes"].append({"name": f"{row} {component}", "mesh": 0,
                                 "translation": [0, 1, 2]})

    split_gaming_rows(doc)

    for row, group in zip(ROWS, groups):
        children = [doc["nodes"][index] for index in group["children"]]
        assert len(children) == 1 + 4 * len(COMPONENTS)
        worktop, = [node for node in children if node["name"] == f"{row} worktop"]
        assert worktop["translation"] == [0, 1, 2]
        for component in COMPONENTS:
            stations = [node for node in children if node["name"].startswith(f"{row} {component} station ")]
            assert len({node["translation"][0] for node in stations}) == 4
            assert all(node["translation"][1:] == [1, 2] for node in stations)
