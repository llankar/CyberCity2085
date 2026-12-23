"""Remove zero-area triangles from a skinned GLB while retaining all vertex data."""

import argparse
from copy import deepcopy
from pathlib import Path
import numpy as np
from glb_document import Glb

INDEX_TYPES = {5121:"u1",5123:"<u2",5125:"<u4"}


def clean(source, destination):
    if source.resolve() == destination.resolve():
        raise ValueError("Choose a destination distinct from the original GLB")
    model = Glb(source)
    doc = model.doc
    skinned_meshes = {node["mesh"] for node in doc["nodes"] if "skin" in node and "mesh" in node}
    removed = 0
    for index in sorted(skinned_meshes):
        for primitive in doc["meshes"][index]["primitives"]:
            if primitive.get("mode", 4) != 4 or "indices" not in primitive:
                continue
            accessor = doc["accessors"][primitive["indices"]]
            dtype = INDEX_TYPES[accessor["componentType"]]
            indices = np.frombuffer(model.expanded_values(primitive["indices"]),dtype=dtype).reshape(-1,3)
            positions = np.frombuffer(model.expanded_values(primitive["attributes"]["POSITION"]),
                                      dtype="<f4").reshape(-1,3)
            xyz = np.round(positions,6)[indices]
            surface = np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
            keep = surface >= 2e-12
            rejected = len(keep)-np.count_nonzero(keep)
            if not rejected:
                continue
            if not keep.any():
                raise ValueError(f"Cannot remove an entire primitive in {source}")
            data = indices[keep].tobytes()
            model.bin.extend(b"\0" * (-len(model.bin)%4))
            view = len(doc["bufferViews"])
            doc["bufferViews"].append({"buffer":0,"byteOffset":len(model.bin),
                                       "byteLength":len(data),"target":34963})
            model.bin.extend(data)
            clean_accessor = deepcopy(accessor)
            clean_accessor.pop("sparse",None)
            clean_accessor.pop("byteOffset",None)
            clean_accessor.update(bufferView=view,count=int(np.count_nonzero(keep))*3)
            if "min" in clean_accessor:
                clean_accessor["min"] = [int(indices[keep].min())]
            if "max" in clean_accessor:
                clean_accessor["max"] = [int(indices[keep].max())]
            primitive["indices"] = len(doc["accessors"])
            doc["accessors"].append(clean_accessor)
            removed += int(rejected)
    if removed:
        model.save(destination)
    return removed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("destination",type=Path)
    args = parser.parse_args()
    print(f"{args.source.name}: {clean(args.source,args.destination)} degenerate faces removed")
