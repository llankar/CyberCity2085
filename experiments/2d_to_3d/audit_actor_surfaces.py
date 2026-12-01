"""Compare open edges in active body meshes and their painted sources."""
import argparse
import csv
from pathlib import Path

import numpy as np

from glb_document import Glb


INDEX_DTYPES = {5121: "u1", 5123: "<u2", 5125: "<u4"}


def body_edges(path):
    model = Glb(path)
    node = next((node for node in model.doc["nodes"] if node.get("name") == "geometry_0"
                 and "mesh" in node), None)
    if node is None:
        return None
    faces = []
    positions = []
    offset = 0
    for primitive in model.doc["meshes"][node["mesh"]]["primitives"]:
        if primitive.get("mode", 4) != 4 or "indices" not in primitive:
            return None
        xyz = np.frombuffer(model.values(primitive["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
        index = primitive["indices"]
        dtype = INDEX_DTYPES[model.doc["accessors"][index]["componentType"]]
        triangles = np.frombuffer(model.values(index), dtype).astype(np.int64).reshape(-1, 3)
        faces.append(triangles + offset)
        positions.append(xyz)
        offset += len(xyz)
    # Exact position matches reconnect UV splits without merging nearby surfaces.
    _, ids = np.unique(np.concatenate(positions), axis=0, return_inverse=True)
    triangles = ids.reshape(-1)[np.concatenate(faces)]
    segments = np.concatenate((triangles[:, [0, 1]], triangles[:, [1, 2]], triangles[:, [2, 0]]))
    segments.sort(axis=1)
    _, uses = np.unique(segments, axis=0, return_counts=True)
    return len(triangles), int(np.count_nonzero(uses == 1)), int(np.count_nonzero(uses > 2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("active", type=Path)
    parser.add_argument("sources", type=Path)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    with args.report.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "active_faces", "active_open", "active_shared",
                         "paint_faces", "paint_open", "paint_shared"])
        for path in sorted(args.active.glob("*.glb")):
            source = args.sources / path.stem / "paint_reduced/mesh.glb"
            active = body_edges(path)
            painted = body_edges(source) if source.is_file() else None
            writer.writerow([path.stem, *(active or ("", "", "")), *(painted or ("", "", ""))])


if __name__ == "__main__":
    main()
