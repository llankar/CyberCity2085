"""Remove arm weights that reach the lower coat on the Tripo Street Medic rig."""

import argparse
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from retarget_rigify import Glb


def vertex_array(glb, index, component, dtype):
    accessor = glb.data["accessors"][index]
    view = glb.data["bufferViews"][accessor["bufferView"]]
    offset = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    width = np.dtype(dtype).itemsize
    return np.ndarray((accessor["count"], component), dtype=dtype, buffer=glb.binary,
                      offset=offset, strides=(view.get("byteStride", component * width), width))


def repair(glb):
    mesh_node = next(node for node in glb.nodes if "mesh" in node and "skin" in node)
    primitive, = glb.data["meshes"][mesh_node["mesh"]]["primitives"]
    attributes = primitive["attributes"]
    positions = vertex_array(glb, attributes["POSITION"], 3, "<f4")
    joint_type = glb.data["accessors"][attributes["JOINTS_0"]]["componentType"]
    joints = vertex_array(glb, attributes["JOINTS_0"], 4, {5121: "u1", 5123: "<u2"}[joint_type])
    weights = vertex_array(glb, attributes["WEIGHTS_0"], 4, "<f4")
    skin_nodes = glb.data["skins"][mesh_node["skin"]]["joints"]
    arm = np.array([any(part in glb.nodes[index]["name"] for part in
                        ("Hand", "ForeArm", "LeftArm", "RightArm", "Shoulder"))
                    for index in skin_nodes])

    hips = glb.rest[glb.indices["mixamorig:Hips"]][1]
    wrists = np.array([glb.rest[glb.indices[f"mixamorig:{side}Hand"]][1]
                       for side in ("Left", "Right")])
    half_width = np.min(np.abs(wrists[:, 0] - hips[0]))
    lateral = np.abs(positions[:, 0] - hips[0]) / half_width
    height = (positions[:, 1] - hips[1]) / half_width
    # Stay inside the empty gap between the coat and hands in the bind pose.
    # Fade into the service's weighting at the upper and outer edge.
    strength = np.clip((0.79 - lateral) / 0.08, 0, 1)
    strength *= np.clip((0.18 - height) / 0.14, 0, 1)
    arm_weight = np.sum(weights * arm[joints], axis=1)
    donors = np.flatnonzero((strength > 0) & (arm_weight < 0.02))
    targets = np.flatnonzero((strength > 0) & (arm_weight > 0.02))
    if not len(donors) or not len(targets):
        raise ValueError("No matching coat vertices and local body-weight donors")
    tree = cKDTree(positions[donors])
    for index in targets:
        is_arm = arm[joints[index]]
        retained = weights[index].astype(float)
        retained[is_arm] *= 1.0 - strength[index]
        body = retained.copy()
        body[is_arm] = 0.0
        # Generally keep the existing body influences. Where the bad weights
        # overwhelm them, borrow nearby clean influences from the same surface.
        clean_mass = float(body.sum())
        if clean_mass >= 0.25:
            retained += body * ((1.0 - retained.sum()) / clean_mass)
            weights[index] = retained / retained.sum()
            continue
        distances, indices = tree.query(positions[index], k=list(range(1, min(6, len(donors)) + 1)))
        by_joint = np.bincount(joints[index], weights=retained, minlength=len(skin_nodes))
        contribution = 1.0 / np.maximum(distances, 0.002)
        contribution *= (1.0 - retained.sum()) / contribution.sum()
        for donor, share in zip(donors[indices], contribution):
            valid = ~arm[joints[donor]]
            relevant = weights[donor, valid]
            np.add.at(by_joint, joints[donor, valid], relevant * (share / relevant.sum()))
        strongest = np.argsort(by_joint)[-4:][::-1]
        joints[index] = strongest
        weights[index] = by_joint[strongest] / by_joint[strongest].sum()
    print(f"TRIPO_COAT_REPAIRED {len(targets)} vertices")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("street_medic", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.street_medic.resolve() == args.output.resolve():
        parser.error("Choose an output path distinct from the original rig")
    glb = Glb(args.street_medic)
    repair(glb)
    glb.write(args.output)


if __name__ == "__main__":
    main()
