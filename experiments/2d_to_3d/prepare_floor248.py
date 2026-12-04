"""Remove source prop drawings only under surveyed replacement rectangles on E:."""
import json,hashlib,argparse,math
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
from blender.dockside_vessels import VESSEL_OUTLINES
from blender.freight_stock import SOUTH_SIDING_LOADS
from blender.waterfront_skiffs import SKIFFS
ROOT=Path(__file__).resolve().parents[2];LAB=Path('E:/CyberCity2085-3d-lab')
NAME='city_interior_research_lab'

def prepare(source,survey,*,include_side_walls=False):
    original=np.asarray(source.convert('RGB')).copy();height,width=original.shape[:2]
    mask=np.zeros((height,width),dtype=np.uint8)
    sx=width/survey['canvas_size'][0];sy=height/survey['canvas_size'][1]
    for item in survey['walls']:
        if not include_side_walls and item['id'] in ('west_wall','east_wall'):continue
        if item.get('kind') == 'water':continue
        if 'polygon' in item:
            points=np.array([[round(x*sx),round(y*sy)] for x,y in item['polygon']],dtype=np.int32)
            cv2.fillPoly(mask,[points],255)
        elif 'rect' in item:
            x1,y1,x2,y2=item['rect']
            mask[round(y1*sy):round(y2*sy),round(x1*sx):round(x2*sx)]=255
        elif 'points' in item:
            points=np.array([[round(x*sx),round(y*sy)] for x,y in item['points']],dtype=np.int32)
            cv2.polylines(mask,[points],False,255,max(1,round(item['width']*(sx+sy)/2)))
    # Inferred hidden floor, not recovered authentic art. Work at survey scale;
    # write back only masked pixels so original corridors are byte-identical.
    small=cv2.resize(original,tuple(survey['canvas_size']),interpolation=cv2.INTER_AREA)
    smallmask=cv2.resize(mask,tuple(survey['canvas_size']),interpolation=cv2.INTER_NEAREST)
    repaired=cv2.inpaint(small,smallmask,5,cv2.INPAINT_TELEA)
    repaired=cv2.resize(repaired,(width,height),interpolation=cv2.INTER_CUBIC)
    result=original.copy();result[mask>0]=repaired[mask>0]
    return Image.fromarray(result),mask


def restore_surface_detail(floor, mask, sample, tile_size):
    tile = sample.convert("L").resize((tile_size,tile_size), Image.Resampling.LANCZOS)
    soft = tile.filter(ImageFilter.GaussianBlur(max(1, tile_size*.035)))
    detail = ImageChops.subtract(tile, soft, scale=1.35, offset=128)
    texture = Image.new("L", floor.size, 128)
    for row, y in enumerate(range(0, floor.height, tile_size)):
        for column, x in enumerate(range(0, floor.width, tile_size)):
            piece = ImageOps.mirror(detail) if column % 2 else detail
            texture.paste(ImageOps.flip(piece) if row % 2 else piece, (x,y))
    textured = ImageChops.add(floor, Image.merge("RGB", (texture,texture,texture)), offset=-128)
    mask_image = Image.fromarray(mask)
    alpha = ImageChops.multiply(mask_image, mask_image.filter(ImageFilter.GaussianBlur(4)))
    return Image.composite(textured, floor, alpha)


TECH_MARKET_DONORS = {
    "western_canopy": (750, 228, 818, 318),
    "western_red_stall": (458, 493, 508, 550),
    "north_eastern_shops": (1309, 147, 1356, 207),
    "east_corner_shop": (1475, 403, 1520, 461),
    "central_market_stall": (1010, 356, 1076, 436),
    "east_center_market": (1320, 616, 1414, 648),
    "south_center_market": (1062, 904, 1120, 980),
    "southeast_large_canopy": (1414, 836, 1460, 914),
}

# Sample clean asphalt on each original and restrict the grain to road vehicles.
ROAD_GRAIN_SAMPLES = {
    "_ruined_downtown": ((453,247,483,281), (0,540)),
    "_downtown_intersection": ((449,215,472,243), (0,540)),
    "_parking_garage": ((285,213,309,239), (0,540)),
    "_convoy_crossing": ((202,209,230,230), (160,368)),
    "_wrecked_highway": ((453,281,484,307), (190,345)),
}

WATERFRONT_WRECKS = (
    {"id": "west_edge_wreck_art", "polygon": [
        (0,385), (40,364), (86,353), (153,340), (203,339),
        (214,351), (202,387), (159,426), (79,474), (0,503),
    ]},
    {"id": "west_basin_wreck_art", "polygon": [
        (251,470), (257,450), (319,384), (337,380), (352,391),
        (352,418), (303,491), (275,501), (247,475),
    ]},
    {"id": "east_basin_wreck_art", "polygon": [
        (511,479), (512,404), (521,363), (542,350), (566,354),
        (580,369), (575,439), (560,495), (532,511),
    ]},
)

DOWNTOWN_WRECK_ART = (
    {"id": "east_curb_wreck_art", "polygon": [
        (582,182), (639,171), (648,174), (696,165), (708,184),
        (697,198), (645,205), (586,208),
    ]},
    {"id": "north_edge_wreck_art", "polygon": [
        (544,40), (579,16), (600,31), (592,51), (556,68), (542,58),
    ]},
    {"id": "south_crossing_wreck_art", "polygon": [
        (503,386), (518,371), (553,399), (565,415), (549,435), (522,410),
    ]},
    {"id": "west_curb_wreck_art", "polygon": [
        (246,325), (281,324), (310,338), (308,353), (282,361), (244,353),
    ]},
)

