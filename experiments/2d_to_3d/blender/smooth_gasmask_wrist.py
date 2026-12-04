"""Blend the Gasmask's abrupt wrist-to-garment weights in a candidate GLB."""
import argparse
from pathlib import Path
import sys

import bpy
import numpy as np


def blend_wrist(body):
    vertices = body.data.vertices
    names = ("hand_l", "lowerarm_l", "pelvis")
    group_ids = [body.vertex_groups[name].index for name in names if name in body.vertex_groups]
    hand = body.vertex_groups["hand_l"].index
    pelvis = body.vertex_groups["pelvis"].index
    # glTF duplicates vertices across UV seams. Use one position for the
    # diffusion so adjacent faces keep the same deformation at the seam.
    points = np.array([vertex.co[:] for vertex in vertices])
    _, first, canonical = np.unique(points.round(5), axis=0, return_index=True, return_inverse=True)
    weights = np.zeros((len(first), len(body.vertex_groups)))
    for row, index in enumerate(first):
        for weight in vertices[int(index)].groups:
            weights[row, weight.group] = weight.weight
    neighbors = [set() for _ in first]
    for edge in body.data.edges:
        a, b = canonical[list(edge.vertices)]
        if a != b:
            neighbors[a].add(b)
            neighbors[b].add(a)
    seam = {i for i, adjacent in enumerate(neighbors)
            if weights[i, hand] > .6 and any(weights[j, pelvis] > .6 for j in adjacent)}
    if not seam:
        raise ValueError("No hand-to-pelvis seam found")
    region = set(seam)
    for _ in range(5):
        region.update(j for i in tuple(region) for j in neighbors[i]
                      if weights[j, group_ids].sum() > .5)
    for _ in range(18):
        updated = weights.copy()
        for i in region:
            if neighbors[i]:
                updated[i] = .4 * weights[i] + .6 * weights[sorted(neighbors[i])].mean(axis=0)
        weights = updated
    for index, row in enumerate(canonical):
        if row not in region:
            continue
        top = np.argsort(weights[row])[-4:]
        total = weights[row, top].sum()
        for weight in list(vertices[index].groups):
            body.vertex_groups[weight.group].remove([index])
        for group in top:
            if weights[row, group] > 0:
                body.vertex_groups[int(group)].add([index], float(weights[row, group] / total), "REPLACE")
    return len(seam), len(region)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    if args.output.exists() or args.output.resolve().drive.upper() != "E:":
        parser.error("Choose a new candidate on E:")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(args.source))
    body = max((obj for obj in bpy.context.scene.objects if obj.type == "MESH"),
               key=lambda obj: len(obj.data.vertices))
    print("GASMASK_WRIST_SEAM_AND_REGION", *blend_wrist(body))
    bpy.ops.export_scene.gltf(filepath=str(args.output), export_format="GLB")


if __name__ == "__main__":
    main()
