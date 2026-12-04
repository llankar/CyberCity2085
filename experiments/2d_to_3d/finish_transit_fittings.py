"""Weather service fittings using steel textures already embedded in their maps."""

import argparse
from copy import deepcopy
from pathlib import Path
import re

from glb_document import Glb

SURFACES = {"Interior service steel", "Partition cap", "Equipment enamel"}
CAFE_CABINETS = {"west_server", "east_server", "server_s1", "server_s2"}
PENTHOUSE_FITTINGS = {"sw_cabinet", "se_cabinet", "sofa_n frame", "sofa_e frame",
                      "chair frame", "east_south_chairs frame"}
CONTROL_RACKS = {"Warehouse pallet rack", "Warehouse pallet rack.001", "Warehouse pallet rack.002"}
RACK_ENAMEL = {
    "city_interior_control_center": (.42, .47, .49),
    "city_interior_cyber_cafe": (.30, .42, .46),
    "city_interior_police_records": (.45, .40, .32),
    "city_interior_safehouse": (.39, .42, .32),
    "cybercity_inner_02_safehouse": (.39, .42, .32),
    "cybercity_inner_06_blacksite_lab": (.37, .44, .45),
    "cybercity_inner_07_corporate_lobby": (.43, .46, .48),
    "cybercity_inner_08_police_records": (.45, .40, .32),
    "cybercity_inner_12_maintenance_tunnel": (.38, .36, .27),
    "cybercity_inner_14_detention_block": (.39, .42, .43),
}


def finish_signal_panels(glb: Glb, map_id: str) -> int:
    """Distinguish signal and maintenance enclosures from the surrounding walls."""
    from finish_wasteland_surfaces import add_surface_wear

    prefix, color, seed = {
        "city_transit_train_tunnel": ("Trackside signal cabinet", [.36, .23, .11, 1], 401),
        "city_transit_metro_interchange": ("Metro column maintenance panel", [.22, .29, .20, 1], 402),
    }[map_id]
    doc = glb.doc
    mesh_ids = {node["mesh"] for node in doc["nodes"] if node.get("name", "").startswith(prefix)}
    panels = [part for mesh in sorted(mesh_ids) for part in doc["meshes"][mesh]["primitives"]
              if doc["materials"][part["material"]]["name"] == "Partition cap weathered"
              and "TEXCOORD_0" in part["attributes"]]
    if not panels:
        raise ValueError(f"No UV-mapped panels found for {prefix}")
    material = deepcopy(doc["materials"][panels[0]["material"]])
    material["name"] = f"{prefix} worn enamel"
    texture = add_surface_wear(glb, material["name"], seed, 104, 119, 27)
    material["pbrMetallicRoughness"].update(
        baseColorFactor=color, baseColorTexture={"index": texture},
        metallicFactor=.25, roughnessFactor=.92)
    index = len(doc["materials"])
    doc["materials"].append(material)
    for part in panels:
        part["material"] = index
    return len(panels)


