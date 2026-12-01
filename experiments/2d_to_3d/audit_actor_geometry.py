"""Group exact actor IDs by their exported vertex positions and index buffers."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from glb_document import Glb


def geometry_digest(glb, *, topology_only=False):
    primitives = []
    for mesh in glb.doc["meshes"]:
        for primitive in mesh["primitives"]:
            position_index = primitive["attributes"]["POSITION"]
            positions = (
                str(glb.doc["accessors"][position_index]["count"]).encode()
                if topology_only else glb.expanded_values(position_index)
            )
            indices = glb.expanded_values(primitive["indices"]) if "indices" in primitive else b""
            primitives.append((
                primitive.get("mode", 4), sha256(positions).hexdigest(),
                sha256(indices).hexdigest(),
            ))
    return sha256(json.dumps(sorted(primitives)).encode()).hexdigest()


def audit(folder, *, topology_only=False):
    groups = defaultdict(list)
    for path in sorted(folder.glob("*.glb")):
        groups[geometry_digest(Glb(path), topology_only=topology_only)].append(path.stem)
    if not groups:
        raise ValueError(f"No actor GLBs found in {folder}")
    return sorted(groups.values(), key=lambda ids: (-len(ids), ids))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("individual_folder", type=Path)
    parser.add_argument("--topology-only", action="store_true", help="Ignore changes to vertex positions")
    args = parser.parse_args()
    groups = audit(args.individual_folder, topology_only=args.topology_only)
    print(json.dumps({
        "actors": sum(map(len, groups)),
        "geometry_groups": len(groups),
        "topology_only": args.topology_only,
        "groups": groups,
    }, indent=2))


if __name__ == "__main__":
    main()
