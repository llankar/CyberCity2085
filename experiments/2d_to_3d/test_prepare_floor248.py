from PIL import Image

from prepare_floor248 import (
    prepare, restore_bridge_access_paving, restore_cafe_gaming_floor,
    restore_cratered_foundations, restore_cratered_quayside,
)


def test_inner_cafe_floor_reuses_aisle_art_only_under_central_table():
    original = Image.new("RGB", (960, 540), "#53504b")
    floor = Image.new("RGB", original.size, "#8c8275")
    mask = Image.new("L", original.size, 255)
    survey = {"canvas_size": [960, 540], "walls": [
        {"id": "central_table", "rect": [439, 229, 498, 361]},
    ]}
    repaired = restore_cafe_gaming_floor(floor, original, survey, mask,
                                       "cybercity_inner_11_cyber_cafe")
    assert repaired.getpixel((470, 290)) == original.getpixel((470, 290))
    assert repaired.getpixel((510, 290)) == floor.getpixel((510, 290))


def test_inner_penthouse_rug_reuses_pattern_inside_table_footprint():
    original = Image.new("RGB", (960, 540), "#53504b")
    original.paste("#70543a", (435, 241, 501, 265))
    floor = Image.new("RGB", original.size, "#222222")
    survey = {"canvas_size": [960, 540], "walls": [
        {"id": "coffee_table", "rect": [449, 196, 490, 239]},
    ]}
    repaired = restore_cafe_gaming_floor(floor, original, survey,
                                       Image.new("L", floor.size, 255),
                                       "cybercity_inner_10_penthouse_atrium")
    assert repaired.getpixel((470, 218)) == (112, 84, 58)
    assert repaired.getpixel((470, 242)) == floor.getpixel((470, 242))


def test_penthouse_floor_keeps_the_fountain_and_retiles_planter_footprint():
    original = Image.new("RGB", (960, 540), "#53504b")
    floor = Image.new("RGB", original.size, "#8c8275")
    survey = {"canvas_size": [960, 540], "walls": [
        {"id": "center_planter_w", "rect": [396, 225, 426, 303]},
        {"id": "center_fountain", "rect": [448, 254, 513, 345]},
    ]}
    repaired = restore_cafe_gaming_floor(floor, original, survey,
                                       Image.new("L", floor.size, 255),
                                       "city_interior_penthouse_atrium")
    assert repaired.getpixel((411, 260)) == original.getpixel((411, 260))
    assert repaired.crop((448, 254, 513, 345)).tobytes() == floor.crop((448, 254, 513, 345)).tobytes()


def test_cafe_floor_preserves_aisles_and_unreplaced_furniture():
    original = Image.new("RGB", (960, 540), "#53504b")
    floor = Image.new("RGB", original.size, "#8c8275")
    mask = Image.new("L", original.size, 0)
    north = (366, 194, 624, 252)
    south = (360, 278, 623, 337)
    mask.paste(255, north)
    survey = {"canvas_size": [960, 540], "walls": [
        {"id": "gaming_row_n", "rect": north},
        {"id": "gaming_row_s", "rect": south},
    ]}

    repaired = restore_cafe_gaming_floor(floor, original, survey, mask)

    assert repaired.getpixel((480, 220)) == original.getpixel((480, 220))
    assert repaired.getpixel((480, 260)) == floor.getpixel((480, 260))
    assert repaired.crop(south).tobytes() == floor.crop(south).tobytes()


def test_bridge_access_paving_preserves_unmasked_street():
    original = Image.new("RGB", (960, 540), "#34373a")
    floor = Image.new("RGB", original.size, "#706859")
    mask = Image.new("L", original.size, 0)
    mask.paste(255, (24, 51, 74, 171))
    survey = {
        "canvas_size": [960, 540],
        "walls": [{"id": "nw_tower", "rect": [24, 51, 126, 171]}],
    }

    repaired = restore_bridge_access_paving(floor, original, survey, mask)

    assert repaired.getpixel((56, 90)) == original.getpixel((56, 90))
    assert repaired.crop((74, 51, 126, 171)).tobytes() == floor.crop((74, 51, 126, 171)).tobytes()


