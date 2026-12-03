"""Fit the existing silver-haired head to the hooded psion's combat rig."""

import argparse
from pathlib import Path

import numpy as np

from equip_rook_candidate import copy_finish
from glb_document import Glb


def triangles(model, primitive):
    accessor = model.doc["accessors"][primitive["indices"]]
    dtype = {5123: "<u2", 5125: "<u4"}[accessor["componentType"]]
    return np.frombuffer(model.values(primitive["indices"]), dtype).reshape(-1, 3)


def head_faces(model, primitive, height):
    positions = np.frombuffer(model.values(primitive["attributes"]["POSITION"]), "<f4").reshape(-1, 3)
    centers = positions[triangles(model, primitive)].mean(axis=1)
    return (centers[:, 1] > height) & (abs(centers[:, 0]) < 0.175)


def add_indices(model, faces):
    values = np.asarray(faces, dtype="<u4").ravel()
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    views = model.doc["bufferViews"]
    accessors = model.doc["accessors"]
    views.append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": values.nbytes})
    model.bin.extend(values.tobytes())
    accessors.append({"bufferView": len(views) - 1, "componentType": 5125,
                      "count": len(values), "type": "SCALAR"})
    return len(accessors) - 1


def fit(body, donor):
    body_skin, = body.doc["skins"]
    donor_skin, = donor.doc["skins"]
    body_names = [body.doc["nodes"][j]["name"] for j in body_skin["joints"]]
    donor_names = [donor.doc["nodes"][j]["name"] for j in donor_skin["joints"]]
    primitives = body.doc["meshes"][0]["primitives"]
    coat, = primitives
    head = donor.doc["meshes"][0]["primitives"][0]
    coat_faces = triangles(body, coat)[~head_faces(body, coat, 1.53)]
    head_triangles = triangles(donor, head)[head_faces(donor, head, 1.49)]
    vertices = np.unique(head_triangles)
    joints = np.frombuffer(donor.values(head["attributes"]["JOINTS_0"]), "u1").reshape(-1, 4)
    weights = np.frombuffer(donor.values(head["attributes"]["WEIGHTS_0"]), "<f4").reshape(-1, 4)
    used = np.unique(joints[vertices][weights[vertices] > 0])
    body_bind = np.frombuffer(body.values(body_skin["inverseBindMatrices"]), "<f4").reshape(-1, 16)
    donor_bind = np.frombuffer(donor.values(donor_skin["inverseBindMatrices"]), "<f4").reshape(-1, 16)
    skull = body_names.index("Head")
    if body_names != donor_names or not np.allclose(body_bind[skull], donor_bind[skull], atol=1e-5):
        raise ValueError("The donor head requires a compatible skull transform")
    incompatible = used[np.any(abs(body_bind[used] - donor_bind[used]) > 1e-5, axis=1)]
    attributes = {name: body.copy_accessor(donor, index)
                  for name, index in head["attributes"].items()}
    if len(incompatible):
        joints = joints.copy()
        joints[np.isin(joints, incompatible)] = skull
        joint_view = body.doc["bufferViews"][body.doc["accessors"][attributes["JOINTS_0"]]["bufferView"]]
        start = joint_view["byteOffset"]
        body.bin[start:start + joint_view["byteLength"]] = joints.tobytes()
    coat["indices"] = add_indices(body, coat_faces)
    primitives.append({
        "attributes": attributes,
        "indices": add_indices(body, head_triangles),
        "material": copy_finish(body, donor, head["material"]),
    })
    return len(head_triangles)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("body", type=Path)
    parser.add_argument("donor", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.resolve() in (args.body.resolve(), args.donor.resolve()):
        parser.error("Choose a separate candidate path")
    model = Glb(args.body)
    print("Donor head triangles:", fit(model, Glb(args.donor)))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    model.save(args.output)