BURNED_MARKET_AWNING_ART = (
    {"id": "stall_north_awning_art", "polygon": [
        (325,68), (379,68), (385,96), (371,103), (326,99),
    ]},
    {"id": "stall_east_awning_art", "polygon": [
        (709,313), (730,317), (739,351), (730,369), (714,364),
    ]},
)

FLOODED_CIVIC_WRECK_ART = (
    {"id": "southwest_curb_wreck_art", "polygon": [
        (88,402), (98,386), (125,375), (144,388), (135,402), (107,426), (93,423),
    ]},
    {"id": "north_curb_wreck_art", "polygon": [
        (578,101), (593,79), (609,73), (621,83), (615,99), (593,123), (583,118),
    ]},
)


def restore_donor_pavement(floor, original, survey, donors, *, water_only=False, repair_mask=None,
                          opacity=.82, preserve_lighting=False):
    floor = floor.copy()
    original = original.convert("RGB")
    cw, ch = survey["canvas_size"]
    sx, sy = floor.width/cw, floor.height/ch

    def pixel(point):
        return round(point[0]*sx), round(point[1]*sy)

    for row in survey["walls"]:
        if row["id"] not in donors:
            continue
        x1,y1,x2,y2 = donors[row["id"]]
        donor = original.crop((*pixel((x1,y1)), *pixel((x2,y2))))
        points = None
        if "rect" in row:
            x1, y1, x2, y2 = row["rect"]
            left, top = pixel((x1, y1))
            right, bottom = pixel((x2, y2))
        else:
            points = [pixel(point) for point in row["polygon"]]
            xs, ys = zip(*points)
            left, top = min(xs), min(ys)
            right, bottom = max(xs)+1, max(ys)+1
        patch = Image.new("RGB", (right-left,bottom-top))
        mirror = ImageOps.mirror(donor)
        for iy,y in enumerate(range(0,patch.height,donor.height)):
            for ix,x in enumerate(range(0,patch.width,donor.width)):
                tile = mirror if ix % 2 else donor
                patch.paste(ImageOps.flip(tile) if iy % 2 else tile, (x,y))
        if preserve_lighting:
            # Transfer only the smaller-scale paving texture, keeping the baked light and shadow.
            low_frequency = patch.filter(ImageFilter.GaussianBlur(radius=2.2 * min(sx, sy)))
            recipient = floor.crop((left, top, right, bottom))
            detail = np.asarray(patch, dtype=np.int16) - np.asarray(low_frequency, dtype=np.int16)
            patch = Image.fromarray(np.clip(np.asarray(recipient, dtype=np.int16) + detail, 0, 255).astype(np.uint8))
        mask = Image.new("L", patch.size, 255 if points is None else 0)
        if points is not None:
            ImageDraw.Draw(mask).polygon([(x-left,y-top) for x,y in points], fill=255)
        if water_only:
            water = Image.new("L", patch.size)
            draw = ImageDraw.Draw(water)
            for area in survey["walls"]:
                if area.get("kind") == "water":
                    draw.polygon([(x-left,y-top) for x,y in map(pixel, area["polygon"])], fill=255)
            mask = Image.fromarray(np.minimum(np.asarray(mask), np.asarray(water)))
        # Fade inward from the outline so the donor cannot create a sharp
        # brightness step where its paving meets the original floor.
        padded = np.pad(np.asarray(mask), 1)
        distance = cv2.distanceTransform(padded, cv2.DIST_L2, 5)[1:-1, 1:-1]
        feather = max(2, min((16 if water_only else 8)*min(sx, sy), min(patch.size)/4))
        weight = np.clip((distance-1)/feather, 0, 1)
        weight = weight*weight*(3-2*weight)
        alpha = Image.fromarray(np.rint(weight*(255*opacity)).astype(np.uint8))
        if repair_mask is not None:
            alpha = ImageChops.multiply(alpha, repair_mask.crop((left, top, right, bottom)))
        floor.paste(patch,(left,top),alpha)
    return floor

def restore_metro_kiosk_floor(floor):
    """Continue concourse paving beneath the removable information kiosk."""
    survey = {"canvas_size": (960, 540), "walls": [
        {"id": "center_kiosk", "rect": (426, 190, 536, 276)},
    ]}
    return restore_donor_pavement(floor, floor, survey, {"center_kiosk": (393, 210, 424, 263)}, opacity=1.0)