def test_cratered_foundation_detail_stays_inside_repair_mask():
    original = Image.new("RGB", (960, 540), "#53504b")
    floor = Image.new("RGB", original.size, "#8c8275")
    mask = Image.new("L", original.size, 0)
    mask.paste(255, (20, 20, 60, 60))
    survey = {
        "canvas_size": [960, 540],
        "walls": [{"id": "nw_ruin", "rect": [10, 10, 90, 90]}],
    }

    repaired = restore_cratered_foundations(floor, original, survey, mask)

    assert repaired.getpixel((40, 40)) == original.getpixel((40, 40))
    assert repaired.crop((60, 10, 90, 90)).tobytes() == floor.crop((60, 10, 90, 90)).tobytes()


def test_cratered_quayside_detail_preserves_unmasked_water():
    original = Image.new("RGB", (960, 540), "#53504b")
    floor = Image.new("RGB", original.size, "#29434d")
    mask = Image.new("L", original.size, 0)
    mask.paste(255, (845, 359, 880, 400))
    survey = {
        "canvas_size": [960, 540],
        "walls": [{"id": "crane_se", "rect": [845, 359, 912, 431]}],
    }

    repaired = restore_cratered_quayside(floor, original, survey, mask)

    assert repaired.getpixel((862, 380)) == original.getpixel((862, 380))
    assert repaired.crop((880, 359, 912, 431)).tobytes() == floor.crop((880, 359, 912, 431)).tobytes()


def test_open_guardrail_mask_preserves_road_between_segments():
    original = Image.new("RGB", (100, 100), "white")
    survey = {
        "canvas_size": [50, 50],
        "walls": [{"id": "ramp_guardrail", "points": [[5, 5], [5, 30], [40, 30]], "width": 3}],
    }
    _, mask = prepare(original, survey)

    assert mask[35, 10] == 255
    assert mask[60, 40] == 255
    assert mask[35, 40] == 0
    assert mask[15, 75] == 0


def test_water_polygon_is_preserved_as_ground_art():
    original = Image.new("RGB", (100, 100), "blue")
    survey = {
        "canvas_size": [100, 100],
        "walls": [
            {"id": "basin", "kind": "water", "polygon": [[0, 0], [42, 0], [42, 62], [0, 62]]},
            {"id": "container", "rect": [58, 20, 78, 36]},
        ],
    }
    repaired, mask = prepare(original, survey)

    assert not mask[:, :43].any()
    assert mask[28, 68] == 255
    assert repaired.crop((0, 0, 43, 100)).tobytes() == original.crop((0, 0, 43, 100)).tobytes()


def test_side_wall_mask_requires_explicit_replacement():
    original = Image.new("RGB", (40, 40), "white")
    survey = {
        "canvas_size": [40, 40],
        "walls": [{"id": "west_wall", "rect": [0, 5, 4, 35]}],
    }
    _, retained = prepare(original, survey)
    _, replaced = prepare(original, survey, include_side_walls=True)

    assert not retained.any()
    assert replaced[15, 2] == 255
    assert replaced[15, 5] == 0


def test_civic_planter_mask_preserves_the_adjacent_diagonal_walkway():
    original = Image.new("RGB", (100, 100), "white")
    survey = {
        "canvas_size": [100, 100],
        "walls": [{"id": "planter_nw", "polygon": [[10, 10], [70, 10], [10, 70]]}],
    }
    _, mask = prepare(original, survey)

    assert mask[25, 25] == 255
    assert mask[55, 55] == 0
def test_skiff_water_repair_preserves_the_surrounding_quay():
    from PIL import Image, ImageDraw
    from prepare_floor248 import restore_cratered_skiff_water

    water = (21, 60, 75)
    trace = (8, 12, 14)
    floor = Image.new("RGB", (960, 540), water)
    draw = ImageDraw.Draw(floor)
    draw.rectangle((623, 407, 644, 425), fill=trace)
    draw.rectangle((688, 473, 701, 488), fill=trace)
    draw.rectangle((710, 365, 746, 428), fill=(120, 110, 97))
    restored = restore_cratered_skiff_water(floor)
    assert restored.getpixel((633, 415)) == water
    assert restored.getpixel((694, 480)) == water
    assert restored.crop((710, 365, 747, 429)).tobytes() == floor.crop((710, 365, 747, 429)).tobytes()

