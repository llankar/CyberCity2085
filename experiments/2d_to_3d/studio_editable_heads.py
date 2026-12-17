"""Transfer the Godot rest-space fit to editable, separate Blender studies.

Run with Blender --background --python-exit-code 1 --python this_file --
SOURCE_BLENDS SCULPT_DIR OUTPUT_DIR. Never overwrite an artist's master.
"""
import sys
from pathlib import Path

import bpy
import numpy as np


def transfer(src, table, dest):
    name = table.stem.capitalize()
    target = dest / (name + ".blend")
    if target.exists():
        raise FileExistsError(target)
    bpy.ops.wm.open_mainfile(filepath=str(src / target.name), load_ui=False, use_scripts=False)
    mesh = bpy.data.objects[name+"Body"]
    if mesh.data.shape_keys.key_blocks.get("PortraitSculpt"):
        raise ValueError(f"{name} already contains a bespoke sculpt")
    data = np.fromfile(table, dtype="<f4").reshape(-1, 2, 3)
    # Godot Y-up to Blender Z-up. UV seams duplicate positions in glTF.
    data = data[:, :, [0, 2, 1]]
    data[:, :, 1] *= -1
    offsets = {tuple(p): d for p, d in data}
    key = mesh.shape_key_add(name="PortraitSculpt", from_mix=False)
    changed = 0
    for v in key.data:
        if v.co.z < 1.38 or v.co.y > -.045:
            continue
        delta = offsets.get(tuple(v.co))
        if delta is None:
            raise ValueError(f"{name}: bind pose mismatch at {v.co}")
        if np.linalg.norm(delta) > .00001:
            changed += 1
        v.co = tuple(np.asarray(v.co)+delta)
    if changed < 100:
        raise ValueError(f"{name}: no facial deformation")
    key.value = 1.
    bpy.ops.wm.save_as_mainfile(filepath=str(target), compress=True)
    print("EDITABLE_SCULPT", name, changed, flush=True)


if __name__ == "__main__":
    src, tables, dest = map(Path, sys.argv[sys.argv.index("--")+1:])
    dest.mkdir(parents=True, exist_ok=True)
    for table in sorted(tables.glob("*.bin")):
        transfer(src, table, dest)