def restore_convoy_truck_paving(floor):
    """Rebuild the asphalt exposed when one of the five convoy trucks fades."""
    footprints = {
        "convoy_w": (62, 229, 194, 281),
        "convoy_mw": (275, 229, 446, 282),
        "convoy_me": (455, 230, 564, 281),
        "convoy_e": (607, 230, 729, 286),
        "convoy_far_e": (772, 230, 904, 289),
    }
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": name, "rect": bounds} for name, bounds in footprints.items()
    ]}
    donors = {
        "convoy_w": (58, 200, 187, 225),
        "convoy_mw": (274, 194, 423, 222),
        "convoy_me": (578, 194, 647, 222),
        "convoy_e": (660, 195, 790, 221),
        "convoy_far_e": (813, 196, 958, 223),
    }
    hue, saturation, value = floor.convert("HSV").split()
    hue_mask = hue.point([255 if 20 <= h <= 46 else 0 for h in range(256)])
    bright = value.point([0 if v < 176 else 255 for v in range(256)])
    vivid = saturation.point([0 if s < 150 else 255 for s in range(256)])
    marking = ImageChops.multiply(ImageChops.multiply(hue_mask, bright), vivid)
    # Keep bright, saturated paint pixels while replacing the dull brown halo.
    return restore_donor_pavement(
        floor, floor, survey, donors, repair_mask=ImageOps.invert(marking), opacity=1.0)


def restore_server_room_paving(floor):
    """Continue the service tiles beneath Server Room's cutaway cabinets."""
    bays = ((208, 256), (287, 351), (648, 698), (723, 768))
    donor_columns = ((358, 382), (399, 418), (598, 622), (773, 797))
    footprints = {}
    donors = {}
    for row, (top, bottom) in enumerate(((123, 250), (298, 425))):
        for column, ((left, right), (sample_left, sample_right)) in enumerate(zip(bays, donor_columns)):
            name = f"server_bay_{row}_{column}"
            footprints[name] = (left, top, right, bottom)
            donors[name] = (sample_left, top, sample_right, bottom)
    footprints["center_console"] = (427, 352, 552, 409)
    donors["center_console"] = (599, 354, 622, 410)
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": name, "rect": bounds} for name, bounds in footprints.items()
    ]}
    return restore_donor_pavement(floor, floor, survey, donors, opacity=.96)


def restore_inner_server_room_paving(floor):
    """Rebuild the four rows of steel under the eight removable Inner 05 racks."""
    bays = ((338, 386), (407, 451), (502, 550), (599, 648))
    sample_columns = ((316, 334), (389, 405), (552, 572), (574, 597))
    footprints = {}
    donors = {}
    for row, (top, bottom) in enumerate(((153, 275), (278, 397))):
        for column, ((left, right), (sample_left, sample_right)) in enumerate(zip(bays, sample_columns)):
            name = f"inner_rack_{row}_{column}"
            footprints[name] = (left, top, right, bottom)
            donors[name] = (sample_left, top + 8, sample_right, bottom - 8)
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": name, "rect": bounds} for name, bounds in footprints.items()
    ]}
    return restore_donor_pavement(floor, floor, survey, donors, opacity=.96)


def restore_factory_equipment_paving(floor):
    """Continue the floor plates beneath Factory Floor's racks and consoles."""
    repairs = {
        "north_left_shelf": ((360, 51, 403, 124), (413, 74, 441, 118)),
        "north_right_shelf": ((573, 51, 623, 124), (649, 104, 681, 123)),
        "west_console": ((358, 376, 398, 435), (200, 307, 232, 352)),
        "east_console": ((590, 376, 626, 434), (637, 382, 672, 428)),
    }
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": name, "rect": bounds} for name, (bounds, _) in repairs.items()
    ]}
    return restore_donor_pavement(floor, floor, survey,
        {name: sample for name, (_, sample) in repairs.items()}, opacity=.96)


def restore_data_vault_rack_floor(floor):
    """Restore deck detail in the footprints of the eight cutaway server banks."""
    donor = (142, 120, 157, 167)
    footprints = {
        f"rack_{column}_{row}": (left, top, right, bottom)
        for column, (left, right) in enumerate(((167, 208), (259, 301), (666, 708), (728, 771)))
        for row, (top, bottom) in enumerate(((94, 221), (289, 449)))
    }
    survey = {
        "canvas_size": (960, 540),
        "walls": [{"id": name, "rect": bounds} for name, bounds in footprints.items()],
    }
    return restore_donor_pavement(floor, floor, survey, dict.fromkeys(footprints, donor),
                                 opacity=1.0, preserve_lighting=True)


def restore_data_vault_core_floor(floor):
    """Regrain the exposed octagonal footprint without repainting the rim."""
    survey = {
        "canvas_size": (960, 540),
        "walls": [{"id": "core", "polygon": [
            (447, 222), (513, 222), (524, 238), (524, 289),
            (510, 305), (450, 305), (436, 289), (436, 238),
        ]}],
    }
    return restore_donor_pavement(floor, floor, survey, {"core": (402, 245, 425, 285)},
                                 opacity=1.0, preserve_lighting=True)


def restore_maintenance_conduit_floor(floor):
    # Use the projected pipe and elbow footprints. The strips avoid the
    # detailed cable runs drawn alongside the conduits.
    repairs = {
        "center_pipe": ((434, 274, 462, 480), (465, 300, 480, 342)),
        "northwest_pipe": ((153, 171, 334, 185), (190, 218, 234, 239)),
        "northwest_elbow": ((319, 182, 335, 209), (237, 218, 275, 238)),
        "southwest_pipe": ((150, 295, 211, 307), (155, 340, 189, 368)),
        "southwest_elbow": ((195, 307, 211, 336), (155, 340, 189, 368)),
    }
    survey = {
        "canvas_size": (960, 540),
        "walls": [{"id": name, "rect": footprint} for name, (footprint, _) in repairs.items()],
    }
    return restore_donor_pavement(
        floor, floor, survey, {name: donor for name, (_, donor) in repairs.items()},
        opacity=1.0, preserve_lighting=True,
    )


