"""Refine swept locks and animated fringe on isolated, already fitted studies."""
import sys
from pathlib import Path

import bpy
import numpy as np


def strand_slices(mesh):
    # The studio tube UV runs from 0 to 1 in 24 rings per lock.
    uv = np.empty(len(mesh.loops)*2, dtype=np.float32)
    mesh.uv_layers[0].data.foreach_get('uv', uv)
    indices = np.empty(len(mesh.loops), dtype=np.int32)
    mesh.loops.foreach_get('vertex_index', indices)
    t = np.empty(len(mesh.vertices), dtype=np.float32)
    t[indices] = uv[1::2]
    starts = np.r_[0, np.where(np.diff(t) < -.5)[0]+1, len(t)]
    for start, end in zip(starts[:-1], starts[1:]):
        assert end-start in (120, 144, 192), (mesh.name, end-start)
        yield slice(start, end)


def bend(mesh, name, rng):
    points = np.empty(len(mesh.vertices)*3, dtype=np.float32)
    mesh.vertices.foreach_get('co', points)
    change = np.zeros_like(points).reshape(-1, 3)
    for section in strand_slices(mesh):
        strand = points.reshape(-1, 3)[section].reshape(24, -1, 3)
        axis = strand.mean(axis=1)
        t = np.linspace(0, 1, 24)[:, None]
        root = axis[0]
        u = np.clip(root[0]/.064, -1, 1)
        jitter = rng.uniform(-1, 1)
        wave = np.sin(np.pi*t)
        if name == 'Female29':
            # Split the solid diagonal curtain into fine temple wisps.
            left = axis[-1, 0] < 0
            keep = rng.random() < (.115 if left else .19)
            if keep:
                side = -1 if left else 1
                end = [side*(.059+.006*jitter), -.118+.012*jitter, 1.434+.052*rng.random()]
                middle = [side*(.071+.014*jitter), -.145, 1.546+.017*jitter]
                top = [side*(.046+.016*jitter), -.145, 1.626+.012*jitter]
            else:
                end = [-.056, -.011, 1.631]
                middle = [-.058+.044*jitter, -.061, 1.654+.016*jitter]
                top = [-.013+.052*jitter, -.115, 1.635+.012*jitter]
            curve = (1-t)**3*root + 3*t*(1-t)**2*top + 3*t*t*(1-t)*middle + t**3*end
            shift = curve-axis
            if keep:
                shift[:, 0] += .005*np.sin(t[:, 0]*6.4+jitter)*wave[:, 0]
            width = .49 if keep else .73
        elif name == 'Male44' and u < -.43 and rng.random() < .19:
            # Loose tips fall at the left temple, outside the mobile lid.
            top = [-.047+.012*jitter, -.149, 1.648+.008*jitter]
            mid = [-.073+.006*jitter, -.146, 1.58]
            tip = [-.056+.004*jitter, -.123, 1.537+.045*rng.random()]
            shift = (1-t)**3*root+3*t*(1-t)**2*top+3*t*t*(1-t)*mid+t**3*tip-axis
            width = .50
        else:
            width = .91
            crest = wave*(1-t)*2
            shift = np.zeros_like(axis)
            if name == 'Male43':
                shift[:, 0:1] = crest*(.001+.002*u)
                shift[:, 2:3] = crest*(.002+.004*u+.003*jitter+.003*np.sin(11*u))
                shift[:, 1:2] = crest*(-.004-.006*u)
            else:
                shift[:, 0:1] = crest*(-.005+.004*jitter)
                shift[:, 2:3] = crest*(.004+.009*u+.003*jitter)
                shift[:, 1:2] = crest*(-.005+.004*u)
        change[section] = (shift[:, None, :]+(width-1)*(strand-axis[:, None, :])).reshape(-1, 3)
    for key in mesh.shape_keys.key_blocks:
        key.data.foreach_get('co', points)
        key.data.foreach_set('co', points+change.ravel())
    mesh.shape_keys.key_blocks[0].data.foreach_get('co', points)
    mesh.vertices.foreach_set('co', points)
    mesh.update()


def refine(source, output, name):
    if (output/(name+'.blend')).exists():
        raise FileExistsError(name)
    bpy.ops.wm.open_mainfile(filepath=str(source/(name+'.blend')),load_ui=False,use_scripts=False)
    rng = np.random.default_rng(int(name[-2:]))
    locks = [o for o in bpy.context.scene.objects if o.name.startswith(('Lock Sweep','Lock Veil'))]
    assert locks
    for obj in locks:
        bend(obj.data, name, rng)
    print('GROOM', name, len(locks), flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(output/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(output/'cinematics'/(name.lower()+'_studio.glb')),
                              export_animations=False, export_vertex_color='ACTIVE',
                              export_morph=True, export_skins=True, export_yup=True)


if __name__ == '__main__':
    source, output, *names = sys.argv[sys.argv.index('--')+1:]
    for actor in names:
        refine(Path(source), Path(output), actor)
