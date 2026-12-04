"""Lift dark albedo details on selected units at tactical scale."""
from io import BytesIO

from PIL import Image, ImageChops


PROFILES = {
    "enemy_mutant_04_four_arm_brawler": (.86, (1.07, 1.01, .96)),
    "enemy_starver_20_long_claw": (.79, (.95, 1.02, 1.13)),
    "enemy_starver_14_tech_worker": (.78, (.92, 1.02, 1.15)),
    "enemy_starver_19_corpse_soldier": (.84, (1.04, 1.07, .96)),
    "enemy_mutant_animal_05_six_leg_wolf": (.73, (.94, 1.06, 1.16)),
    "enemy_mutant_animal_20_bat_wing_dog": (.71, (1.11, 1.02, .94)),
    "enemy_raider_01_sawblade_marauder": (.72, (1.08, .99, .94)),
    "enemy_mutant_13_scrap_shield": (.82, (.94, 1.04, 1.14)),
    "vehicle_aerial_military_05_attack_hover_drone": (.67, (.94, 1.04, 1.14)),
    "vehicle_aerial_military_07_armored_recon_flyer": (.69, (.90, 1.05, 1.16)),
    "agent_diverse_19_drone_handler": (.72, (.88, 1.02, 1.24)),
    "agent_diverse_16_heavy_breacher": (.76, (.84, 1.03, 1.22)),
    "agent_diverse_02_longcoat_gunner": (.73, (.94, 1.05, 1.23)),
    "vehicle_terrestrial_military_09_anti_air_truck": (.66, (.97, 1.12, 1.19)),
    "vehicle_terrestrial_military_07_drone_command_halftrack": (.78, (.92, 1.03, 1.22)),
    "vehicle_aerial_military_05_attack_hover_drone_crashed": (.83, (.91, 1.03, 1.17)),
    "vehicle_aerial_military_09_electronic_warfare_drone_crashed": (.77, (.94, 1.05, 1.16)),
}


def olive_fabric_mask(albedo):
    hue, saturation, _ = albedo.convert("HSV").split()
    hue_weight = hue.point([round(255 * max(0, min(1, (h - 17) / 9, (55 - h) / 9)))
                            for h in range(256)])
    saturation_weight = saturation.point([round(255 * max(0, min(1, (s - 22) / 32)))
                                          for s in range(256)])
    return ImageChops.multiply(hue_weight, saturation_weight)


def dark_fabric_mask(albedo):
    _, saturation, value = albedo.convert("HSV").split()
    saturation_weight = saturation.point([round(255 * max(0, min(1, (115 - s) / 55)))
                                          for s in range(256)])
    value_weight = value.point([round(255 * max(0, min(1, (v - 12) / 20, (125 - v) / 38)))
                                for v in range(256)])
    return ImageChops.multiply(saturation_weight, value_weight)


def grade_albedo(model, key):
    gamma, gains = PROFILES[key]
    doc = model.doc
    materials = doc["materials"]
    if key == "agent_diverse_16_heavy_breacher":
        # The cloth profile belongs to the body, even when the rifle has its own atlas.
        body, = [node for node in doc["nodes"] if node.get("name") == "geometry_0" and "skin" in node]
        materials = [materials[primitive["material"]] for primitive in doc["meshes"][body["mesh"]]["primitives"]]
    primary_texture, = {
        base_color["index"]
        for material in materials
        if (base_color := material.get("pbrMetallicRoughness", {}).get("baseColorTexture"))
        and base_color.get("texCoord", 0) == 0
    }
    texture = doc["textures"][primary_texture]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        rgba = source.convert("RGBA")
    tables = [min(255, round(255 * (value / 255) ** gamma * gain))
              for gain in gains for value in range(256)]
    graded = rgba.point(tables + list(range(256)))
    if key in {"agent_diverse_19_drone_handler", "agent_diverse_16_heavy_breacher",
               "vehicle_terrestrial_military_09_anti_air_truck"}:
        graded = Image.composite(graded, rgba, olive_fabric_mask(rgba))
    elif key == "agent_diverse_02_longcoat_gunner":
        graded = Image.composite(graded, rgba, dark_fabric_mask(rgba))
    if graded.getextrema()[3] == (255, 255):
        graded = graded.convert("RGB")
    encoded = BytesIO()
    graded.save(encoded, "PNG", optimize=True)
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    image.update(bufferView=len(doc["bufferViews"]), mimeType="image/png")
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getvalue())