def restore_inner_warehouse_paving(floor):
    """Bring back floor detail beneath the central cutaway racks and benches."""
    repairs = {
        "north_rack_bank": ((218, 125, 404, 301), (250, 365, 288, 393)),
        "center_rack": ((403, 161, 435, 303), (204, 148, 218, 192)),
        "west_bench": ((285, 304, 400, 357), (246, 363, 282, 388)),
        "middle_bench": ((541, 240, 626, 297), (560, 298, 596, 313)),
        "southwest_bench": ((307, 387, 401, 453), (261, 405, 292, 442)),
    }
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": name, "rect": bounds} for name, (bounds, _) in repairs.items()
    ]}
    hue, saturation, value = floor.convert("HSV").split()
    paint = ImageChops.multiply(
        hue.point([255 if 20 <= h <= 46 else 0 for h in range(256)]),
        ImageChops.multiply(saturation.point([255 if s >= 120 else 0 for s in range(256)]),
                            value.point([255 if v >= 150 else 0 for v in range(256)])),
    )
    return restore_donor_pavement(
        floor, floor, survey, {name: sample for name, (_, sample) in repairs.items()},
        repair_mask=ImageOps.invert(paint), opacity=1.0, preserve_lighting=True,
    )


def restore_bunker_sandbag_floor(floor):
    """Put steel floor detail under the bunker sandbag cutaways."""
    survey = {"canvas_size": (980, 552), "walls": [
        {"id": "west_flank", "polygon": [(277, 300), (307, 305), (337, 319),
                                         (381, 322), (378, 347), (329, 344), (289, 328)]},
        {"id": "east_flank", "polygon": [(600, 324), (647, 321), (677, 309),
                                         (697, 296), (699, 326), (654, 346), (601, 348)]},
    ]}
    return restore_donor_pavement(floor, floor, survey, {
        "west_flank": (429, 315, 531, 350),
        "east_flank": (432, 316, 530, 353),
    }, opacity=1.0)


def restore_cratered_skiff_water(floor):
    """Replace the baked skiff silhouettes beneath the four raised hulls."""
    survey = {"canvas_size": (960, 540), "walls": [
        {"id": "skiff_moorings", "polygon": [(587, 420), (637, 348), (680, 351),
                                             (690, 385), (685, 423), (646, 460), (608, 475)]},
        {"id": "south_skiff", "polygon": [(666, 504), (686, 447), (708, 436),
                                          (723, 455), (702, 514)]},
    ]}
    return restore_donor_pavement(floor, floor, survey, {
        "skiff_moorings": (529, 365, 568, 432),
        "south_skiff": (529, 390, 568, 432),
    }, opacity=1.0)


def restore_cratered_foundations(floor, original, survey, repair_mask):
    """Put cracked paving beneath the four ruined structures at the north edge."""
    return restore_donor_pavement(floor, original, survey, {
        "nw_ruin": (313, 202, 359, 232),
        "nw_rubble": (302, 196, 341, 225),
        "north_ruin": (322, 211, 374, 245),
        "ne_ruin": (867, 188, 893, 227),
    }, repair_mask=repair_mask, opacity=1.0)


CAFE_FLOOR_DONORS = {
    "city_interior_cyber_cafe": {
        "gaming_row_n": (369, 253, 610, 275),
        "gaming_row_s": (369, 341, 610, 365),
    },
    "cybercity_inner_11_cyber_cafe": {
        "central_table": (514, 229, 554, 361),
    },
    "city_interior_penthouse_atrium": {
        "center_planter_w": (359, 225, 392, 303),
        "center_planter_e": (565, 225, 600, 305),
        "table_w": (352, 254, 391, 327),
        "table_e": (680, 258, 713, 324),
    },
    "cybercity_inner_10_penthouse_atrium": {
        "coffee_table": (435, 241, 501, 265),
        "chair": (433, 243, 470, 267),
    },
}


def restore_cafe_gaming_floor(floor, original, survey, repair_mask, map_name="city_interior_cyber_cafe"):
    """Continue the original floor covering under surveyed furniture."""
    return restore_donor_pavement(floor, original, survey, CAFE_FLOOR_DONORS[map_name],
                                  repair_mask=repair_mask, opacity=1.0)


CRATERED_ROAD_WRECK_DONORS = {
    "wreck_north": (349, 126, 397, 156),
    "wreck_west": (252, 216, 296, 251),
    "wreck_middle": (493, 153, 536, 178),
}


def restore_cratered_quayside(floor, original, survey, repair_mask):
    """Reconstruct paved ground under the replaced quayside fixtures."""
    return restore_donor_pavement(floor, original, survey, {
        "cargo_w": (112, 221, 132, 252),
        "cargo_e": (551, 266, 584, 294),
        "cargo_e2": (533, 262, 565, 293),
        "truck_se": (915, 273, 947, 306),
        "crane_se": (910, 414, 945, 447),
        **CRATERED_ROAD_WRECK_DONORS,
    }, repair_mask=repair_mask, opacity=1.0)


