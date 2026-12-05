"""Resolve the environment configured by an experimental catalogue scene."""
import json
from pathlib import Path
import re


GODOT = Path(__file__).resolve().parent / "godot"
LEGACY_LAB = Path("E:/CyberCity2085-3d-lab")


def has_mesh(index, nodes):
    node = nodes[index]
    return "mesh" in node or any(has_mesh(child, nodes) for child in node.get("children", []))


def catalogue_environment(map_name, *, lab_root=None):
    entries = json.loads((GODOT / "preproduction_catalog.json").read_text())
    scene = next(entry["scene"] for entry in entries if entry["map"] == map_name)
    body = (GODOT / scene.removeprefix("res://")).read_text()
    folder = re.search(r'^review_folder = "([^"]+)"$', body, re.MULTILINE)
    if folder is None:
        raise ValueError(f"No review folder configured in {scene}")
    model = re.search(r'^review_model_name = "([^"]+)"$', body, re.MULTILINE)
    root = Path(folder[1])
    if lab_root is not None and root.is_relative_to(LEGACY_LAB):
        root = lab_root / root.relative_to(LEGACY_LAB)
    return root / (model[1] if model else "environment.glb")


def catalogue_build_maps(map_names, exporter_folder):
    """Resolve shared exports for one exporter, preserving request order."""
    registered = {entry["map"] for entry in json.loads((GODOT / "preproduction_catalog.json").read_text())}
    models = []
    for map_name in map_names:
        if map_name in registered:
            folder = catalogue_environment(map_name).parent
            if folder.parent.name == exporter_folder:
                map_name = folder.name
        models.append(map_name)
    return list(dict.fromkeys(models))
