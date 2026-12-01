"""Remove the duplicate drone and detached debris from the handler body GLB."""
import argparse
from pathlib import Path

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from glb_document import Glb
from transplant_actor_body import body


def clean(source, output):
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve().drive.upper() != "E:":
        parser.error("Write the candidate GLB on E:")
    clean(args.source, args.output)
