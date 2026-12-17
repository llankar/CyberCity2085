"""Check an external FaceBuilder trial against the animated Blender masters.

Blender --background --python-exit-code 1 --python this_file -- MASTERS PILOT
Only reads local files. No licensed data is written to the project.
"""
from pathlib import Path
import sys

import bpy
import numpy as np


def read_head(path):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    body = bpy.data.objects[path.stem + "Body"]
    rig = body.find_armature()
    assert rig and len(rig.data.bones) == 17, path
    keys = {}
    for key in body.data.shape_keys.key_blocks:
        coords = np.empty(len(key.data)*3, dtype=np.float32)
        key.data.foreach_get("co", coords)
        keys[key.name] = coords.reshape(-1, 3)
    assert {"Blink", "Speak"} <= keys.keys(), path
    return keys


def check(master, study):
    before, after = read_head(master), read_head(study)
    assert list(before) == list(after)
    basis = next(iter(before))
    delta = after[basis] - before[basis]
    lengths = np.linalg.norm(delta, axis=1)
    assert np.isfinite(lengths).all() and lengths.max() <= .005201
    assert (lengths > .0001).sum() > 1000
    assert np.max(lengths[before[basis][:, 2] < 1.38]) < .000001
    for name in before:
        assert np.allclose(after[name] - before[name], delta, atol=3e-7), name
    print("RIG_TRANSFER", study.stem, len(before), int((lengths > .0001).sum()),
          round(float(lengths.max()) * 1000, 3), flush=True)


if __name__ == "__main__":
    masters, pilot = map(Path, sys.argv[sys.argv.index("--")+1:])
    for name in ("Male43.blend", "Male44.blend", "Female29.blend"):
        source = masters / "portrait-sculpts-423" if name == "Male43.blend" else masters
        check(source / name, pilot / name)
