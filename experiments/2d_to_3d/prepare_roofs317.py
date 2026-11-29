"""Clean only the surveyed residential roof fixtures replaced by geometry."""
import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

from prepare_floor248 import prepare

here = Path(__file__).resolve().parent
survey = json.loads((here / "residential_roofs317.json").read_text())
base = Image.open(here.parents[1] / "assets/maps/city_district_apartment_block.png").convert("RGB")
w, h = base.size
cw, ch = survey["canvas"]
result = base.copy()
mask = Image.new("1", base.size)
draw = ImageDraw.Draw(mask)
for _, (x1, y1, x2, y2), (sx, sy), *_ in survey["fans"]:
    left, right, sx = (round(x*w/cw) for x in (x1, x2, sx))
    top, bottom, sy = (round(y*h/ch) for y in (y1, y2, sy))
    result.paste(base.crop((sx, sy, sx+right-left, sy+bottom-top)), (left, top))
    draw.rectangle((left, top, right-1, bottom-1), fill=1)
assert Image.composite(Image.new("RGB", base.size), ImageChops.difference(base, result), mask).getbbox() is None
out = Path("E:/CyberCity2085-3d-lab/generated/phase2/residential317")
out.mkdir(exist_ok=True)
wall_survey = json.loads((here.parents[1] / "assets/maps/city_district_apartment_block.wall-traces.json").read_text())
roof_crate = next(row for row in wall_survey["walls"] if row["id"] == "northwest_crate")
result, _ = prepare(result, {**wall_survey, "walls": [roof_crate]})
result.save(out / "roof.png")


# Give the revealed building floors concrete panel joints without painting over the streets.
street_survey = json.loads((here.parents[1] / "assets/maps/city_district_apartment_block.wall-traces.json").read_text())
street_survey["walls"] = [
    row for row in street_survey["walls"]
    if any(tag in row["id"] for tag in ("planter", "_tree", "vehicle", "crate"))
    and row["id"] not in {"tower_south_crates", "west_street_crates", "northwest_crate"}
]
repaired, street_mask = prepare(base, street_survey)
previous = Image.open(out.parent / "residential284/floor.png").convert("RGB")
subfloor_mask = Image.open(out.parent / "residential284/subfloor_mask.png").convert("L")
panels = ImageEnhance.Contrast(previous).enhance(1.35)
joints = Image.new("L", previous.size)
joint_draw = ImageDraw.Draw(joints)
step_x, step_y = round(w / 40), round(h / 28)
for y in range(0, h, step_y):
    joint_draw.line((0, y, w, y), fill=105, width=2)
    for x in range((y // step_y % 2) * step_x // 2, w, step_x):
        joint_draw.line((x, y, x, min(h, y+step_y)), fill=105, width=2)
panels = Image.composite(ImageEnhance.Brightness(panels).enhance(.59), panels, joints)
subfloor = Image.composite(panels, previous, subfloor_mask)
assert Image.composite(Image.new("RGB", base.size), ImageChops.difference(previous, subfloor),
                       subfloor_mask).getbbox() is None
street_floor = Image.composite(repaired, subfloor, Image.fromarray(street_mask))
street_floor.save(out / "street_floor.png")
(out / "street_fixtures.json").write_text(json.dumps(street_survey), encoding="utf-8")
