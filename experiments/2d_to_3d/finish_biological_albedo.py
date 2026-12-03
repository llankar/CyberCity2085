"""Lift dark albedo details on selected units at tactical scale."""
from io import BytesIO

from PIL import Image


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
}


def grade_albedo(model, key):
    gamma, gains = PROFILES[key]
    doc = model.doc
    pbr, = (
        material["pbrMetallicRoughness"]
        for material in doc["materials"]
        if "baseColorTexture" in material.get("pbrMetallicRoughness", {})
    )
    texture = doc["textures"][pbr["baseColorTexture"]["index"]]
    image = doc["images"][texture["source"]]
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    with Image.open(BytesIO(model.bin[start:start + view["byteLength"]])) as source:
        rgba = source.convert("RGBA")
    tables = [min(255, round(255 * (value / 255) ** gamma * gain))
              for gain in gains for value in range(256)]
    graded = rgba.point(tables + list(range(256)))
    if graded.getextrema()[3] == (255, 255):
        graded = graded.convert("RGB")
    encoded = BytesIO()
    graded.save(encoded, "PNG", optimize=True)
    model.bin.extend(b"\0" * (-len(model.bin) % 4))
    image.update(bufferView=len(doc["bufferViews"]), mimeType="image/png")
    doc["bufferViews"].append({"buffer": 0, "byteOffset": len(model.bin), "byteLength": encoded.tell()})
    model.bin.extend(encoded.getvalue())
