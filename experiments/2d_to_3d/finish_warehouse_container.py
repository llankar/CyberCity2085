"""Apply the warehouse's existing worn steel textures to the container shells."""

import argparse
import struct
from pathlib import Path

from glb_document import Glb


def finish(glb: Glb) -> int:
    materials = glb.doc["materials"]
    skin_index = next(i for i, material in enumerate(materials)
                      if material["name"] == "Weathered container green")
    steel = next(material["pbrMetallicRoughness"] for material in materials
                 if material["name"] == "Wall269 worn steel PBR")
    skin = materials[skin_index]["pbrMetallicRoughness"]
    meshes = {node["mesh"] for node in glb.doc["nodes"]
              if node.get("name", "").startswith("Warehouse shipping container")}
    if len(meshes) != 3:
        raise ValueError(f"Expected three warehouse containers, found {len(meshes)}")
    for mesh in sorted(meshes):
        primitive, = (primitive for primitive in glb.doc["meshes"][mesh]["primitives"]
                      if primitive["material"] == skin_index)
        attributes = primitive["attributes"]
        positions = struct.iter_unpack("<3f", glb.values(attributes["POSITION"]))
        normals = struct.iter_unpack("<3f", glb.values(attributes["NORMAL"]))
        uv = []
        for (x, y, z), (nx, ny, nz) in zip(positions, normals, strict=True):
            if abs(ny) > max(abs(nx), abs(nz)):
                uv.extend((x / 1.8, z / 1.8))
            else:
                uv.extend(((z if abs(nx) > abs(nz) else x) / 1.8, -y / 1.8))
        attributes["TEXCOORD_0"] = glb.add_floats(uv, len(uv) // 2, "VEC2")
    skin.update(
        baseColorFactor=[0.35, 0.72, 0.63, 1.0],
        baseColorTexture=dict(steel["baseColorTexture"]),
        metallicRoughnessTexture=dict(steel["metallicRoughnessTexture"]),
    )
    return len(meshes)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    model = Glb(args.source)
    print(f"Finished {finish(model)} shipping containers")
    model.save(args.output)
