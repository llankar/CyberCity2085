"""Remove the duplicate drone and detached debris from the handler body GLB."""
import argparse
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from glb_document import Glb
from transplant_actor_body import body


def clean(source, output, restore_drone=False):
    model = Glb(source)
    primitive, _, _ = body(model)
    positions = np.frombuffer(model.values(primitive["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
    index = primitive["indices"]
    accessor = model.doc["accessors"][index]
    assert primitive.get("mode", 4) == 4
    dtype = {5123: "<u2", 5125: "<u4"}[accessor["componentType"]]
    faces = np.frombuffer(model.values(index), dtype).reshape(-1, 3)
    # Weld for connectivity only. Exported UV seams and skin weights remain intact.
    vertices, remap = np.unique(positions.round(5), axis=0, return_inverse=True)
    triangles = remap[faces]
    edges = coo_matrix(
        (np.ones(triangles.size), (triangles.ravel(), np.roll(triangles, 1, axis=1).ravel())),
        shape=(len(vertices), len(vertices)),
    )
    _, components = connected_components(edges.tocsr(), directed=False)
    face_components = components[triangles[:, 0]]
    counts = np.bincount(face_components)
    main = counts.argmax()
    duplicate, = [
        component for component, count in enumerate(counts)
        if 1400 <= count <= 1600
        and vertices[components == component, 0].max() < -0.27
        and vertices[components == component, 1].min() > 1.3
    ]
    assert counts[main] > 18000 and counts.sum() == 20000
    debris = [
        component for component, count in enumerate(counts)
        if 0 < count <= 100 and vertices[components == component, 2].min() > 0.4
    ]
    assert len(debris) == 3
    retained = faces[~np.isin(face_components, [duplicate, *debris])]
    if restore_drone:
        restore_drone_surface(model, primitive, positions, faces[face_components == duplicate])
    raw = retained.tobytes()
    offset = len(model.bin)
    assert offset % 4 == 0
    model.bin.extend(raw)
    views = model.doc["bufferViews"]
    views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(raw), "target": 34963})
    primitive["indices"] = len(model.doc["accessors"])
    model.doc["accessors"].append({
        "bufferView": len(views) - 1, "componentType": accessor["componentType"],
        "count": retained.size, "type": "SCALAR", "min": [int(retained.min())],
        "max": [int(retained.max())],
    })
    model.save(output)
    print(f"Kept {len(retained)} body triangles, removed {len(faces) - len(retained)}")


def restore_drone_surface(model, source, positions, faces):
    """Keep the original accessory placement and skin with the continuous source shell."""
    doc = model.doc
    node, = [node for node in doc["nodes"] if node.get("name") == "HandlerDrone"]
    drone, = doc["meshes"][node["mesh"]]["primitives"]
    assert drone["material"] == source["material"]
    old_pos = np.frombuffer(model.values(drone["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
    selected, indices = np.unique(faces, return_inverse=True)
    new_pos = positions[selected].copy()
    new_pos += (old_pos.min(0) + old_pos.max(0) - new_pos.min(0) - new_pos.max(0)) * 0.5
    for key in ("POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"):
        previous = doc["accessors"][drone["attributes"][key]]
        if key == "POSITION":
            values = new_pos
        elif key in ("NORMAL", "TEXCOORD_0"):
            width = 3 if key == "NORMAL" else 2
            values = np.frombuffer(model.values(source["attributes"][key]), "<f4").reshape(-1, width)[selected]
        else:
            dtype = {5121: "u1", 5123: "<u2", 5126: "<f4"}[previous["componentType"]]
            old = np.frombuffer(model.values(drone["attributes"][key]), dtype).reshape(-1, 4)
            assert np.all(old == old[0]), key
            values = np.repeat(old[:1], len(selected), axis=0)
        drone["attributes"][key] = append_accessor(model, values, previous["componentType"], previous["type"])
    drone["indices"] = append_accessor(model, indices.astype("<u2"), 5123, "SCALAR")


def append_accessor(model, values, component_type, kind):
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    views = model.doc["bufferViews"]
    raw = values.tobytes()
    views.append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": len(raw)})
    model.bin.extend(raw)
    accessor = {"bufferView": len(views) - 1, "componentType": component_type,
                "count": len(values), "type": kind}
    if kind == "VEC3":
        accessor.update(min=values.min(0).tolist(), max=values.max(0).tolist())
    model.doc["accessors"].append(accessor)
    return len(model.doc["accessors"]) - 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--restore-drone", action="store_true")
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write the candidate GLB on E:")
    clean(args.source, args.output, args.restore_drone)
