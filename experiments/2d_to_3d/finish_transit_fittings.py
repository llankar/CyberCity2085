"""Weather service fittings using steel textures already embedded in their maps."""

import argparse
from copy import deepcopy
from pathlib import Path

from glb_document import Glb

SURFACES = {"Interior service steel", "Partition cap", "Equipment enamel"}
CAFE_CABINETS = {"west_server", "east_server", "server_s1", "server_s2"}
PENTHOUSE_FITTINGS = {"sw_cabinet", "se_cabinet", "sofa_n frame", "sofa_e frame",
                      "chair frame", "east_south_chairs frame"}


def finish(glb: Glb, profile: str = "transit") -> int:
    materials = glb.doc["materials"]
    steel = next(material["pbrMetallicRoughness"] for material in materials
                 if material["name"] == "Wall269 worn steel PBR")
    finishes = {}
    changed = 0
    mesh_ids = range(len(glb.doc["meshes"]))
    surfaces = SURFACES
    if profile == "subway":
        mesh_ids = sorted({node["mesh"] for node in glb.doc["nodes"]
                           if node.get("name", "").startswith("Batch_Occludable_column_")})
        surfaces = {"Brushed stair nosing"}
    elif profile == "industrial":
        surfaces = {"Partition cap", "Interior service steel", "Server bank graphite",
                    "Substation conduit metal", "Substation switchgear casing"}
    elif profile in {"cafe", "inner-cafe", "inner-penthouse"}:
        expected = {"cafe": CAFE_CABINETS, "inner-cafe": {"north_server"},
                    "inner-penthouse": PENTHOUSE_FITTINGS}[profile]
        fittings = {node["name"]: node["mesh"] for node in glb.doc["nodes"]
                    if node.get("name") in expected}
        if fittings.keys() != expected:
            raise ValueError(f"Missing fittings: {expected - fittings.keys()}")
        mesh_ids = sorted(set(fittings.values()))
        surfaces = {"Cabinet worn enamel", "Interior service steel"}
    color_texture = steel["baseColorTexture"]
    if profile in {"clinic", "workshop", "platform"}:
        from finish_wasteland_surfaces import add_surface_wear

        if profile == "clinic":
            surfaces = {"Interior service steel", "Equipment enamel", "Brushed equipment worktop",
                        "Scanner blue steel enamel", "Cabinet worn enamel"}
            grain = "Clinic enamel grain"
        elif profile == "workshop":
            surfaces = {"Factory pipe support steel", "Factory console steel", "Factory edge enamel",
                        "Machined steel rollers", "Rail steel", "Brushed equipment worktop"}
            grain = "Workshop steel grain"
        else:
            surfaces = {"Subway blue enamel seating", "Platform brushed handrail", "Brushed stair nosing"}
            grain = "Platform enamel grain"
        color_texture = {"index": add_surface_wear(glb, grain, 2085, 147, 90, 18)}
    for mesh_id in mesh_ids:
        mesh = glb.doc["meshes"][mesh_id]
        for primitive in mesh["primitives"]:
            index = primitive["material"]
            material = materials[index]
            if material["name"] not in surfaces or "TEXCOORD_0" not in primitive["attributes"]:
                continue
            if index not in finishes:
                worn = deepcopy(material)
                worn["name"] += " weathered"
                pbr = worn["pbrMetallicRoughness"]
                pbr["baseColorFactor"] = [value ** 0.42 for value in pbr["baseColorFactor"][:3]] + [1]
                pbr["baseColorTexture"] = dict(color_texture)
                pbr["metallicRoughnessTexture"] = dict(steel["metallicRoughnessTexture"])
                pbr["roughnessFactor"] = 1.0
                finishes[index] = len(materials)
                materials.append(worn)
            primitive["material"] = finishes[index]
            changed += 1
    if not changed:
        raise ValueError("No UV-mapped transit fittings found")
    return changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    profiles = parser.add_mutually_exclusive_group()
    profiles.add_argument("--subway-caps", dest="profile", action="store_const", const="subway")
    profiles.add_argument("--industrial", dest="profile", action="store_const", const="industrial")
    profiles.add_argument("--clinic", dest="profile", action="store_const", const="clinic")
    profiles.add_argument("--workshop", dest="profile", action="store_const", const="workshop")
    profiles.add_argument("--platform", dest="profile", action="store_const", const="platform")
    profiles.add_argument("--cafe", dest="profile", action="store_const", const="cafe")
    profiles.add_argument("--inner-cafe", dest="profile", action="store_const", const="inner-cafe")
    profiles.add_argument("--inner-penthouse", dest="profile", action="store_const", const="inner-penthouse")
    parser.set_defaults(profile="transit")
    args = parser.parse_args()
    model = Glb(args.source)
    print(f"Finished {finish(model, args.profile)} service surfaces")
    model.save(args.output)