def test_metro_kiosk_repair_preserves_the_adjacent_track():
    from PIL import ImageDraw
    from prepare_floor248 import restore_metro_kiosk_floor

    pavement = (85, 95, 105)
    floor = Image.new("RGB", (960, 540), pavement)
    draw = ImageDraw.Draw(floor)
    draw.rectangle((443, 207, 519, 259), fill=(15, 20, 25))
    draw.rectangle((0, 282, 959, 305), fill=(130, 102, 52))

    restored = restore_metro_kiosk_floor(floor)

    assert restored.getpixel((480, 233)) == pavement
    assert restored.crop((0, 282, 960, 306)).tobytes() == floor.crop((0, 282, 960, 306)).tobytes()


def test_convoy_truck_paving_preserves_road_markings_and_shoulders():
    from PIL import ImageDraw
    from prepare_floor248 import restore_convoy_truck_paving

    asphalt = (70, 75, 79)
    floor = Image.new("RGB", (980, 552), asphalt)
    draw = ImageDraw.Draw(floor)
    draw.rectangle((0, 234, 979, 238), fill=(200, 150, 43))
    draw.rectangle((0, 320, 979, 551), fill=(96, 71, 44))
    for x in (100, 328, 500, 662, 840):
        draw.rectangle((x, 239, x + 20, 270), fill=(127, 93, 62))

    repaired = restore_convoy_truck_paving(floor)

    for x in (100, 328, 500, 662, 840):
        assert repaired.getpixel((x + 10, 260)) == asphalt
        assert repaired.getpixel((x + 10, 244)) == asphalt
    for bounds in ((0, 234, 980, 239), (0, 320, 980, 552)):
        assert repaired.crop(bounds).tobytes() == floor.crop(bounds).tobytes()


def test_server_room_cutaway_paving_preserves_service_grilles():
    from PIL import ImageDraw
    from prepare_floor248 import restore_server_room_paving

    floor = Image.new("RGB", (980, 552), (70, 75, 80))
    draw = ImageDraw.Draw(floor)
    for x in (225, 310, 668, 742):
        for y in (166, 346):
            draw.rectangle((x, y, x + 12, y + 15), fill=(24, 27, 35))
    draw.rectangle((259, 117, 280, 425), fill=(12, 27, 42))
    draw.rectangle((473, 370, 490, 388), fill=(24, 27, 35))

    repaired = restore_server_room_paving(floor)

    for point in [(x + 5, y + 5) for x in (225, 310, 668, 742) for y in (166, 346)] + [(480, 380)]:
        assert repaired.getpixel(point)[0] >= 67
    bounds = (259, 117, 281, 426)
    assert repaired.crop(bounds).tobytes() == floor.crop(bounds).tobytes()


def test_inner_server_room_repairs_rack_bays_without_changing_cable_trunks():
    from PIL import ImageDraw
    from prepare_floor248 import restore_inner_server_room_paving

    floor = Image.new("RGB", (980, 552), (70, 75, 80))
    draw = ImageDraw.Draw(floor)
    for x in (350, 425, 515, 615):
        for y in (190, 315):
            draw.rectangle((x, y, x + 12, y + 15), fill=(24, 27, 35))
    draw.rectangle((654, 150, 707, 426), fill=(120, 63, 24))

    repaired = restore_inner_server_room_paving(floor)

    for x in (355, 430, 520, 620):
        for y in (195, 320):
            assert repaired.getpixel((x, y))[0] >= 67
    bounds = (653, 149, 708, 427)
    assert repaired.crop(bounds).tobytes() == floor.crop(bounds).tobytes()


def test_factory_equipment_paving_retains_adjacent_safety_markings():
    from PIL import ImageDraw
    from prepare_floor248 import restore_factory_equipment_paving

    floor = Image.new("RGB", (980, 552), (70, 75, 80))
    draw = ImageDraw.Draw(floor)
    centers = ((378, 85), (598, 85), (376, 405), (607, 405))
    for x, y in centers:
        draw.rectangle((x - 5, y - 5, x + 5, y + 5), fill=(120, 84, 40))
    draw.rectangle((352, 51, 357, 435), fill=(188, 130, 25))

    repaired = restore_factory_equipment_paving(floor)

    for x, y in centers:
        assert repaired.getpixel((x, y))[0] <= 73
    bounds = (352, 51, 358, 436)
    assert repaired.crop(bounds).tobytes() == floor.crop(bounds).tobytes()


