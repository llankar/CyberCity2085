"""Verify that an unpacked Windows candidate contains the selected native assets."""

import argparse
import hashlib
import json
from pathlib import Path

from build_novatek_hybrids import DONORS
from portable_catalogue import LAB, portable_actor_exports, portable_catalogue, select_map_exports

REPO = Path(__file__).resolve().parents[2]


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(distribution):
    maps, map_sources = portable_catalogue()
    approvals = json.loads(Path(__file__).with_name("optimized_map_exports.json").read_text())
    maps_expected = select_map_exports(map_sources, LAB / "current-catalogue", approvals)
    if json.loads((distribution / "maps_3d.json").read_text(encoding="utf-8")) != maps:
        raise ValueError("Bundled map aliases differ from the production selection")
    actor_sources = portable_actor_exports()
    actors = {f"actors_3d/{key}": source for key, source in actor_sources.items()}
    surveys = {f"assets/maps/{identifier}.walls.json": REPO / f"assets/maps/{identifier}.walls.json"
               for identifier in maps}
    art = {}
    for role in DONORS:
        key = f"enemy_novatek_hybrid_{role}"
        for path in (f"assets/units/{key}_512.png", f"assets/ui/portraits/{key}_portrait.png"):
            art[path] = REPO / path
    expected = maps_expected | actors | surveys | art
    payload = {}
    mismatches = []
    for relative, source in sorted(expected.items()):
        destination = distribution / relative
        if not destination.is_file() or source.stat().st_size != destination.stat().st_size:
            mismatches.append(relative)
            continue
        expected_hash = digest(source)
        if digest(destination) != expected_hash:
            mismatches.append(relative)
            continue
        payload[relative] = {"size_bytes": destination.stat().st_size, "sha256": expected_hash}
    if mismatches:
        raise ValueError("Missing or different bundled assets: " + ", ".join(mismatches))
    return {
        "map_ids": len(maps),
        "map_files": len(maps_expected),
        "wall_surveys": len(surveys),
        "optimized_map_files": sum(maps_expected[path] != source for path, source in map_sources.items()),
        "actors": len(actors),
        "individual_actors": sum(key.startswith("individual/") for key in actor_sources),
        "novatek_unit_art_files": len(art),
        "files": payload,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.distribution.resolve(strict=True)), indent=2))