def finish_warehouse_storage(glb: Glb) -> int:
    """Distinguish the cargo from its shelves without touching mapped lids."""
    from finish_wasteland_surfaces import add_surface_wear

    doc = glb.doc
    materials = doc["materials"]
    steel = next(m["pbrMetallicRoughness"] for m in materials if m["name"] == "Wall269 worn steel PBR")
    wear = add_surface_wear(glb, "Warehouse cargo finish grain", 432, 151, 68, 23)
    palette = {
        "Rack deck": ((.30, .36, .40), steel["baseColorTexture"], .42),
        "Rack rail": ((.33, .22, .09), {"index": wear}, .31),
        "Cargo olive": ((.20, .23, .13), {"index": wear}, .12),
        "Cargo tan": ((.27, .19, .11), {"index": wear}, .12),
        "Cargo blue": ((.15, .20, .23), {"index": wear}, .12),
    }
    finishes = {}
    for label, (tint, texture, metallic) in palette.items():
        finishes[label] = len(materials)
        materials.append({"name": label, "pbrMetallicRoughness": {
            "baseColorFactor": [*tint, 1], "baseColorTexture": dict(texture),
            "metallicFactor": metallic, "roughnessFactor": .86,
        }})
    changed = 0
    for node in doc["nodes"]:
        name = node.get("name", "")
        rack = re.fullmatch(r"Warehouse pallet rack(?:\.[0-9]+)?", name)
        case = re.fullmatch(r"Warehouse rack cargo case(?:\.([0-9]+))?", name)
        if "mesh" not in node or not (rack or case):
            continue
        replacements = {"Partition cap": "Rack deck", "Rail steel": "Rack rail"}
        if case:
            order = int(case[1] or "0")
            replacements = {"Partition cap": ("Cargo olive", "Cargo tan", "Cargo blue")[(order // 3 + order % 3) % 3]}
        for part in doc["meshes"][node["mesh"]]["primitives"]:
            label = replacements.get(materials[part["material"]]["name"])
            if label and "TEXCOORD_0" in part["attributes"]:
                part["material"] = finishes[label]
                changed += 1
    if not changed:
        raise ValueError("No UV-mapped warehouse racks or cargo found")
    return changed


def finish_maintenance_conduits(glb: Glb) -> int:
    doc = glb.doc
    materials = doc["materials"]
    steel = next(m["pbrMetallicRoughness"] for m in materials if m["name"] == "Wall269 worn steel PBR")
    profiles = {
        "Tunnel aged conduit steel": ("Weathered conduit steel", [.24, .28, .30, 1], .45),
        "Partition cap": ("Oxidized conduit coupling", [.40, .25, .10, 1], .36),
    }
    replacements = {}
    for source, (name, tint, metallic) in profiles.items():
        replacements[source] = len(materials)
        materials.append({"name": name, "doubleSided": True, "pbrMetallicRoughness": {
            "baseColorFactor": tint, "baseColorTexture": dict(steel["baseColorTexture"]),
            "metallicRoughnessTexture": dict(steel["metallicRoughnessTexture"]),
            "metallicFactor": metallic, "roughnessFactor": .94,
        }})
    mesh_ids = {node["mesh"] for node in doc["nodes"] if "mesh" in node
                and re.match(r"^(northwest|center|southwest)_pipe(?:[ .]|$)", node.get("name", ""))}
    changed = 0
    for mesh in sorted(mesh_ids):
        for part in doc["meshes"][mesh]["primitives"]:
            material = materials[part["material"]]["name"]
            if material in replacements and "TEXCOORD_0" in part["attributes"]:
                part["material"] = replacements[material]
                changed += 1
    if not changed:
        raise ValueError("No UV-mapped maintenance conduits found")
    return changed


def finish(glb: Glb, profile: str = "transit", map_id: str = "") -> int:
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
    elif profile in {"cafe", "inner-cafe", "inner-penthouse", "inner-control-racks"}:
        expected = {"cafe": CAFE_CABINETS, "inner-cafe": {"north_server"},
                    "inner-penthouse": PENTHOUSE_FITTINGS, "inner-control-racks": CONTROL_RACKS}[profile]
        fittings = {node["name"]: node["mesh"] for node in glb.doc["nodes"]
                    if node.get("name") in expected}
        if fittings.keys() != expected:
            raise ValueError(f"Missing fittings: {expected - fittings.keys()}")
        mesh_ids = sorted(set(fittings.values()))
        surfaces = {"Cabinet worn enamel", "Interior service steel"}
        if profile == "inner-control-racks":
            surfaces = {"Equipment enamel", "Interior service steel"}
    elif profile == "interior-racks":
        mesh_ids = sorted({
            node["mesh"] for node in glb.doc["nodes"]
            if "mesh" in node and re.fullmatch(r"Warehouse pallet rack(?:\.[0-9]+)?", node.get("name", ""))
        })
        surfaces = {"Equipment enamel", "Interior service steel"}
    elif profile == "blacksite-worktops":
        surfaces = {"Brushed equipment worktop"}
    rack_enamel = RACK_ENAMEL[map_id] if profile == "interior-racks" else (.42, .47, .49)
    color_texture = steel["baseColorTexture"]
    if profile in {"clinic", "workshop", "platform", "blacksite-worktops"}:
        from finish_wasteland_surfaces import add_surface_wear

        if profile == "clinic":
            surfaces = {"Interior service steel", "Equipment enamel", "Brushed equipment worktop",
                        "Scanner blue steel enamel", "Cabinet worn enamel"}
            grain = "Clinic enamel grain"
        elif profile == "workshop":
            surfaces = {"Factory pipe support steel", "Factory console steel", "Factory edge enamel",
                        "Machined steel rollers", "Rail steel", "Brushed equipment worktop"}
            grain = "Workshop steel grain"
        elif profile == "platform":
            surfaces = {"Subway blue enamel seating", "Platform brushed handrail", "Brushed stair nosing"}
            grain = "Platform enamel grain"
        else:
            grain = "Blacksite brushed worktop grain"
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
                if profile in {"inner-control-racks", "interior-racks"}:
                    pbr["baseColorFactor"] = ([*rack_enamel, 1] if material["name"] == "Equipment enamel"
                                              else [.21, .26, .29, 1])
                    pbr["metallicFactor"] = .24
                elif profile == "blacksite-worktops":
                    pbr["baseColorFactor"] = [.23, .27, .30, 1]
                else:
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
    profiles.add_argument("--inner-control-racks", dest="profile", action="store_const", const="inner-control-racks")
    profiles.add_argument("--interior-racks", dest="profile", action="store_const", const="interior-racks")
    profiles.add_argument("--blacksite-worktops", dest="profile", action="store_const", const="blacksite-worktops")
    profiles.add_argument("--warehouse-storage", dest="profile", action="store_const", const="warehouse-storage")
    profiles.add_argument("--signal-panels", dest="profile", action="store_const", const="signal-panels")
    profiles.add_argument("--maintenance-conduits", dest="profile", action="store_const", const="maintenance-conduits")
    parser.set_defaults(profile="transit")
    args = parser.parse_args()
    model = Glb(args.source)
    if args.profile == "signal-panels":
        changed = finish_signal_panels(model, args.source.stem)
    elif args.profile == "warehouse-storage":
        changed = finish_warehouse_storage(model)
    elif args.profile == "maintenance-conduits":
        if args.source.stem != "cybercity_inner_12_maintenance_tunnel":
            parser.error("--maintenance-conduits is specific to Maintenance Tunnel 12")
        changed = finish_maintenance_conduits(model)
    else:
        changed = finish(model, args.profile, args.source.stem)
    print(f"Finished {changed} service surfaces")
    model.save(args.output)