def restore_bridge_access_paving(floor, original, survey, repair_mask):
    """Keep cutaway foundation and guard-post footprints patterned at street level."""
    return restore_donor_pavement(floor, original, survey, {
        "nw_block": (202, 145, 226, 189),
        "nw_tower": (202, 145, 226, 189),
        "sw_block": (183, 396, 212, 432),
        "south_block": (183, 396, 212, 432),
        "north_guard": (395, 96, 423, 129),
        "south_guard": (389, 381, 413, 411),
    }, repair_mask=repair_mask, opacity=1.0)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--map',default=NAME)
    parser.add_argument('--output',type=Path,default=LAB/'generated/phase2/lab248')
    parser.add_argument('--objects',help='Comma-separated identifiers of actual 3D replacements')
    parser.add_argument('--include-side-walls',action='store_true',help='Mask replaced east and west wall drawings')
    parser.add_argument('--decorative-rects', type=json.loads, default=[],
                        help='Additional decoration footprints in survey coordinates')
    parser.add_argument('--surface-detail', type=Path,
                        help='Apply fine material detail inside the repaired footprints')
    args=parser.parse_args()
    if Path(args.map).name!=args.map or '/' in args.map or '\\' in args.map:raise ValueError('Invalid map identifier')
    source=ROOT/f'assets/maps/{args.map}.png';raw=source.read_bytes()
    survey=json.loads((ROOT/f'assets/maps/{args.map}.wall-traces.json').read_text())
    if args.objects:
        requested=set(args.objects.split(','));known={r['id'] for r in survey['walls']}
        if not requested<=known:raise ValueError('Unknown source object identifiers')
        survey['walls']=[r for r in survey['walls'] if r['id'] in requested]
    survey['walls'].extend(args.decorative_rects)
    if args.map == "wasteland_city_11_ruined_transit_plaza":
        survey["walls"].append({"id": "south_carriage_art", "rect": [347, 453, 613, 502]})
    if args.map == "wasteland_city_12_cratered_waterfront":
        survey["walls"].extend(WATERFRONT_WRECKS)
        survey["walls"].append({"id": "fallen_crane_jib_art", "polygon": [
            (778,493), (803,455), (872,383), (913,333), (959,293),
            (959,321), (926,353), (891,403), (824,479), (803,510),
        ]})
        for label, stern, bow, beam in SKIFFS:
            dx, dy = bow[0]-stern[0], bow[1]-stern[1]
            span = math.hypot(dx,dy)
            half = beam*.86 / span
            pad = 4 / span
            start = (stern[0]-dx*pad, stern[1]-dy*pad)
            end = (bow[0]+dx*pad, bow[1]+dy*pad)
            survey["walls"].append({"id": f"landing_skiff_{label}_art", "polygon": [
                (x-side*dy*half, y+side*dx*half)
                for (x,y),side in ((start,-1),(end,-1),(end,1),(start,1))
            ]})
    if args.map.endswith("_ruined_downtown"):
        survey["walls"].extend(DOWNTOWN_WRECK_ART)
    if args.map.endswith("_burned_market_block"):
        survey["walls"].extend(BURNED_MARKET_AWNING_ART)
    if args.map.endswith("_flooded_civic_square"):
        survey["walls"].extend(FLOODED_CIVIC_WRECK_ART)
    if args.map == "city_industrial_dockside_terminal":
        survey["walls"].extend(
            {"id": label, "polygon": [(2*x, 2*y) for x,y in outline]}
            for label, outline in VESSEL_OUTLINES.items()
        )
    if args.map == "city_transit_freight_yard":
        survey["walls"].extend(
            {"id": f"south_siding_load_{index}", "rect": bounds}
            for index, bounds in enumerate(SOUTH_SIDING_LOADS, 1)
        )
    out=args.output.resolve()
    if not out.is_relative_to((LAB/'generated').resolve()):raise ValueError('Output must remain in E: generated experiments')
    out.mkdir(parents=True,exist_ok=True)
    original = Image.open(source)
    if args.map == "city_district_holo_square":
        # Rebuild the flat background under the hologram; the Blender scene supplies its volume.
        projection = {"id": "painted_projection", "polygon": [
            (931,347),(964,347),(992,365),(1005,396),(1006,500),
            (994,525),(956,554),(918,526),(905,502),(904,390),(916,363),
        ]}
        original = restore_donor_pavement(
            original, original, {**survey, "walls": [projection]},
            {"painted_projection": (822,350,895,397)}, opacity=1,
        )
        original.save(out / "holo_platform_artwork.png")
    result,mask=prepare(original,survey,include_side_walls=args.include_side_walls)
    if args.map == "city_district_tech_market":
        result = restore_donor_pavement(result, original, survey, TECH_MARKET_DONORS)
    if args.map == "city_industrial_security_checkpoint":
        # Use the clear tiled aisle between the two central drains.
        bay_donors = {row["id"]: (434, 135, 520, 218) for row in survey["walls"]
                      if row["id"].endswith("_bay") or row["id"].startswith("guardroom_")}
        result = restore_donor_pavement(result, original, survey, bay_donors)
    if (args.map in {"city_district_tech_market", "city_district_civic_center", "city_district_riot_square",
                     "city_district_holo_square"}
            or args.map.endswith(("_civic_plaza", "_industrial_district", "_freight_yard",
                                  "_waterfront_docks", "_bridge_access", "_neon_market_alley", "_elevated_freeway", "_flood_prone_avenue", "_billboard_avenue", "_downtown_intersection", "_transit_interchange", "_rooftop_access", "_skybridge_spine", "_parking_garage"))):
        with Image.open(LAB / "sources/environment169/concrete_wall_001/diff.jpg") as concrete:
            facade_grain = concrete.convert("L")
            if args.map.endswith(("_waterfront_docks", "_elevated_freeway", "_flood_prone_avenue",
                                  "_bridge_access", "_billboard_avenue", "_downtown_intersection",
                                  "_transit_interchange", "_rooftop_access", "_skybridge_spine",
                                  "_industrial_district", "_neon_market_alley")):
                facade_grain = ImageOps.autocontrast(facade_grain, cutoff=2)
            ImageOps.colorize(facade_grain, "#151f27", "#667685").save(out / "facade_concrete.png")
    if args.surface_detail:
        result = restore_surface_detail(result, mask, Image.open(args.surface_detail), max(16, result.width//40))
    if args.map.endswith("_neon_market_alley"):
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        stall_repairs = np.zeros_like(mask)
        for row in survey["walls"]:
            identifier = row["id"]
            if "rect" in row and (identifier.startswith("market_") or "stall" in identifier
                                  or "awning" in identifier):
                x1, y1, x2, y2 = row["rect"]
                stall_repairs[round(y1*sy):round(y2*sy), round(x1*sx):round(x2*sx)] = 255
        with Image.open(LAB / "sources/environment169/concrete_wall_001/diff.jpg") as paving:
            result = restore_surface_detail(result, stall_repairs & mask, paving, round(26*sx))
        sample = {
            "cybercity_street_02_neon_market_alley": (303, 253, 362, 274),
            "cybercity_street_07_neon_market_alley": (255, 212, 350, 226),
            "cybercity_street_08_neon_market_alley": (255, 212, 350, 226),
        }.get(args.map)
        if sample:
            donors = {row["id"]: sample for row in survey["walls"]
                      if row["id"].startswith("market_") or row["id"].endswith("_stall")}
            result = restore_donor_pavement(result, original, survey, donors,
                                            repair_mask=Image.fromarray(mask))
    if args.map.endswith("_transit_interchange"):
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        shelter_repairs = np.zeros_like(mask)
        for row in survey["walls"]:
            if row["id"].startswith("station_") and "rect" in row:
                left, top, right, bottom = row["rect"]
                shelter_repairs[round(top*sy):round(bottom*sy), round(left*sx):round(right*sx)] = 255
        sample = (170,232,213,248) if args.map.startswith("cybercity_street_06_") else (232,230,276,243)
        left, top, right, bottom = sample
        paving = original.crop((round(left*sx),round(top*sy),round(right*sx),round(bottom*sy)))
        result = restore_surface_detail(result, shelter_repairs & mask, paving, round(28*sx))
    if args.map.endswith(("_scavenger_plaza", "_burned_market_block")):
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        plaza_repairs = np.zeros_like(mask)
        for row in survey["walls"]:
            identifier = row["id"]
            if (identifier.startswith(("market_", "stall_")) or "ruin" in identifier
                    or identifier in {"ne_corner", "south_stall"}) and "rect" in row:
                x1,y1,x2,y2 = row["rect"]
                plaza_repairs[round(y1*sy):round(y2*sy), round(x1*sx):round(x2*sx)] = 255
        sample = (443,309,488,350) if args.map.endswith("_scavenger_plaza") else (369,275,414,316)
        left, top, right, bottom = sample
        paving = original.crop((round(left*sx),round(top*sy),round(right*sx),round(bottom*sy)))
        result = restore_surface_detail(result, plaza_repairs & mask, paving, round(42*sx))
    if args.map == "wasteland_outdoor_12_salt_flat_ambush":
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        sample = original.crop((round(448*sx),round(175*sy),round(495*sx),round(217*sy)))
        result = restore_surface_detail(result, mask, sample, round(46*sx))
    if args.map.endswith("_irradiated_basin"):
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        fixture_mask = np.zeros_like(mask)
        for row in survey["walls"]:
            identifier = row["id"]
            if ("barrels" in identifier or "_pipe" in identifier or identifier == "sw_tank") and "rect" in row:
                left, top, right, bottom = row["rect"]
                fixture_mask[round(top*sy):round(bottom*sy), round(left*sx):round(right*sx)] = 255
        gravel = original.crop((round(706*sx),round(479*sy),round(738*sx),round(510*sy)))
        result = restore_surface_detail(result, fixture_mask & mask, gravel, round(32*sx))
    for suffix, (sample_rect, road_rows) in ROAD_GRAIN_SAMPLES.items():
        if not args.map.endswith(suffix):
            continue
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        vehicle_repairs = np.zeros_like(mask)
        for row in survey["walls"]:
            if row["id"].startswith(("car_", "wreck_", "bus_", "truck_", "convoy_")) and "rect" in row:
                x1,y1,x2,y2 = row["rect"]
                vehicle_repairs[round(y1*sy):round(y2*sy), round(x1*sx):round(x2*sx)] = 255
        top, bottom = (round(y*sy) for y in road_rows)
        road_repairs = np.zeros_like(mask)
        road_repairs[top:bottom] = vehicle_repairs[top:bottom]
        if suffix == "_wrecked_highway":
            # The northbound lane crosses above the shared asphalt band.
            # All five heavy wreck footprints sit on the paved lanes.
            heavy_wrecks = {"wreck_mid_w", "wreck_mid_e", "wreck_e", "wreck_far_e", "wreck_middle5"}
            for row in survey["walls"]:
                if row["id"] in heavy_wrecks and "rect" in row:
                    x1,y1,x2,y2 = row["rect"]
                    road_repairs[round(y1*sy):round(y2*sy), round(x1*sx):round(x2*sx)] = 255
        x1,y1,x2,y2 = sample_rect
        road_sample = original.crop((round(x1*sx),round(y1*sy),round(x2*sx),round(y2*sy)))
        result = restore_surface_detail(result, road_repairs & mask, road_sample, round(32*sx))
        if suffix == "_convoy_crossing":
            shoulder_repairs = vehicle_repairs ^ road_repairs
            gravel = original.crop((round(480*sx), round(411*sy), round(514*sx), round(445*sy)))
            result = restore_surface_detail(result, shoulder_repairs & mask, gravel, round(34*sx))
    if args.map == "city_transit_freight_yard":
        # Recover paving grain without pasting a second set of rails or lamps.
        cw, ch = survey["canvas_size"]
        sx, sy = result.width/cw, result.height/ch
        crane_mask = np.zeros_like(mask)
        cargo_mask = np.zeros_like(mask)
        paving_repairs = []
        paving_donors = {}
        paving_sample = (455,176,489,214)
        for row in survey["walls"]:
            if row["id"].startswith(("crate_", "forklift_")) and "rect" in row:
                x1,y1,x2,y2 = row["rect"]
                cargo_mask[round(y1*sy):round(y2*sy),round(x1*sx):round(x2*sx)] = 255
            if row["id"].startswith("crane_"):
                x1,y1,x2,y2 = row["rect"]
                crane_mask[round(y1*sy):round(y2*sy),round(x1*sx):round(x2*sx)] = 255
                for low, high in ((0,130),(156,328),(352,ch)):
                    top, bottom = max(y1,low), min(y2,high)
                    if top < bottom:
                        label = f"{row['id']}_paving_{low}"
                        paving_repairs.append({"id": label, "rect": [x1,top,x2,bottom]})
                        paving_donors[label] = paving_sample
        for top, bottom in ((130,156), (328,352)):
            crane_mask[round(top*sy):round(bottom*sy)] = 0
            cargo_mask[round(top*sy):round(bottom*sy)] = 0
        result = restore_donor_pavement(result, original, {**survey, "walls": paving_repairs},
                                        paving_donors)
        left, top, right, bottom = paving_sample
        sample = original.crop((round(left*sx),round(top*sy),round(right*sx),round(bottom*sy)))
        result = restore_surface_detail(result, (crane_mask | cargo_mask) & mask, sample, round(34*sx))
        # Continue the original sleeper pattern through the masked crossings.
        # Match the source row so both sides of each track stay aligned.
        crossing_donors = {
            "crane_n": (646,130,695,156),
            "crane_w": (151,328,192,352),
            "crane_c": (539,328,580,352),
        }
        crossings = []
        for row in survey["walls"]:
            if row["id"] in crossing_donors:
                x1,y1,x2,y2 = row["rect"]
                _,top,_,bottom = crossing_donors[row["id"]]
                crossings.append({"id": row["id"], "rect": [max(x1,83),max(y1,top),x2,min(y2,bottom)]})
        result = restore_donor_pavement(result, original, {**survey, "walls": crossings}, crossing_donors)
    if args.map.endswith("_rusted_trainyard"):
        result = restore_donor_pavement(result, original, survey, {"wagon_turntable": (642,196,710,232)})
    if args.map == "wasteland_city_11_ruined_transit_plaza":
        # Sample the same horizontal track so the rail and sleeper heights
        # line up across the area formerly occupied by the painted car.
        result = restore_donor_pavement(result, original, survey,
                                        {"south_carriage_art": (52,453,256,502)})
    if args.map.endswith("_flooded_civic_square"):
        sx = result.width / survey["canvas_size"][0]
        sy = result.height / survey["canvas_size"][1]
        curb_repairs = np.zeros_like(mask)
        for row in FLOODED_CIVIC_WRECK_ART:
            points = np.array([(round(x*sx), round(y*sy)) for x,y in row["polygon"]],
                              dtype=np.int32)
            cv2.fillPoly(curb_repairs, [points], 255)
        paving = original.crop((round(436*sx), round(310*sy), round(474*sx), round(344*sy)))
        result = restore_surface_detail(result, curb_repairs & mask, paving, round(36*sx))
    if args.map.endswith("_burned_market_block"):
        result = restore_donor_pavement(result, original, survey, {
            "stall_north_awning_art": (369,275,414,316),
            "stall_east_awning_art": (743,280,778,321),
        })
    if args.map.endswith("_ruined_downtown"):
        result = restore_donor_pavement(result, original, survey, {
            "east_curb_wreck_art": (664,207,709,237),
            "north_edge_wreck_art": (447,48,476,91),
            "south_crossing_wreck_art": (485,439,514,471),
            "west_curb_wreck_art": (161,315,196,342),
        })
        sx = result.width / survey["canvas_size"][0]
        sy = result.height / survey["canvas_size"][1]
        wreck_repairs = np.zeros_like(mask)
        for row in DOWNTOWN_WRECK_ART:
            points = np.array([(round(x*sx), round(y*sy)) for x,y in row["polygon"]],
                              dtype=np.int32)
            cv2.fillPoly(wreck_repairs, [points], 255)
        result = restore_surface_detail(result, wreck_repairs & mask, road_sample, round(32*sx))
    if args.map == "wasteland_city_12_cratered_waterfront":
        water_donors = {
            "west_edge_wreck_art": (98, 472, 200, 535),
            "west_basin_wreck_art": (204, 418, 247, 468),
            "east_basin_wreck_art": (455, 421, 505, 473),
        }
        water_donors.update({
            f"landing_skiff_{label}_art": (581, 355, 601, 380)
            for label, *_ in SKIFFS
        })
        result = restore_donor_pavement(result, original, survey, water_donors)
        # Keep the dock repair on the land side of the shoreline.
        dock = {"id": "crane_dock_paving", "polygon": [
            (810,447), (872,383), (913,333), (959,293), (959,321),
            (926,353), (891,403), (839,458), (806,466),
        ]}
        result = restore_donor_pavement(result, original, {**survey, "walls": [dock]},
                                        {"crane_dock_paving": (861,145,902,176)})
        result = restore_cratered_foundations(result, original, survey, Image.fromarray(mask))
        result = restore_cratered_quayside(result, original, survey, Image.fromarray(mask))
        result = restore_cratered_skiff_water(result)
    if args.map == "cybercity_street_14_bridge_access":
        result = restore_bridge_access_paving(result, original, survey, Image.fromarray(mask))
    if args.map == "cybercity_street_04_waterfront_docks":
        result = restore_donor_pavement(result, original, survey, {
            "north_cargo_w": (350, 20, 412, 82),
            "north_cargo_e": (550, 20, 612, 82),
        }, water_only=True)
    if args.map == "city_industrial_dockside_terminal":
        result = restore_donor_pavement(result, original, survey, {
            "North moored cargo vessel": (264, 444, 322, 604),
            "South moored cargo vessel": (270, 860, 330, 1030),
        })
    foundation_prefixes = {
        "city_district_tech_market": ("building_",),
        "city_exterior_corporate_plaza": ("west_tower_", "east_tower_"),
        "city_exterior_parking_garage": ("north_roof_", "south_roof_"),
    }.get(args.map, ())
    block_foundations = args.map.endswith(("_downtown_intersection", "_billboard_avenue"))
    if foundation_prefixes or block_foundations:
        foundations = [row for row in survey["walls"]
                       if row["id"].startswith(foundation_prefixes)
                       or (block_foundations and row["id"].endswith("_block"))]
        if foundations:
            _, foundation_mask = prepare(original, {**survey, "walls": foundations})
            foundation_mask &= mask
            concrete = LAB / "sources/environment169/concrete_wall_001/diff.jpg"
            neutral = restore_surface_detail(
                Image.new("RGB", result.size, (78, 83, 88)), foundation_mask,
                Image.open(concrete), max(16, result.width//32),
            )
            # Keep a narrow weathered transition inside each footprint.
            # Padding treats a footprint cut by the map edge like any other edge.
            padded = np.pad(foundation_mask, 1)
            distance = cv2.distanceTransform(padded, cv2.DIST_L2, 5)[1:-1, 1:-1]
            blend_width = max(4, result.width / 180)
            blend = np.clip(distance / blend_width, 0, 1)
            covered = Image.fromarray(np.round(255 * blend**.75).astype(np.uint8))
            result = Image.composite(neutral, result, covered)
    if args.map in CAFE_FLOOR_DONORS:
        result = restore_cafe_gaming_floor(result, original, survey, Image.fromarray(mask), args.map)
    if args.map in {"wasteland_inner_04_bunker_command_post", "wasteland_inner_09_bunker_command_post"}:
        result = restore_bunker_sandbag_floor(result)
    if args.map == "city_transit_metro_interchange":
        result = restore_metro_kiosk_floor(result)
    if args.map == "wasteland_outdoor_11_convoy_crossing":
        result = restore_convoy_truck_paving(result)
    if args.map == "city_interior_server_room":
        result = restore_server_room_paving(result)
    if args.map == "cybercity_inner_05_server_room":
        result = restore_inner_server_room_paving(result)
    if args.map == "city_industrial_factory_floor":
        result = restore_factory_equipment_paving(result)
    if args.map == "cybercity_inner_13_warehouse_floor":
        result = restore_inner_warehouse_paving(result)
    if args.map == "cybercity_inner_12_maintenance_tunnel":
        result = restore_maintenance_conduit_floor(result)
    if args.map == "cybercity_inner_15_data_vault":
        result = restore_data_vault_core_floor(restore_data_vault_rack_floor(result))
    result.save(out/'floor.png')
    Image.fromarray(mask).save(out/'replacement_mask.png')
    assert source.read_bytes()==raw
    (out/'floor.json').write_text(json.dumps({'source_sha256':hashlib.sha256(raw).hexdigest(),'method':'Inferred floor only inside surveyed replacement rectangles; original corridors retained','masked_pixels':int(np.count_nonzero(mask))},indent=2))
    print('LAB248_FLOOR_PREPARED',int(np.count_nonzero(mask)))

if __name__=='__main__':main()