def test_inner_warehouse_recovers_grain_without_replacing_light_or_paint():
    from PIL import ImageDraw, ImageStat
    from prepare_floor248 import restore_inner_warehouse_paving

    floor = Image.new("RGB", (980, 552), (44, 49, 56))
    draw = ImageDraw.Draw(floor)
    draw.rectangle((246, 363, 281, 387), fill=(120, 130, 140))
    for x in range(246, 282, 4):
        draw.line((x, 363, x, 387), fill=(150, 160, 170), width=2)
    draw.rectangle((330, 322, 346, 325), fill=(215, 164, 30))

    repaired = restore_inner_warehouse_paving(floor)

    area = repaired.crop((308, 332, 356, 344))
    assert ImageStat.Stat(area).stddev[0] > 4
    assert abs(ImageStat.Stat(area).mean[0] - 44) < 3
    assert repaired.getpixel((340, 323)) == floor.getpixel((340, 323))
    assert repaired.crop((0, 0, 210, 550)).tobytes() == floor.crop((0, 0, 210, 550)).tobytes()


def test_maintenance_conduit_restores_deck_grain_without_touching_adjacent_paint():
    from PIL import ImageDraw, ImageStat
    from prepare_floor248 import restore_maintenance_conduit_floor

    floor = Image.new("RGB", (960, 540), (52, 48, 41))
    draw = ImageDraw.Draw(floor)
    draw.rectangle((430, 284, 432, 472), fill=(195, 130, 23))
    for x in range(465, 480, 2):
        draw.line((x, 300, x, 341), fill=(105, 108, 112))
    for x in range(190, 234, 2):
        draw.line((x, 218, x, 238), fill=(98, 102, 106))
    for x in range(155, 189, 2):
        draw.line((x, 340, x, 367), fill=(98, 102, 106))
    repaired = restore_maintenance_conduit_floor(floor)
    crop = repaired.crop((443, 308, 454, 350))
    assert ImageStat.Stat(crop).stddev[0] > 4
    assert abs(ImageStat.Stat(crop).mean[0] - 52) < 5
    assert ImageStat.Stat(repaired.crop((180, 175, 270, 182))).stddev[0] > 4
    assert ImageStat.Stat(repaired.crop((161, 299, 190, 304))).stddev[0] > 4
    bounds = (428, 284, 434, 472)
    assert repaired.crop(bounds).tobytes() == floor.crop(bounds).tobytes()


def test_vault_rack_floor_restores_eight_footprints_and_keeps_central_aisle():
    from PIL import ImageDraw, ImageStat
    from prepare_floor248 import restore_data_vault_rack_floor

    floor = Image.new("RGB", (960, 540), (47, 51, 57))
    draw = ImageDraw.Draw(floor)
    for x in range(142, 157, 2):
        draw.line((x, 120, x, 166), fill=(125, 129, 135))
    repaired = restore_data_vault_rack_floor(floor)
    for x in (185, 280, 686, 748):
        for y in (135, 340):
            grain = ImageStat.Stat(repaired.crop((x - 6, y, x + 6, y + 20)))
            assert grain.stddev[0] > 4 and abs(grain.mean[0] - 47) < 6
    aisle = (306, 90, 660, 450)
    assert repaired.crop(aisle).tobytes() == floor.crop(aisle).tobytes()


def test_vault_core_restores_deck_inside_the_rim_only():
    from PIL import ImageDraw, ImageStat
    from prepare_floor248 import restore_data_vault_core_floor

    floor = Image.new("RGB", (960, 540), (33, 54, 91))
    draw = ImageDraw.Draw(floor)
    for x in range(402, 425, 2):
        draw.line((x, 245, x, 284), fill=(84, 105, 142))
    repaired = restore_data_vault_core_floor(floor)
    detail = ImageStat.Stat(repaired.crop((461, 247, 501, 278)))
    assert detail.stddev[2] > 4 and abs(detail.mean[2] - 91) < 5
    assert repaired.getpixel((437, 224)) == floor.getpixel((437, 224))
    rim = (525, 222, 537, 307)
    assert repaired.crop(rim).tobytes() == floor.crop(rim).tobytes()
