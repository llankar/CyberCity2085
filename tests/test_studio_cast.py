"""Check the cinematic cast against the same selection logic used by Arcade."""
from pathlib import Path
import json
import math
import os
import struct
import subprocess
from types import SimpleNamespace

import pytest

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable
from game.ui.portraits import portrait_path_for_character


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("actor,phase,box", [
    ("oracle", .1, (765, 120, 854, 192)), ("oracle", .6, (645, 113, 745, 211)),
    ("rook", .1, (710, 44, 890, 164)),
])
def test_sleeve_covers_deltoid(tmp_path, actor, phase, box):
    from PIL import Image

    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    frame = tmp_path / "shoulder.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "100",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={frame.as_posix()}", f"--sample={phase}", "--clip=Walk",
         "--quarter", f"--tailoring={actor}"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and f"RETARGET {actor} Walk 17" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(frame) as image:
        assert image.size == (2000, 800)
        patch = image.crop(box).convert("RGB")
        if actor == "rook":
            # Lowering the shoulder exposed 2,369 skin pixels below the tab.
            assert sum(r > g+18 and g > b+8 for r, g, b in patch.getdata()) < 8
            assert sum(g > r+12 and g > b+5 for r, g, b in patch.getdata()) > 9000
            return
        # A strip of warm skin appeared between olive canvas and dark piping.
        assert sum(r > g+12 and g > b+4 and 45 < r < 165 and g < 95 and b < 68
                   for r, g, b in patch.getdata()) < 8
        # Under the cool tactical light the green canvas is distinct
        # from the blue-black binding and the neutral background.
        assert sum(g > r+8 and g > b+3 and g > 40 for r, g, b in patch.getdata()) > 2000
        if phase == .6:
            # Enlarging the sleeve alone pushed it through the flap above.
            flap = image.crop((678, 85, 716, 110)).convert("RGB")
            assert sum(g-b > 15 for _, g, b in flap.getdata()) < 5


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("battle", [False, True])
def test_wraith_walking_armour_exposure(tmp_path, battle):
    from PIL import Image, ImageStat

    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    frame = tmp_path / "front.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "100",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={frame.as_posix()}", "--sample=0.1", "--clip=Walk",
         *(["--battle-materials"] if battle else [])],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "RETARGET wraith-7 Walk 13" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    expected = {"longshot", "rook", "oracle", "null", "wraith-7"} if battle else set()
    assert {line.split()[-1] for line in log.splitlines() if line.startswith("BATTLE_MATERIALS ")} == expected
    with Image.open(frame) as image:
        assert image.size == (2000, 800)
        if battle:
            # Longshot's sleeve and the three jacket fronts under a common key.
            for box, low, high in [
                ((205, 301, 226, 327), 25, 82), ((570, 310, 602, 360), 28, 54),
                ((935, 303, 978, 376), 42, 72), ((1288, 320, 1326, 394), 18, 40),
            ]:
                light = ImageStat.Stat(image.crop(box).convert("L"))
                assert low < light.mean[0] < high and light.stddev[0] > 6, box
        for box in [(1800, 420, 1880, 548), (1610, 655, 1910, 745)]:
            histogram = image.crop(box).convert("L").histogram()
            assert sum(histogram[110:240]) > 1200
            assert sum(histogram[240:]) < 100


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_rear_yoke_retains_grain_under_rim_light(tmp_path):
    from PIL import Image, ImageStat

    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "120",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={tmp_path.as_posix()}/turn", "--sample=0.1", "--clip=Walk",
         "--battle-materials", "--turntable"],
        capture_output=True, text=True, timeout=100,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "TURNTABLE 5 4" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(tmp_path / "turn002.png") as image:
        assert image.size == (2560, 1080)
        for x in (228, 307):
            # Below the crossed stitching, clear of the straps and hem.
            leather = image.crop((x, 533, x + 32, 595)).convert("L")
            stats = ImageStat.Stat(leather)
            assert 36 < stats.mean[0] < 70 and stats.stddev[0] > 7
            assert sum(leather.histogram()[100:]) < 100


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_studio_fall_contacts(tmp_path):
    from PIL import Image

    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    frame = tmp_path / "contacts.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "350",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={frame.as_posix()}", "--sample=1", "--clip=Death", "--floor-review", "--sweep"],
        capture_output=True, text=True, timeout=120,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    rows = [line.split(" ", 2) for line in log.splitlines() if line.startswith("GROUND ")]
    assert [row[1] for row in rows] == list("01234"), log
    assert log.count("ROBOT_CONTACT ") == 2, log
    for _, actor, samples in rows:
        depths = json.loads(samples)
        # 400 pixels per metre. Allow 2 cm in motion and 1 cm once settled.
        assert len(depths) == 41 and max(map(abs, depths)) <= 8, (actor, depths)
        assert abs(depths[-1]) <= 4, (actor, depths)
    with Image.open(frame) as image:
        assert image.size == (1280, 2000)


def numbered_recruits():
    from game.combat.godot_bridge import STUDIO_PORTRAITS

    return sorted({profile for profile, _ in STUDIO_PORTRAITS.values()
                   if profile.startswith(("male", "female"))})


@pytest.mark.parametrize("profile", numbered_recruits())
def test_tactical_recruit_rig(profile):
    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "80", "res://scenes/studio_tactical_review.tscn",
         "--", f"--catalogue={catalogue.resolve().as_posix()}", f"--check-profile={profile}"],
        capture_output=True, text=True, timeout=60,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    for marker in (f"PROFILE_CHECKED {profile}", f"LOWER_GARMENTS {profile} 20",
                   f"COVER_CHECKED {profile} 33",
                   "CROPPED_HAIR_CHECKED male47 5" if profile == "male47" else f"FRINGE_CHECKED {profile} 33",
                   f"IDLE_CHECK {profile} ", "STANCE_CHECKED 33", "CHECKED_CLIPS 9"):
        assert marker in log, log


def test_tactical_studio_rigs():
    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "80", "res://scenes/studio_tactical_review.tscn",
         "--", f"--catalogue={catalogue.resolve().as_posix()}"],
        capture_output=True, text=True, timeout=60,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    assert "NULL_UPPER_GARMENTS 10" in log, log
    for panel in ("oracle Raised collar", "oracle Rain liner", "rook Storm padding",
                  "rook Storm collar", "rook Jacket lining"):
        assert f"PAIRED_LINING {panel}" in log, log
    for agent in ("longshot", "rook", "oracle", "null"):
        assert f"RETARGET {agent} Idle 17" in log, log
        assert f"IDLE_CHECK {agent} " in log, log
        assert f"LOWER_GARMENTS {agent} 20" in log, log
        assert f"COVER_CHECKED {agent} 33" in log, log
        assert f"COAT_RELEASE {agent} 13" in log, log
        assert f"FRINGE_CHECKED {agent} 33" in log, log
        assert f"WALK_HEM {agent} 33 gap " in log, log
        assert f"IDLE_HEM {agent} 33 gap " in log, log
    # Compare measured ankle positions, independent of the runtime targets.
    spans = {}
    for line in log.splitlines():
        if line.startswith("BOOT_SPAN "):
            _, name, width, lead = line.split()
            spans[name] = (float(width), float(lead))
    for name, measured in {
        "longshot": (.396, .148), "rook": (.452, -.072),
        "oracle": (.314, -.118), "null": (.278, .172),
    }.items():
        assert spans[name] == pytest.approx(measured, abs=.002)
    assert "COVER_CHECKED robot 33" in log, log
    assert log.count("STANCE_CHECKED 33") == 4 and "ARRIVAL_RESTORED" in log, log
    assert "ROBOT_CLIPS 8" in log and "RETARGET wraith-7 Idle 13" in log, log
    assert "ROBOT_HANDS 33" in log, log
    assert "ROBOT_ENTRY 52" in log, log
    assert "FIRST_STEP 5 " in log, log
    assert "LAST_STEP 5 false " in log and "LAST_STEP 5 true " in log, log
    assert log.count("CHECKED_CLIPS 9") == 3 and "CHECKED_CLIPS 10" in log, log


@pytest.mark.parametrize("arguments,reason", [
    (["--tailoring=unknown"], "Unknown tailoring subject unknown"),
    (["--release", "--cycle", "--tailoring=rook"], "Coat release requires"),
    (["--release", "--cycle", "--tailoring=wraith-7", "--clip=CoverStudy"], "Coat release requires"),
    (["--cycle", "--tailoring=wraith-7"], "A cycle requires --tailoring and --capture"),
    (["--cycle", "--tailoring=oracle"], "A cycle requires"),
    (["--cycle", "--capture=unused.png"], "A cycle requires"),
    (["--impact-reel"], "An impact reel requires"),
    (["--floor-review"], "Floor review requires"),
    (["--impact-reel", "--tailoring=rook", "--capture=unused"], "An impact reel requires"),
])
def test_tailoring_rejects_invalid_requests(arguments, reason):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "res://scenes/studio_tactical_review.tscn",
         "--", *arguments],
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 1
    assert reason in result.stdout + result.stderr


@pytest.mark.parametrize("name,role,sex,reference", [
    ("Rook", "samurai", "", "agent_male_14"),
    ("Longshot", "sniper", "", "agent_male_49"),
    ("Oracle", "psi", "", "agent_male_16"),
    ("Null", "psi", "female", "agent_female_06"),
    ("Wraith-7", "robot", "", "robot_66"),
])
def test_cinematic_identity(name, role, sex, reference):
    character = SimpleNamespace(name=name, role=role, sex=sex)
    portrait = Path(portrait_path_for_character(character))
    assert portrait.stem == reference
    assert portrait.is_file()


@pytest.mark.parametrize("mode,marker", [
    ([], "WRAITH_READY 2 true"),
    (["--clay"], "WRAITH_READY 0 false"),
])
def test_wraith_shot(mode, marker):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--fixed-fps", "24", "--quit-after", "168", "res://scenes/wraith_studio.tscn",
         "--", *mode],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and marker in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    assert "Missing surface data" not in log, log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_wraith_reflections_preserve_crown_detail(tmp_path):
    from PIL import Image, ImageStat

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    frame = tmp_path / "metal.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--audio-driver", "Dummy",
         "--quit-after", "40", "--resolution", "1920x1080", "--fixed-fps", "24",
         "res://scenes/wraith_studio.tscn", "--", "--capture-1080p", f"--capture={frame.as_posix()}"],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "WRAITH_READY 2 true" in log, log
    assert "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(frame) as image:
        assert image.size == (1920, 1080)
        # Check the luminous cells separately from the orange rim.
        # A clipped white centre loses both the yellow tint and mottling.
        core = ImageStat.Stat(image.crop((832, 961, 847, 976)))
        assert min(core.mean[:2]) > 235
        assert 65 < core.mean[2] < 155 and core.stddev[2] > 6
        rim = ImageStat.Stat(image.crop((804, 951, 818, 987)))
        assert 55 < rim.mean[1] < 125 and rim.stddev[1] > 11
        # At 5.5 seconds the cool strip catches the right shoulder.
        # Raising the key light instead blew out the brushed crown.
        # Follow the same diagonal steel insert in the wider listening shot.
        shoulder = image.crop((1320, 704, 1490, 838)).convert("L").histogram()
        crown = image.crop((990, 140, 1116, 347)).convert("L").histogram()
        assert sum(shoulder[121:240]) > 5000
        assert sum(crown[120:250]) > 10000
        assert sum(crown[250:]) < 1800
        # On the pale mantle between the fasteners, keep the brushed
        # finish dominant with ochre chips and smaller dark pits.
        mantle = list(image.crop((986, 936, 1046, 982)).convert("RGB").getdata())
        ochre = sum(r > 1.5*g and r > 70 and b < 65 for r, g, b in mantle)
        pits = sum(max(rgb) < 65 for rgb in mantle)
        assert 0.025 < ochre / len(mantle) < 0.16
        assert 0.005 < pits / len(mantle) < 0.07
        assert sum(min(rgb) > 110 for rgb in mantle) > 0.7 * len(mantle)
        # Both flanks retain ochre paint broken up by the darker primer.
        # Sample between the bolts and the three transverse ribs.
        for box in [(565, 817, 595, 865), (1187, 878, 1234, 912)]:
            samples = list(image.crop(box).convert("RGB").getdata())
            paint = sum(r > 130 and r > 1.45*g and g > 2*b for r, g, b in samples)
            primer = sum(r < 105 and g < 70 for r, g, b in samples)
            assert paint > .72*len(samples)
            assert .055 < primer/len(samples) < .20


def test_intro_inventory_keeps_shared_and_unresolved_maps():
    from tools.cinematic_map_inventory import inventory

    entries = [SimpleNamespace(key=name, environment="city", path=name, filename=name+".png")
               for name in ("alpha", "beta", "gamma")]
    rows = list(inventory(entries, lambda key: "shared.glb" if key != "gamma" else None))
    assert [row[0] for row in rows] == ["alpha", "beta", "gamma"]
    assert [row[-1] for row in rows] == ["shared.glb", "shared.glb", ""]


@pytest.mark.parametrize("mode", [[], ["--clay"]])
@pytest.mark.parametrize("agent", ["Rook", "Oracle", "Null"])
def test_human_shot(mode, agent):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--fixed-fps", "24", "--quit-after", "168", f"res://scenes/{agent.lower()}_studio.tscn",
         "--", *mode],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and f"STUDIO_READY {agent}Body 17" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    assert "Missing surface data" not in log, log


@pytest.mark.parametrize("agent", ["longshot", "rook", "oracle", "null"])
def test_studio_glb_embeds_its_own_portrait(agent):
    folder = GODOT_COMBAT_PROJECT_DIR / "cinematics"
    texture = (folder / f"{agent}_face.png").read_bytes()
    model = (folder / f"{agent}_studio.glb").read_bytes()
    assert texture.startswith(b"\x89PNG")
    assert texture in model


@pytest.mark.parametrize("kind", ["twill", "hide", "knit", "alloy", "canvas", "rubber"])
def test_surface_data_contains_four_nonconstant_channels(kind):
    from PIL import Image

    path = GODOT_COMBAT_PROJECT_DIR / "cinematics/materials" / f"studio_{kind}.png"
    with Image.open(path) as bitmap:
        assert bitmap.mode == "RGBA"
        assert bitmap.size == (1024, 1024)
        assert all(high - low > 20 for low, high in bitmap.getextrema())


@pytest.mark.parametrize("agent", ["longshot", "rook", "oracle", "null"])
def test_studio_clothing_has_bound_detail_and_contact_shading(agent):
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics" / f"{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    body = nodes[agent.title() + "Body"]
    lining = doc["meshes"][nodes["Undersuit"]["mesh"]]["primitives"][0]
    waist = doc["accessors"][lining["attributes"]["POSITION"]]["min"][1]
    assert .77 < waist < .88
    expected = ["Jacket", "Trousers", "Knee reinforcement", "Leg seam", "Gloves"]
    if agent == "rook":
        expected += ["Jacket wrap", "Jacket saddle", "Jacket sleeve cap",
                     "Jacket epaulette", "Pocket welt", "Zip tooth"]
        for label in ("Back dart", "Dart seam", "Rear welt", "Rear stitch"):
            expected.extend([label, label + ".001"])
    if agent in ("null", "oracle"):
        expected += ["Jacket wrap", "Jacket saddle", "Jacket gusset", "Raised collar", "Collar facing",
                     "Webbing", "Lapel", "Zip tooth"]
        if agent == "null":
            expected += ["Pocket welt", "Shoulder shell", "Shoulder inset", "Chevron", "Stud necklace",
                         "Stud pendant", "Safety stripe", "Jacket quilting"]
            assert sum(n.startswith("Jacket quilting") for n in nodes) == 1
            seams, = doc["meshes"][nodes["Jacket quilting"]["mesh"]]["primitives"]
            box = doc["accessors"][seams["attributes"]["POSITION"]]
            assert box["min"][0] < -.17 and box["max"][0] > .17
            assert box["min"][1] < .87 and box["max"][1] > 1.31
            assert "Rain flap" not in nodes
        else:
            assert "Jacket quilting" not in nodes
            expected += ["Rain flap", "Rain binding", "Rain seam", "Patch", "Rank"]
            _, vectors = facial_meshes(agent)
            for label, count in (("Rain binding", 2), ("Rain seam", 6),
                                 ("Waist tab", 2), ("Tab seam", 4), ("Tab binding", 2),
                                 ("Rain pocket", 2), ("Rain flap pocket", 2),
                                 ("Rain pocket seam", 8), ("Rain pocket lip", 2), ("Stud rain pocket", 2),
                                 ("Rain roll", 2), ("Rain roll piping", 2),
                                 ("Rain roll return", 2), ("Rain roll stitch", 2),
                                 ("Rain facing tape", 2), ("Rain facing stitch", 2),
                                 ("Rain facing welt", 2), ("Raised collar", 2),
                                 ("Rain liner", 2), ("Rain turnback", 2),
                                 ("Rain flap back", 2), ("Vent tack", 4)):
                parts = [n for name, n in nodes.items() if name.split(".")[0] == label]
                assert len(parts) == count
                assert all(n["skin"] == body["skin"] for n in parts)
                for part in parts:
                    attrs = doc["meshes"][part["mesh"]]["primitives"][0]["attributes"]
                    box = doc["accessors"][attrs["POSITION"]]
                    if label == "Waist tab":
                        assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
                        assert box["min"][2] < -.045 and box["max"][2] < .025
                        assert .97 < box["min"][1] < box["max"][1] < 1.07
                        assert box["max"][0] - box["min"][0] > .085
                    if label in ("Rain pocket", "Rain flap pocket"):
                        assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
                        assert box["max"][0] < -.04 or box["min"][0] > .04
                        assert box["max"][0] - box["min"][0] > .08
                    if label == "Raised collar":
                        assert 1.50 < box["max"][1] < 1.53
                    if label == "Rain roll":
                        assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
                        # The side falls below the ear while the back
                        # still covers the nape during the head turn.
                        roll = list(vectors(attrs["POSITION"], 3))
                        side = [(abs(x), y) for x, y, z in roll if .04 < z < .12]
                        assert .13 < max(x for x, _ in side) < .142
                        assert 1.44 < max(y for _, y in side) < 1.46
                        assert max(y for _, y, z in roll if z < -.08) > 1.48
                        assert box["min"][1] < 1.38 and 1.47 < box["max"][1] < 1.53
                        assert box["min"][2] < -.07 and box["max"][2] > .19
                        assert .041 < max(-box["max"][0], box["min"][0]) < .052
                    if label == "Rain facing tape":
                        assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
                        assert box["min"][1] < 1.21 and box["max"][1] > 1.38
                        assert .031 < max(-box["max"][0], box["min"][0]) < .038
                        # The dart narrows at the sternum, then flares below the jaw.
                        points = list(vectors(attrs["POSITION"], 3))
                        narrow = min(abs(x) for x, y, z in points if 1.34 < y < 1.38)
                        for height in (1.33, 1.39):
                            edge = min(abs(x) for x, y, z in points if abs(y-height) < .006)
                            assert .006 < edge - narrow < .024
            neck = doc["meshes"][nodes["Neck knit"]["mesh"]]["primitives"][0]
            assert doc["accessors"][neck["attributes"]["POSITION"]]["max"][1] > 1.37
            assert "Shoulder shell" not in nodes
    for label in expected + [body["name"]]:
        node = nodes[label]
        assert node["skin"] == body["skin"]
        prim = doc["meshes"][node["mesh"]]["primitives"][0]
        attrs = prim["attributes"]
        assert {"COLOR_0", "TEXCOORD_0", "WEIGHTS_0", "JOINTS_0"} <= attrs.keys()
        if label.startswith(("Back dart", "Dart seam")):
            # Follow the full back from the hem to underneath the storm yoke.
            box = doc["accessors"][attrs["POSITION"]]
            assert .835 < box["min"][1] < .85
            assert 1.25 < box["max"][1] < 1.28
            assert box["max"][2] < -.025
            assert box["max"][0] < -.11 or box["min"][0] > .11
        if label == "Trousers":
            # Keep both cuffs above the ankle blend and inside the boot shafts.
            positions = doc["accessors"][attrs["POSITION"]]
            view = doc["bufferViews"][positions["bufferView"]]
            start = 28 + length + view.get("byteOffset", 0) + positions.get("byteOffset", 0)
            hems = {-1: float("inf"), 1: float("inf")}
            for i in range(positions["count"]):
                x, y, _ = struct.unpack_from("<fff", raw, start + i * view.get("byteStride", 12))
                side = -1 if x < 0 else 1
                hems[side] = min(hems[side], y)
            assert all(.134 < y < .20 for y in hems.values()), hems
        if label not in ("Trousers", "Jacket"):
            continue
        colour = doc["accessors"][attrs["COLOR_0"]]
        view = doc["bufferViews"][colour["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + colour.get("byteOffset", 0)
        channel = struct.Struct("<" + {5121: "B", 5123: "H", 5126: "f"}[colour["componentType"]])
        channels = {"VEC3": 3, "VEC4": 4}[colour["type"]]
        stride = view.get("byteStride", channels * channel.size)
        values = [channel.unpack_from(raw, start + i * stride)[0] for i in range(colour["count"])]
        assert min(values) < .85 * max(values), label


@pytest.mark.parametrize("agent", ["oracle", "null", "rook", "longshot"])
def test_projected_hair_is_bound_to_the_head(agent):
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics" / f"{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    skin = nodes[agent.title() + "Body"]["skin"]
    joints = [doc["nodes"][i]["name"] for i in doc["skins"][skin]["joints"]]
    locks = [label for label in nodes if label.startswith("Lock")]
    assert locks
    for label in ["Undercut fade", *locks]:
        node = nodes[label]
        assert node["skin"] == skin
        prim, = doc["meshes"][node["mesh"]]["primitives"]
        attrs = prim["attributes"]
        assert "TEXCOORD_0" in attrs
        if label.startswith("Lock"):
            shade = doc["accessors"][attrs["COLOR_0"]]
            assert shade["count"] == doc["accessors"][attrs["POSITION"]]["count"]
            view = doc["bufferViews"][shade["bufferView"]]
            start = 28 + length + view.get("byteOffset", 0) + shade.get("byteOffset", 0)
            channel = struct.Struct("<"+{5121: "B", 5123: "H", 5126: "f"}[shade["componentType"]])
            stride = view.get("byteStride", (3 if shade["type"] == "VEC3" else 4)*channel.size)
            values = [channel.unpack_from(raw, start+i*stride)[0] for i in range(shade["count"])]
            assert 0 < min(values) < .75*max(values)
        ids = doc["accessors"][attrs["JOINTS_0"]]
        view = doc["bufferViews"][ids["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + ids.get("byteOffset", 0)
        joint = struct.Struct("<" + {5121: "B", 5123: "H"}[ids["componentType"]])
        stride = view.get("byteStride", 4 * joint.size)
        assert {joint.unpack_from(raw, start + i * stride)[0]
                for i in range(ids["count"])} == {joints.index("Head")}


def facial_meshes(agent):
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics" / f"{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    meshes = {node["name"]: doc["meshes"][node["mesh"]] for node in doc["nodes"] if "mesh" in node}

    def values(source, count, fmt):
        view = doc["bufferViews"][source["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + source.get("byteOffset", 0)
        vec = struct.Struct("<" + fmt)
        for i in range(count):
            yield vec.unpack_from(raw, start + i * view.get("byteStride", vec.size))

    def vectors(index, size):
        accessor = doc["accessors"][index]
        if accessor["componentType"] in (5121, 5123):
            assert accessor["normalized"]
            fmt, scale = {5121: ("B", 255), 5123: ("H", 65535)}[accessor["componentType"]]
            for row in values(accessor, accessor["count"], f"{size}{fmt}"):
                yield tuple(value / scale for value in row)
            return
        assert accessor["componentType"] == 5126
        if "sparse" not in accessor:
            yield from values(accessor, accessor["count"], f"{size}f")
            return
        sparse = accessor["sparse"]
        ids = sparse["indices"]
        indices = values(ids, sparse["count"], {5121: "B", 5123: "H", 5125: "I"}[ids["componentType"]])
        deltas = values(sparse["values"], sparse["count"], f"{size}f")
        changes = {i: delta for (i,), delta in zip(indices, deltas)}
        for i in range(accessor["count"]):
            yield changes.get(i, (0,) * size)

    return meshes, vectors


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_studio_crown_has_hair_above_the_zero_v_pole(agent):
    meshes, vectors = facial_meshes(agent)
    cap = meshes["Undercut fade"]["primitives"][0]["attributes"]
    points = list(zip(vectors(cap["POSITION"], 3), vectors(cap["TEXCOORD_0"], 2), strict=True))
    (x, y, z), (_, pole_v) = max(points, key=lambda pair: pair[0][1])
    assert pole_v == 0 and min(points, key=lambda pair: pair[0][1])[1][1] == 1
    coverage = sum(
        1 for name, mesh in meshes.items() if name.startswith("Lock")
        for px, py, pz in vectors(mesh["primitives"][0]["attributes"]["POSITION"], 3)
        if abs(px-x) < .006 and abs(pz-z) < .006 and py > y+.002
    )
    assert coverage > 20, (agent, coverage)


def test_oracle_shadow_preserves_light_on_the_clavicles():
    from statistics import median

    meshes, vectors = facial_meshes("oracle")
    attrs = meshes["OracleBody"]["primitives"][0]["attributes"]
    samples = [(abs(x), y, colour[2]) for (x, y, z), colour in zip(
        vectors(attrs["POSITION"], 3), vectors(attrs["COLOR_0"], 4), strict=True
    ) if z > .05]

    def light(u, h):
        return median(c for x, y, c in samples if abs(x-u) < .009 and abs(y-h) < .008)

    assert .35 < light(.02, 1.38) < .65
    assert light(.04, 1.34) > .82
    assert light(.04, 1.34) - light(0., 1.34) > .2


def test_oracle_neck_relief_tracks_both_sides_of_the_turn():
    from statistics import median

    meshes, vectors = facial_meshes("oracle")
    attrs = meshes["OracleBody"]["primitives"][0]["attributes"]
    # Two sections below the jaw, perpendicular to the rising ridge.
    points = [(x, y, z - (.083 - .062 * (y - 1.354) / .101))
              for x, y, z in vectors(attrs["POSITION"], 3) if 1.398 < y < 1.427]
    for sign in (-1, 1):
        for height in (1.405, 1.420):
            rear, crest, front = (
                median(sign*x for x, y, offset in points if sign*x > .03
                       and abs(y-height) < .006 and abs(offset-band) < .006)
                for band in (-.019, 0., .019)
            )
            # The ridge stands proud of its flanks without a sharp spike.
            assert .003 < crest - (rear + front) / 2 < .008


def test_oracle_hoops_meet_both_lobes_and_hang_free():
    from math import dist

    meshes, vectors = facial_meshes("oracle")

    def points(name):
        attrs = meshes[name]["primitives"][0]["attributes"]
        return list(vectors(attrs["POSITION"], 3))

    skin, metal = points("OracleBody"), points("Stud cuff")
    for sign in (-1, 1):
        ear = [p for p in skin if sign*p[0] > .063 and 1.465 < p[1] < 1.49]
        hoop = [p for p in metal if .063 < sign*p[0] < .085 and 1.45 < p[1] < 1.49]
        crown = [p for p in hoop if p[1] > 1.476]
        bottom = [p for p in hoop if p[1] < 1.465]
        assert min(dist(a, b) for a in crown for b in ear) < .0015
        assert min(dist(a, b) for a in bottom for b in ear) > .005


def test_oracle_zip_opens_in_a_v_below_the_collar():
    meshes, vectors = facial_meshes("oracle")
    halves = [mesh for name, mesh in meshes.items() if name.split(".")[0] == "Lapel"]
    assert len(halves) == 2
    for half in halves:
        attrs = half["primitives"][0]["attributes"]
        points = list(vectors(attrs["POSITION"], 3))
        # Half widths of the clear opening from zip to collar, in metres.
        lower, middle, upper = (
            min(abs(x) for x, y, z in points if abs(y-height) < .006 and z > .11)
            for height in (1.15, 1.20, 1.25)
        )
        assert .009 < lower < .023
        assert lower + .008 < middle < .04
        assert middle + .015 < upper < .072


def test_oracle_knit_reaches_below_staggered_zip():
    meshes, vectors = facial_meshes("oracle")

    def points(name):
        attrs = meshes[name]["primitives"][0]["attributes"]
        return list(vectors(attrs["POSITION"], 3))

    teeth = points("Zip tooth")
    hem = min(y for x, y, _ in points("Neck knit") if abs(x) < .02)
    assert hem < min(y for _, y, _ in teeth)
    # Each metal tooth has a round section. Only gaps between teeth
    # exceed 1.5 mm, the facets of a single tooth stay closer together.
    starts = []
    for sign in (-1, 1):
        heights = sorted(y for x, y, _ in teeth if sign*x > 0)
        starts.append([heights[0]] + [b for a, b in zip(heights, heights[1:]) if b-a > .0015])
    assert len(starts[0]) == len(starts[1]) == 84
    for left, right in zip(*starts):
        assert .002 < right-left < .0026


def test_female07_hood_is_mesh_geometry_over_the_crown():
    meshes, vectors = facial_meshes("female07")
    hood = meshes["Rain hood"]["primitives"][0]
    points = list(vectors(hood["attributes"]["POSITION"], 3))
    assert max(y for _, y, _ in points) > 1.64
    assert min(y for _, y, _ in points) < 1.40
    assert min(x for x, _, _ in points) < -.105
    assert max(x for x, _, _ in points) > .105
    assert "Hood binding" in meshes and "Hood top seam" in meshes


def test_female08_ponytail_moves_below_the_tie_and_keeps_roots_fixed():
    meshes, vectors = facial_meshes("female08")
    assert "Tie" in meshes
    tails = [m for name, m in meshes.items() if name.startswith("Lock Curl")]
    assert tails
    for tail in tails:
        primitive = tail["primitives"][0]
        index = tail["extras"]["targetNames"].index("Sway")
        rest = vectors(primitive["attributes"]["POSITION"], 3)
        delta = vectors(primitive["targets"][index]["POSITION"], 3)
        travel = [(y, abs(dx)) for (_, y, _), (dx, _, _) in zip(rest, delta)]
        assert max(dx for y, dx in travel if y > 1.63) < .0001
        assert max(dx for y, dx in travel if y < 1.46) > .015


def test_male47_has_independent_jaw_groom_and_ear_plugs():
    def jaw_width(actor):
        meshes, vectors = facial_meshes(actor)
        body = meshes[actor.title()+"Body"]
        assert {"Speak", "Round", "Blink", "Focus"} <= set(body["extras"]["targetNames"])
        points = vectors(body["primitives"][0]["attributes"]["POSITION"], 3)
        return max(abs(x) for x, y, z in points if 1.425 < y < 1.445 and z > .11)

    assert jaw_width("male47") < jaw_width("oracle") - .003
    meshes, _ = facial_meshes("male47")
    assert sum(k.startswith("Ear plug") for k in meshes) == 2
    assert sum(k.startswith("Titanium rim") for k in meshes) == 2
    assert any(k.startswith("Lock") for k in meshes)
    assert not any(k.startswith(("Lock Curl", "Lock Sweep")) for k in meshes)


def test_oracle_sweep_preserves_air_above_the_fade():
    meshes, vectors = facial_meshes("oracle")

    def peak(mesh):
        attrs = mesh["primitives"][0]["attributes"]
        return max(y for _, y, _ in vectors(attrs["POSITION"], 3))

    fade = peak(meshes["Undercut fade"])
    crest = max(peak(mesh) for name, mesh in meshes.items() if name.startswith("Lock"))
    assert .010 < crest - fade < .019
    # Keep a group of locks ahead of the forehead, independent of the
    # thin loose curl on the other side of the part.
    forward = [z for name, mesh in meshes.items() if name.startswith("Lock")
               for prim in mesh["primitives"]
               for x, y, z in vectors(prim["attributes"]["POSITION"], 3)
               if -.03 < x < 0 and y > 1.59 and z > .142]
    assert len(forward) > 100 and max(forward) < .153


def test_oracle_patch_uvs_fit_embroidered_binding():
    meshes, vectors = facial_meshes("oracle")
    patches = [mesh for name, mesh in meshes.items() if name.startswith("Patch")]
    assert len(patches) == 2
    for patch in patches:
        attrs = patch["primitives"][0]["attributes"]
        u, v = zip(*vectors(attrs["TEXCOORD_0"], 2))
        # A drift of even half a millimetre uncentres the stitches.
        assert (min(u), max(u), min(v), max(v)) == pytest.approx(
            (0., .08879, .8838, 1.), abs=.0001
        )


def test_oracle_harness_matches_portrait_sides_and_seal_sits_on_tab():
    meshes, vectors = facial_meshes("oracle")

    def points(name):
        attrs = meshes[name]["primitives"][0]["attributes"]
        assert {"WEIGHTS_0", "JOINTS_0", "TEXCOORD_0", "COLOR_0"} <= attrs.keys()
        return list(vectors(attrs["POSITION"], 3))

    sleeve = points("Harness sleeve")
    tab = points("Harness tab")
    assert max(x for x, _, _ in sleeve) < -.11
    assert min(x for x, _, _ in tab) > .11
    assert max(y for _, y, _ in sleeve) > 1.41
    for label in ("Seal ring", "Seal ring.001", "Seal chevron", "Seal chevron.001"):
        outline = points(label)
        for axis in (0, 1):
            low, high = min(p[axis] for p in tab), max(p[axis] for p in tab)
            assert all(low < p[axis] < high for p in outline)
        assert 0 < max(z for _, _, z in outline)-max(z for _, _, z in tab) < .008


def garment_frame(tmp_path, *options):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    frame = tmp_path / "jersey.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--audio-driver", "Dummy",
         "--quit-after", "80", "--resolution", "1920x1080", "--fixed-fps", "24",
         "--script", "res://tests/studio_jersey.gd", "--", frame.as_posix(), *options],
        capture_output=True, text=True, timeout=90,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    return frame


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_null_collar_lining_retains_folds_under_blue_light(tmp_path):
    from PIL import Image, ImageStat

    with Image.open(garment_frame(tmp_path, "--lining")) as shot:
        # Inside the raised collar between the hoop and metal guard.
        patch = ImageStat.Stat(shot.crop((1120, 462, 1190, 504)).convert("RGB"))
        assert 60 < patch.mean[2] < 95
        assert 7 < patch.stddev[2] < 23


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_jersey_is_finer_than_neck_binding(tmp_path):
    from PIL import Image, ImageChops, ImageStat

    with Image.open(garment_frame(tmp_path)) as shot:
        assert shot.size == (1920, 1080)
        gray = shot.convert("L")

    def contrast(top, bottom, shift):
        area = gray.crop((906, top, 990, bottom))
        other = gray.crop((906 + shift, top, 990 + shift, bottom))
        return ImageStat.Stat(ImageChops.difference(area, other)).mean[0]

    # Three pixels span half a coarse rib in the opening pose.
    assert contrast(770, 784, 3) > 6
    assert contrast(818, 1000, 3) < 5
    assert contrast(818, 1000, 1) > 1
    # Across several courses the yarn should break up the repeating ribs
    # without creating broad bright bands between the harness panels.
    current = gray.crop((906, 818, 990, 1000))
    below = gray.crop((906, 824, 990, 1006))
    assert 2.45 < ImageStat.Stat(ImageChops.difference(current, below)).mean[0] < 3.8


@pytest.mark.parametrize("agent", ["longshot", "rook", "oracle", "null"])
def test_fitted_layer_keeps_neck_and_sleeve_weights(agent):
    doc, vectors = studio_geometry(agent)
    layer, = (n for n in doc["nodes"] if n["name"] == "Base layer")
    surface, = doc["meshes"][layer["mesh"]]["primitives"]
    attrs = surface["attributes"]
    assert {"POSITION", "TEXCOORD_0", "TEXCOORD_1", "COLOR_0"} <= attrs.keys()
    bones = [doc["nodes"][i]["name"] for i in doc["skins"][layer["skin"]]["joints"]]
    active = {bones[j] for js, ws in zip(vectors(attrs["JOINTS_0"]), vectors(attrs["WEIGHTS_0"]), strict=True)
              for j, weight in zip(js, ws) if weight > .01}
    assert {"Chest", "Neck", "ArmL", "ArmR"} <= active
    assert "Head" not in active
    points = list(vectors(attrs["POSITION"], 3))
    assert 1.35 < max(y for x, y, z in points if abs(x) < .02 and z > .05) < 1.38
    if agent == "longshot":
        assert {"ForearmL", "ForearmR"} <= active
        for sign in (-1, 1):
            cuff = [z for x, y, z in points if sign*x > .39 and y < 1.14]
            assert cuff and max(cuff) > .13


def studio_mask_log(view):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    frame_budget = 18060
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--audio-driver", "Dummy",
         "--quit-after", str(frame_budget), "--fixed-fps", "24",
         "--script", f"res://tests/studio_{view}.gd"],
        capture_output=True, text=True, timeout=max(120, frame_budget / 60),
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
    return log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_studio_lips_close_during_dialogue_pauses():
    log = studio_mask_log("lips")
    assert "LIP_PAUSES_OK" in log and log.count("LIPS ") == 100, log
    assert "PAUSES female08 " in log and "PAUSES male47 " in log, log
    for actor, count in {"longshot": 105, "oracle": 102, "null": 108, "rook": 92}.items():
        assert f"PAUSES {actor} {count} max=" in log, log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("view", ["coverage", "nape"])
def test_studio_clothing_covers_humans_through_dialogue(view):
    log = studio_mask_log(view)
    if view == "coverage":
        assert log.count(" peak=0") == 100, log
    for actor in ("longshot", "rook", "oracle", "null", "male47", "female08", "male07", "male20", "male25", "female29", "female44", "female39", "female02", "female04", "female07", "female10", "female01", "female03", "female05", "female09", "female11", "female12", "female13", "female14", "female15", "female16", "female17", "female18", "female19", "female20", "female21", "female22", "female23", "female24", "female25", "female26", "female27", "female28", "female30", "female31", "female32", "female33", "female34", "female35", "female36", "female37", "female38", "female40", "female41", "female42", "female43", "female45", "female46", "female47", "female48", "female49", "female50", "male01", "male02", "male03", "male04", "male05", "male06", "male08", "male09", "male10", "male11", "male12", "male13", "male15", "male17", "male18", "male19", "male21", "male22", "male23", "male24", "male26", "male27", "male28", "male29", "male30", "male31", "male32", "male33", "male34", "male35", "male36", "male37", "male38", "male39", "male40", "male41", "male42", "male43", "male44", "male45", "male46", "male48", "male50"):
        expected = f"COVERAGE {actor} control=" if view == "coverage" else f"NAPE {actor} 168"
        assert expected in log, log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_longshot_armhole_silhouette(tmp_path):
    from PIL import Image

    with Image.open(garment_frame(tmp_path, "--silhouette")) as shot:
        def background(x, y):
            area = shot.crop((x, y, x + 100, y + 60)).convert("RGB")
            return sum(g > 200 and r < 40 and b < 40 for r, g, b in area.getdata())

        for x in (610, 1210):
            # Narrow crease above the binding, daylight below the upper arm.
            assert background(x, 745) < 150
            assert 900 < background(x, 950) < 2400


def test_longshot_collar_returns_under_harness_and_closes_at_nape():
    meshes, vectors = facial_meshes("longshot")

    def surfaces(label):
        return [list(vectors(mesh["primitives"][0]["attributes"]["POSITION"], 3))
                for name, mesh in meshes.items() if name.split(".")[0] == label]

    assert len(surfaces("Inner piping")) == 4
    assert len(surfaces("Lapel tab")) == 6
    thread, = surfaces("Collar stitch")
    for sign in (-1, 1):
        assert sum(sign*x > .09 and y > 1.4 for x, y, z in thread) > 80
    left, right = surfaces("Raised lapel")
    for panel in (left, right):
        # At the throat the opening narrows, then the lower tip folds
        # outwards under the webbing instead of hanging over bare skin.
        front = [(abs(x), y, z) for x, y, z in panel if z > .11]
        assert min(x for x, y, z in front if 1.33 < y < 1.36) < .075
        assert min(x for x, y, z in front if y < 1.30) > .085
        assert 1.44 < max(y for x, y, z in panel) < 1.47
        # The stand rolls back toward the neck above the shoulder.
        upper = [abs(x) for x, y, z in panel if y > 1.42 and -.03 < z < .08]
        assert .105 < max(upper) < .117
    def nape(panel):
        return {(round(y, 4), round(z, 4)) for x, y, z in panel if abs(x) < .001}
    assert len(nape(left) & nape(right)) >= 24


def test_longshot_lining_dips_below_both_armholes():
    meshes, vectors = facial_meshes("longshot")
    attrs = meshes["Undersuit"]["primitives"][0]["attributes"]
    lining = list(vectors(attrs["POSITION"], 3))
    assert max(y for x, y, z in lining if abs(x) < .1) > 1.20
    for sign in (-1, 1):
        # Sample across the ribcage. At 14 cm the torso narrows and
        # a horizontal cut would only measure the flare at the hip.
        highest = max(y for x, y, z in lining if sign*x > .130)
        assert 1.135 < highest < 1.17


def test_longshot_side_stitches_follow_both_vest_panels():
    meshes, vectors = facial_meshes("longshot")

    def surface(name):
        attrs = meshes[name]["primitives"][0]["attributes"]
        assert {"WEIGHTS_0", "JOINTS_0", "TEXCOORD_0", "COLOR_0"} <= attrs.keys()
        return list(vectors(attrs["POSITION"], 3))

    panels = [surface(name) for name in meshes if name.split(".")[0] == "Jacket"]
    # Both rows below both buckles share one skinned draw surface.
    assert [name for name in meshes if name.startswith("Slider stitch")] == ["Slider stitch"]
    stitches = surface("Slider stitch")
    for sign in (-1, 1):
        for height in (1.28456, 1.28926):
            row = [sign*x for x, y, z in stitches if sign*x > 0 and abs(y-height) < .001]
            assert .035 < max(row)-min(row) < .041
            assert all(.08 < x < .124 for x in row)
    threads = [surface(name) for name in meshes if name.startswith("Dart stitch")]
    assert len(panels) == 2 and len(threads) == 4
    for panel in panels:
        side = [line for line in threads if line[0][0]*sum(p[0] for p in panel) > 0]
        assert len(side) == 2
        for line in side:
            assert max(p[1] for p in line) - min(p[1] for p in line) > .29
            for point in line[::64]:
                assert min(math.dist(point, p) for p in panel) < .007


def test_longshot_elbow_weights_follow_the_bend():
    meshes, vectors = facial_meshes("longshot")
    attrs = meshes["LongshotBody"]["primitives"][0]["attributes"]
    # Sample both sides of the elbow along the rest-pose bisector.
    for sign in (-1, 1):
        samples = []
        for (x, y, z), weights in zip(vectors(attrs["POSITION"], 3),
                                      vectors(attrs["WEIGHTS_0"], 4), strict=True):
            if sign*x > .27:
                distance = .59*(abs(x)-.313)-.69*(y-1.16576)+.41*(z-.013)
                samples.append((distance, sorted(weights)[-2]))
        joint = [w for d, w in samples if abs(d) < .01]
        assert len(joint) > 80 and min(joint) > .25
        for span in (-.07, .07):
            shaft = [w for d, w in samples if abs(d-span) < .01]
            assert len(shaft) > 20 and max(shaft) < .05


def test_longshot_gloves_end_inside_both_wrist_guards():
    meshes, vectors = facial_meshes("longshot")

    def spans(label, side):
        attrs = meshes[label]["primitives"][0]["attributes"]
        return [.506*(abs(x)-.412)-.455*(y-1.07676)+.731*(z-.156)
                for x, y, z in vectors(attrs["POSITION"], 3) if side*x > 0]

    for sign in (-1, 1):
        guard = spans("Gloves binding", sign) + spans("Gloves binding.001", sign)
        edge = min(spans("Gloves", sign))
        assert min(guard)+.005 < edge < max(guard)-.015


@pytest.mark.parametrize("agent,outer_height", [("longshot", 1.352), ("oracle", 1.347)])
def test_clavicles_rise_from_the_sternum(agent, outer_height):
    from statistics import median

    meshes, vectors = facial_meshes(agent)
    attrs = meshes[agent.title()+"Body"]["primitives"][0]["attributes"]
    skin = [(x,y,z) for x,y,z in vectors(attrs["POSITION"], 3)
            if 1.32 < y < 1.37 and z > .05]
    for sign in (-1, 1):
        def depth(lateral, height):
            return median(z for x,y,z in skin
                          if abs(sign*x-lateral) < .01 and abs(y-height) < .005)

        # The ridge rises towards the shoulder with a hollow above it.
        for lateral, height in ((.03, 1.336), (.05, 1.344), (.07, outer_height)):
            crest = depth(lateral, height)
            assert .099 < crest < .108
            assert .005 < crest-depth(lateral, 1.36) < .024


def test_longshot_jaw_angle_and_chin_pads():
    meshes, vectors = facial_meshes("longshot")
    face = meshes["LongshotBody"]
    surface, = face["primitives"]
    rest = list(vectors(surface["attributes"]["POSITION"], 3))
    speak = face["extras"]["targetNames"].index("Speak")
    offsets = list(vectors(surface["targets"][speak]["POSITION"], 3))
    for sign in (-1, 1):
        angle = max(sign*x for x, y, z in rest if abs(y-1.433) < .004 and .085 < z < .115)
        assert .059 < angle < .062
        for amount in (0., .5, 1.):
            chin = [(sign*x, y+amount*dy) for (x, y, z), (_, dy, _) in zip(rest, offsets, strict=True)
                    if 1.38 < y < 1.43 and z > .126]
            centre = min(h for x, h in chin if abs(x) < .006)
            pad = min(h for x, h in chin if .016 < x < .022)
            slope = min(h for x, h in chin if .028 < x < .032)
            # The earlier pointed chin climbed 2.9 mm within the first
            # 16 mm. Keep a flatter centre and the turn up into the jaw.
            assert abs(pad-centre) < .0015 and .004 < slope-pad < .011


def test_longshot_speech_rolls_lower_lip_and_preserves_centre_width():
    meshes, vectors = facial_meshes("longshot")
    face = meshes["LongshotBody"]
    surface, = face["primitives"]
    rest = list(vectors(surface["attributes"]["POSITION"], 3))

    def movement(name):
        i = face["extras"]["targetNames"].index(name)
        return vectors(surface["targets"][i]["POSITION"], 3)

    lower = []
    gathered = []
    for (x, y, z), (dx, dy, dz), (pull, _, _) in zip(
            rest, movement("Labial"), movement("Round"), strict=True):
        if dy > .00001:
            assert 1.43 < y < 1.45 and z > .128
            assert dx == 0 and dz < 0
            lower.append((dy, dz))
        if .003 < abs(x) < .016 and 1.445 < y < 1.451 and z > .15:
            gathered.append((x + pull) / x)
    assert len(lower) > 100 and max(lower)[0] > .0014
    assert min(dz for _, dz in lower) < -.0025
    # The combined open/round correction moves the lip margins in opposite
    # directions at the centre and the sides, without shifting the chin.
    correction = movement("RoundedOpen")
    middle, sides = [], []
    for (x, y, z), (dx, dy, dz) in zip(rest, correction, strict=True):
        assert dx == 0 and dz == 0
        if y < 1.41 or y > 1.49:
            assert abs(dy) < .000001
        if 1.441 < y < 1.447 and z > .14:
            if abs(x) < .005:
                middle.append(dy)
            if .016 < abs(x) < .023:
                sides.append(dy)
    assert min(middle) < -.001 and max(sides) > .001
    # No pinched vertical seam through the lower lip on "son" and "ou".
    assert len(gathered) > 20 and .62 < min(gathered) <= max(gathered) < .69


def test_longshot_deltoid_tapers_into_the_upper_arm():
    meshes, vectors = facial_meshes("longshot")
    attrs = meshes["LongshotBody"]["primitives"][0]["attributes"]
    for sign in (-1, 1):
        # Cross sections in centimetres along the diagonal rest pose.
        arm = []
        for x, y, z in vectors(attrs["POSITION"], 3):
            if sign*x <= .17:
                continue
            dx, dy = sign*x*100-19, y*100-134.176
            arm.append((.57*dx-.82*dy, .82*dx+.57*dy, z*100))
        sections = []
        for distance in (4.5, 7, 12):
            ring = [(width, depth) for along, width, depth in arm if abs(along-distance) < .9]
            assert len(ring) > 40
            sections.append(tuple(map(max, zip(*ring))))
        cap, junction, biceps = sections
        assert cap[0] > junction[0] > biceps[0]
        # A monotone but almost flat shelf also passes the taper check.
        # Require a curved lateral silhouette across the shoulder cap.
        outer = [max(width for along, width, _ in arm if abs(along-d) < .62)
                 for d in (2, 4, 8)]
        assert .28 < outer[1]-max(outer[0], outer[2]) < .85
        assert .5 < min(cap[1], biceps[1])-junction[1] < 1.6


@pytest.mark.parametrize("agent", ["null", "longshot", "rook", "oracle"])
def test_expression_shapes_are_local_and_pull_in_opposite_directions(agent):
    meshes, vectors = facial_meshes(agent)
    face = meshes[agent.title() + "Body"]
    surface, = face["primitives"]
    rest = list(vectors(surface["attributes"]["POSITION"], 3))

    def movement(name):
        index = face["extras"]["targetNames"].index(name)
        delta = vectors(surface["targets"][index]["POSITION"], 3)
        return [(p, d) for p, d in zip(rest, delta, strict=True) if max(map(abs, d)) > .0001]

    brow = movement("Question")
    assert all(y > 1.52 and z > .12 for (_, y, z), _ in brow)
    assert max(d[1] for p, d in brow if p[0] > .02) > .005
    assert max(d[1] for p, d in brow if p[0] < 0) < .0015
    focus = movement("Focus")
    assert min(d[1] for p, d in focus if p[1] > 1.52) < -.002
    assert max(d[1] for p, d in focus if p[1] < 1.51) > .002
    spread = movement("Spread")
    assert all(1.42 < y < 1.48 and x * dx > 0 for (x, y, _), (dx, _, _) in spread)
    for sign in (-1, 1):
        assert max(sign*d[0] for _, d in spread) > .003
        assert min(sign*d[0] for p, d in movement("Round") if sign*p[0] > .015) < -.004
    if agent == "longshot":
        press = movement("Press")
        assert all(1.40 < y < 1.49 and z > .12 for (_, y, z), _ in press)
        assert max(d[0] for p, d in press if p[0] > 0) > .002
        assert max(abs(d[0]) for p, d in press if p[0] < 0) < .0002


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_centre_lips_touch_then_release(agent):
    meshes, vectors = facial_meshes(agent)
    face = meshes[agent.title() + "Body"]
    surface, = face["primitives"]
    index = face["extras"]["targetNames"].index("Speak")
    rest = vectors(surface["attributes"]["POSITION"], 3)
    speech = vectors(surface["targets"][index]["POSITION"], 3)
    # Identify the moving lip by its downward travel, independent of vertex order.
    seam = [(y, dy) for (x, y, z), (_, dy, _) in zip(rest, speech, strict=True)
            if abs(x) < .0002 and 1.445 < y < 1.453 and z > .151]
    for weight, lo, hi in ((0, -.0003, .0001), (1, .007, .011)):
        upper = min(y + weight * dy for y, dy in seam if dy > -.004)
        lower = max(y + weight * dy for y, dy in seam if dy < -.004)
        assert lo < upper - lower < hi


@pytest.mark.parametrize("agent", ["longshot", "oracle", "rook"])
def test_short_curls_pin_roots_and_move_tips(agent):
    meshes, vectors = facial_meshes(agent)
    travel = []
    for name, mesh in meshes.items():
        if not name.startswith("Lock Curl"):
            continue
        prim, = mesh["primitives"]
        sway = prim["targets"][mesh["extras"]["targetNames"].index("Sway")]
        uv = vectors(prim["attributes"]["TEXCOORD_0"], 2)
        deltas = vectors(sway["POSITION"], 3)
        for (_, v), (dx, dy, dz) in zip(uv, deltas, strict=True):
            if v > .64:
                assert (dx, dy, dz) == (0., 0., 0.)
            if v < .05:
                travel.append(abs(dx))
    assert travel and .004 < max(travel) < .02


def test_longshot_swept_crown_and_tucked_temple():
    meshes, vectors = facial_meshes("longshot")
    crest, curls = [], []
    for name, mesh in meshes.items():
        if not name.startswith("Lock"):
            continue
        surface, = mesh["primitives"]
        for x, y, z in vectors(surface["attributes"]["POSITION"], 3):
            if y > 1.65:
                crest.append((x, y))
            if name.startswith("Lock Curl"):
                curls.append((x, y, z))
    # Keep the swept crown above the scalp, off centre and below the
    # previous 1.669 m peak. Preserve the long strand over the right brow.
    assert len(crest) > 500
    assert 1.655 < max(y for _, y in crest) < 1.662
    assert sum(x for x, _ in crest) / len(crest) < -.01
    assert 1.52 < min(y for x, y, _ in curls if x < 0) < 1.53
    assert min(y for x, y, _ in curls if x > .04) > 1.54
    assert max(x for x, _, _ in curls) < .074


def test_rook_fixed_locks_turn_in_above_the_temple():
    meshes, vectors = facial_meshes("rook")
    tips = []
    for name, mesh in meshes.items():
        if not name.startswith("Lock") or "Curl" in name:
            continue
        attrs = mesh["primitives"][0]["attributes"]
        tips.extend(x for (x, y, z), (_, t) in zip(
            vectors(attrs["POSITION"], 3), vectors(attrs["TEXCOORD_0"], 2), strict=True
        ) if t < .01 and y > 1.55 and z > .08)
    # The loose curl can swing past the temple. Fixed ends should tuck
    # behind it, not extend 107 mm from the centre of the forehead.
    assert len(tips) > 2000
    assert -.083 < min(tips) < -.067


def test_rook_front_crest_sweeps_away_from_the_part():
    meshes, vectors = facial_meshes("rook")
    # Measure the bulk of the upper fringe. A handful of longer flyaway
    # strands should not count as a swept silhouette.
    xs = sorted(x for name, mesh in meshes.items() if name.startswith("Lock")
                for surface in mesh["primitives"]
                for x, y, z in vectors(surface["attributes"]["POSITION"], 3)
                if y > 1.63 and z > .10)
    assert len(xs) > 10000
    assert -.062 < xs[len(xs) // 20] < -.048
    assert .030 < xs[19 * len(xs) // 20] < .040


def test_oracle_sweep_flexes_only_between_anchored_ends():
    meshes, vectors = facial_meshes("oracle")
    groups = 0
    for name, mesh in meshes.items():
        if not name.startswith("Lock Sweep"):
            continue
        prim, = mesh["primitives"]
        sway = prim["targets"][mesh["extras"]["targetNames"].index("Sway")]
        uv = vectors(prim["attributes"]["TEXCOORD_0"], 2)
        deltas = vectors(sway["POSITION"], 3)
        travel = []
        for (_, v), delta in zip(uv, deltas, strict=True):
            if v < .07 or v > .93:
                assert delta == (0., 0., 0.)
            if .47 < v < .61:
                travel.append(math.hypot(*delta))
        assert travel and .003 < min(travel) <= max(travel) < .0055
        groups += 1
    assert groups == 5


def test_oracle_forelock_returns_to_the_arcade_part():
    from statistics import mean

    meshes, vectors = facial_meshes("oracle")
    samples = []
    for name, mesh in meshes.items():
        if name.startswith("Lock Curl"):
            attrs = mesh["primitives"][0]["attributes"]
            samples.extend(zip(vectors(attrs["POSITION"], 3), vectors(attrs["TEXCOORD_0"], 2), strict=True))
    tips = [p for p, (_, v) in samples if v < .01]
    bend = [p for p, (_, v) in samples if .33 < v < .36]
    # The tips used to fall in a second group near the centre of the brow.
    assert .024 < mean(x for x, _, _ in tips) < .031
    assert .01 < mean(x for x, _, _ in bend) - mean(x for x, _, _ in tips) < .017
    assert .002 < mean(z for _, _, z in bend) - mean(z for _, _, z in tips) < .006


def test_longshot_free_ends_turn_back_toward_the_temple():
    from statistics import mean

    meshes, vectors = facial_meshes("longshot")
    bundles = 0
    for name, mesh in meshes.items():
        if not name.startswith("Lock Curl"):
            continue
        attrs = mesh["primitives"][0]["attributes"]
        hair = list(zip(vectors(attrs["POSITION"], 3), vectors(attrs["TEXCOORD_0"], 2), strict=True))
        # Measure the last eighth of each colour group in rest space.
        # Straight tips stood away from the brow and formed parallel wires.
        end = [z for (_, _, z), (_, t) in hair if t < .01]
        bend = [z for (_, _, z), (_, t) in hair if .12 < t < .14]
        assert len(bend) == len(end) > 0
        assert .003 < mean(bend)-mean(end) < .009, name
        bundles += 1
    assert bundles >= 3


def test_null_outer_locks_turn_back_further_than_inner_fringe():
    from statistics import median

    meshes, vectors = facial_meshes("null")
    bends = {"Lock Veil": [], "Lock Fringe": []}
    for name, mesh in meshes.items():
        group = name.split(".")[0]
        if group not in bends:
            continue
        attrs = mesh["primitives"][0]["attributes"]
        # Follow a single longitude on each strand. Compare its cheek bend
        # with the chord between the lower third and the free end.
        strand = []
        for point, (u, t) in zip(vectors(attrs["POSITION"], 3),
                                 vectors(attrs["TEXCOORD_0"], 2), strict=True):
            if u != 0:
                continue
            strand.append(point)
            if t == 0:
                _, y, z = point
                if y < 1.45:
                    _, h, b = strand[-1-round((len(strand)-1)/6)]
                    _, k, c = strand[-1-round((len(strand)-1)/3)]
                    assert k > h > y
                    bends[group].append(z+(c-z)*(h-y)/(k-y)-b)
                strand.clear()
        assert not strand
    assert min(map(len, bends.values())) >= 40
    assert .006 < median(bends["Lock Veil"])-median(bends["Lock Fringe"]) < .016


def test_null_fringe_moves_only_below_the_hairline():
    meshes, vectors = facial_meshes("null")
    groups = set()
    for name, mesh in meshes.items():
        if not name.startswith("Lock"):
            continue
        prim, = mesh["primitives"]
        group = name.split(".")[0]
        groups.add(group)
        if group == "Lock":
            assert "targets" not in prim
            continue
        sway = prim["targets"][mesh["extras"]["targetNames"].index("Sway")]
        travel = 0
        for (x, y, z), delta in zip(vectors(prim["attributes"]["POSITION"], 3),
                                    vectors(sway["POSITION"], 3), strict=True):
            if y > 1.57 or x > -.035 or z < .08:
                assert delta == (0., 0., 0.)
            travel = max(travel, abs(delta[0]))
        assert .015 < travel < .035
    assert groups == {"Lock", "Lock Veil", "Lock Fringe"}


@pytest.mark.parametrize("scene,marker", [
    ("studio_fringe", "FRINGE_DELAY_OK"),
    ("studio_lapel", "COLLAR_SIDES 168"),
    ("studio_hoops", "HOOP_CLEARANCE 168 frames"),
    ("studio_question", "QUESTION_POSES_OK 168 x 3"),
    ("studio_shoulders", "SHOULDERS_OK 168 x 2"),
])
def test_dialogue_motion(scene, marker):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--script", f"res://tests/{scene}.gd"],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and marker in log, log
    assert "SCRIPT ERROR" not in log, log


@pytest.mark.parametrize("agent", ["longshot", "rook", "null", "oracle"])
def test_temple_depth_and_ear_shadows_survive_export(agent):
    meshes, vectors = facial_meshes(agent)
    attrs = meshes[agent.title() + "Body"]["primitives"][0]["attributes"]
    shadows = {-1: [], 1: []}
    for (x, y, z), (_, depth), (_, _, shade, _) in zip(
        vectors(attrs["POSITION"], 3), vectors(attrs["TEXCOORD_1"], 2),
        vectors(attrs["COLOR_0"], 4), strict=True,
    ):
        if abs(x) > .065 and 1.45 < y < 1.55:
            assert depth == pytest.approx(.5 + 1.8*z, abs=1e-5)
            shadows[1 if x > 0 else -1].append(shade)
    for shell in shadows.values():
        assert len(shell) > 100
        assert .28 < min(shell) < .6 and max(shell) > .9


@pytest.mark.parametrize("agent", ["longshot", "rook", "null", "oracle"])
def test_blink_preserves_brow_and_iris_coordinates(agent):
    meshes, vectors = facial_meshes(agent)
    body = meshes[agent.title() + "Body"]
    prim, = body["primitives"]
    blink = prim["targets"][body["extras"]["targetNames"].index("Blink")]
    closure = []
    for (x, y, z), delta in zip(vectors(prim["attributes"]["POSITION"], 3), vectors(blink["POSITION"], 3)):
        if y >= 1.525 or (abs(x) < .021 and y >= 1.522):
            assert delta == (0, 0, 0)
        if z > .13 and abs(abs(x) - .031) < .003:
            closure.append(delta[1])
    assert min(closure) < -.004 and max(closure) > .001
    for side in ("L", "R"):
        for label, radius in (("Iris", .5), ("Pupil", .028 / .136)):
            part, = meshes[label + side]["primitives"]
            uv = list(vectors(part["attributes"]["TEXCOORD_0"], 2))
            for axis in zip(*uv):
                assert min(axis) == pytest.approx(.5 - radius, abs=.002)
                assert max(axis) == pytest.approx(.5 + radius, abs=.002)


@pytest.mark.parametrize("agent,knit,binding,cord,necklace", [
    ("rook", "Crew neck", "Ribbing binding", "Ribbing cord", "Chain"),
    ("null", "Neck knit", "Neck binding", "Neck seam", "Stud necklace"),
])
def test_knit_reaches_waist_and_necklace_extends_behind_neck(agent, knit, binding, cord, necklace):
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics" / f"{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}

    def bounds(name):
        node = nodes[name]
        assert node["skin"] == nodes[agent.title() + "Body"]["skin"]
        surface, = doc["meshes"][node["mesh"]]["primitives"]
        return doc["accessors"][surface["attributes"]["POSITION"]]

    shirt = bounds(knit)
    assert shirt["min"][1] < .82
    assert shirt["max"][1] > (1.31 if agent == "rook" else 1.28)
    for trim in (binding, cord, "Ribbing stitch"):
        assert bounds(trim)["min"][1] > (1.23 if agent == "rook" else 1.22)
    assert sum(n.startswith("Ribbing stitch") for n in nodes) == 1
    assert sum(n.startswith(necklace + " link") for n in nodes) == 1
    for name in (necklace, necklace + " link"):
        chain = bounds(name)
        assert chain["min"][2] < -.04 and chain["max"][2] > .1


@pytest.mark.parametrize("agent,low,high", [
    ("null", .003, .006), ("oracle", .006, .011), ("rook", .004, .008)])
def test_sleeve_reach_is_local_and_keeps_hardware_rigid(agent, low, high):
    meshes, vectors = facial_meshes(agent)
    sides = []
    for name, mesh in meshes.items():
        if agent == "rook" and name.split(".")[0] == "Jacket saddle":
            continue  # Separately measured below.
        for i, shape in enumerate(mesh.get("extras", {}).get("targetNames", [])):
            if not shape.startswith("Reach"):
                continue
            assert name.split(".")[0] == "Jacket"
            surface, = mesh["primitives"]
            positions = vectors(surface["attributes"]["POSITION"], 3)
            changes = vectors(surface["targets"][i]["POSITION"], 3)
            sizes = []
            for (x, y, _), (dx, dy, dz) in zip(positions, changes, strict=True):
                length = (dx*dx + dy*dy + dz*dz)**.5
                if length > .00001:
                    assert 1.13 < y < 1.33
                    assert shape == ("ReachL" if x > 0 else "ReachR")
                    sizes.append(length)
            assert low < max(sizes) < high
            sides.append(shape)
    assert sorted(sides) == ["ReachL", "ReachR"]


def test_rook_resting_leather_has_a_turned_fold_without_deep_puckers():
    meshes, vectors = facial_meshes("rook")
    for suffix in ("", ".001"):
        surface, = meshes["Jacket saddle" + suffix]["primitives"]
        attrs = surface["attributes"]
        # Front of each shoulder, between collar and outer piping. The upper
        # return catches light from above, without rolling under like a tube.
        slopes = [ny for (x, y, z), (_, ny, nz) in zip(
            vectors(attrs["POSITION"], 3), vectors(attrs["NORMAL"], 3), strict=True
        ) if .13 < abs(x) < .197 and 1.28 < y < 1.37 and z > .105 and nz > .1]
        assert len(slopes) > 350
        assert .11 < sum(n > .7 for n in slopes) / len(slopes) < .29
        assert sum(n < -.3 for n in slopes) / len(slopes) < .035


def test_rook_shoulder_folds_stay_inside_the_front_panels():
    meshes, vectors = facial_meshes("rook")
    sides = set()
    for name, mesh in meshes.items():
        if name.split(".")[0] != "Jacket saddle":
            continue
        surface, = mesh["primitives"]
        xyz = surface["attributes"]["POSITION"]
        side = "L" if next(vectors(xyz, 3))[0] > 0 else "R"
        sides.add(side)
        index = mesh["extras"]["targetNames"].index("Reach"+side)
        delta = surface["targets"][index]["POSITION"]
        moved = []
        for (x, y, z), (dx, dy, dz) in zip(vectors(xyz, 3), vectors(delta, 3)):
            if abs(dy)+abs(dz) < .00001:
                continue
            assert .10 < abs(x) < .22 and z > .06
            assert abs(dx) < .00001
            # The panel curves up over the shoulder. Measure full relief
            # along the fold, including its vertical component.
            moved.append((dy*dy+dz*dz)**.5 * (-1 if dz < 0 else 1))
        assert -.009 < min(moved) < -.002 and .005 < max(moved) < .012
    assert sides == {"L", "R"}


def test_rook_rear_welts_curve_into_the_armholes():
    meshes, vectors = facial_meshes("rook")
    for suffix in ("", ".001"):
        def edge(label):
            surface, = meshes[label + suffix]["primitives"]
            points = list(vectors(surface["attributes"]["POSITION"], 3))
            assert all(z < -.09 for _, _, z in points)
            return [min(y for x, y, _ in points if abs(abs(x)-radius) < .003)
                    for radius in (.12, .14, .16, .18, .20)]

        welt = edge("Rear welt")
        # A steep return below the collar flattens near the outer piping.
        assert .013 < welt[0]-welt[1] < .022
        assert .002 < welt[-2]-welt[-1] < .007
        for stitch, rim in zip(edge("Rear stitch"), welt, strict=True):
            assert .002 < stitch-rim < .006


def test_rook_backswing_folds_stop_above_the_elbow_and_under_the_saddle():
    meshes, vectors = facial_meshes("rook")
    for suffix in ("", ".001"):
        sleeve = meshes["Jacket"+suffix]
        surface, = sleeve["primitives"]
        xyz = surface["attributes"]["POSITION"]
        sign = 1 if next(vectors(xyz, 3))[0] > 0 else -1
        key = "BackswingL" if sign > 0 else "BackswingR"
        delta = surface["targets"][sleeve["extras"]["targetNames"].index(key)]["POSITION"]
        relief = []
        for (x, y, _), change in zip(vectors(xyz, 3), vectors(delta, 3), strict=True):
            if math.hypot(*change) > .00001:
                assert 1.18 < y < 1.31 and sign*x > .18
                relief.append(math.hypot(*change))
        assert .003 < max(relief) < .005

        def crown(name, lateral, depth):
            part, = meshes[name+suffix]["primitives"]
            return max(y for x, y, z in vectors(part["attributes"]["POSITION"], 3)
                       if abs(sign*x-lateral) < .006 and abs(z-depth) < .009)

        # A patch of the sleeve cap used to emerge beside the epaulette.
        for lateral in (.24, .25, .26):
            for depth in (0, .03, .06):
                clearance = crown("Jacket saddle", lateral, depth) - crown("Jacket sleeve cap", lateral, depth)
                assert .003 < clearance < .04, (suffix, lateral, depth, clearance)


def test_rook_backswing_gathers_the_back_and_releases_the_front():
    meshes, vectors = facial_meshes("rook")
    for suffix in ("", ".001"):
        mesh = meshes["Jacket saddle"+suffix]
        surface, = mesh["primitives"]
        xyz = surface["attributes"]["POSITION"]
        side = "L" if next(vectors(xyz, 3))[0] > 0 else "R"
        names = mesh["extras"]["targetNames"]
        front, back = [surface["targets"][names.index(key+side)]["POSITION"]
                       for key in ("Reach", "Backswing")]
        rear, released = [], []
        for (x, _, z), reach, reverse in zip(
                vectors(xyz, 3), vectors(front, 3), vectors(back, 3), strict=True):
            distance = sum(d*d for d in reverse)**.5
            if distance < .00001:
                continue
            assert .11 < abs(x) < .22
            if z > .06:
                assert reverse == pytest.approx(tuple(-.49*d for d in reach), abs=1e-6)
                released.append(distance)
            else:
                assert z < 0 and max(map(abs, reach)) < .00001
                rear.append(distance)
        assert .006 < max(rear) < .009
        assert .002 < max(released) < .005


def test_longshot_rear_yoke_stays_outside_the_hip_panels():
    meshes, vectors = facial_meshes("longshot")

    def points(name):
        primitive, = meshes[name]["primitives"]
        return list(vectors(primitive["attributes"]["POSITION"], 3))

    # Measure the rear surface at the waistband and up the lumbar curve.
    # A straight strap previously crossed through the shell near 0.94 m.
    for suffix in ("", ".001"):
        jacket = points("Jacket" + suffix)
        yoke = points("Yoke" + suffix)
        binding = points("Rear binding" + suffix)
        # The lower edge rises over the hips and at the centre back.
        # Both strap ends round off before reaching that edge.
        def hem(lateral):
            return min(y for x,y,z in jacket if abs(abs(x)-lateral) < .009 and z < 0)

        assert .009 < hem(0) - hem(.085) < .017
        assert .021 < hem(.19) - hem(.085) < .033
        assert .009 < max(y for _,y,_ in binding) - min(y for _,y,_ in binding) < .014
        assert all(.86 < y < .88 and z < -.075 for x,y,z in binding)
        for height in (.88, .90, .94, .98, 1.02):
            for lateral in (.06, .085, .11):
                def back(vertices):
                    return min(z for x,y,z in vertices if abs(abs(x)-lateral) < .012
                               and abs(y-height) < .008)

                gap = back(jacket) - back(yoke)
                assert .002 < gap < .018, (suffix, height, lateral, gap)


def test_rook_sleeve_crowns_stay_under_the_padded_shoulders():
    meshes, vectors = facial_meshes("rook")

    def points(name):
        surface, = meshes[name]["primitives"]
        return list(vectors(surface["attributes"]["POSITION"], 3))

    # Compare the outer envelopes across the armhole in the bind pose.
    # The old sleeve protruded up to 26 mm through the green leather.
    for suffix in ("", ".001"):
        sleeve = points("Jacket" + suffix)
        saddle = points("Jacket saddle" + suffix)
        for height in (1.315, 1.325, 1.335, 1.345):
            for depth in (-.012, .017, .046):
                def extent(vertices):
                    return max(abs(x) for x, y, z in vertices
                               if abs(y-height) < .004 and abs(z-depth) < .01)

                gap = extent(saddle) - extent(sleeve)
                assert .012 < gap < .05, (suffix, height, depth, gap)


def test_rook_topstitch_follows_both_leather_surfaces():
    meshes, vectors = facial_meshes("rook")

    def points(name):
        primitive, = meshes[name]["primitives"]
        return list(vectors(primitive["attributes"]["POSITION"], 3))

    # Each ring of the 0.8 mm thread is centred at a vertex of the
    # finished panel. Check both shoulders, including the grazing view.
    for suffix in ("", ".001"):
        panel = points("Jacket saddle" + suffix)
        seam = points("Yoke topstitch" + suffix)
        assert len(seam) >= 80*8
        edge = [(x,y,z) for x,y,z in panel if abs(x) > .23]
        for x, y, z in seam:
            assert any(abs(px-x) < .0009 and abs(py-y) < .0009 and abs(pz-z) < .0009
                       for px, py, pz in edge), (x,y,z)


def test_rook_lapels_open_above_the_chest_and_clear_the_jaw():
    meshes, vectors = facial_meshes("rook")
    for suffix in ("", ".001"):
        def coords(label):
            surface, = meshes[label + suffix]["primitives"]
            return list(vectors(surface["attributes"]["POSITION"], 3))

        rail = coords("Storm zip tape")
        # Compare the lower fastening to the splayed ends, independently
        # on each side so a straight or one-sided closure is caught.
        chest = max(abs(x) for x, y, z in rail if 1.17 < y < 1.19)
        end = max(abs(x) for x, y, z in rail if y > 1.35)
        assert .088 < chest < .098
        assert .023 < end - chest < .035
        assert 1.435 < max(y for _, y, _ in coords("Storm collar")) < 1.46
        # The turnback spreads out over each clavicle below the high nape.
        fold = [(abs(x), y) for x, y, z in coords("Storm collar") if .04 < z < .12]
        assert .128 < max(x for x, _ in fold) < .135
        assert 1.395 < max(y for _, y in fold) < 1.414


def test_rook_wraps_have_two_dimensional_uv_and_skinned_trim():
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics/rook_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    # Keep both sleeve crowns below the leather tab in the bind pose.
    # The single combined seam mesh must also reach the top of the tabs.
    def peak(label):
        primitive, = doc["meshes"][nodes[label]["mesh"]]["primitives"]
        return doc["accessors"][primitive["attributes"]["POSITION"]]["max"][1]

    for suffix in ("", ".001"):
        tab = peak("Jacket epaulette" + suffix)
        assert .018 < tab - peak("Jacket sleeve cap" + suffix) < .035
        assert abs(peak("Shoulder stitch") - tab) < .002
    for trim, count in (("Storm collar binding", 2), ("Collar seam", 2),
                        ("Storm padding", 2), ("Inner braid", 2), ("Inner return", 2),
                        ("Storm zip tape", 2), ("Zip tooth", 1),
                        ("Boot guard", 2), ("Boot binding", 4), ("Spat braid", 4),
                        ("Stud", 1), ("Collar stitch", 1), ("Lapel stitch", 6),
                        ("Storm gusset", 2), ("Storm back", 2), ("Facing cap", 2)):
        pieces = [node for name, node in nodes.items() if name.startswith(trim)]
        assert len(pieces) == count, trim
        assert all(node["skin"] == nodes["RookBody"]["skin"] for node in pieces)
    # The combined teeth must reach the top of the taller facing.
    assert abs(peak("Zip tooth") - max(peak("Storm zip tape"+s) for s in ("", ".001"))) < .004
    # A second row from the old body panel used to project past the lapels.
    surface, = doc["meshes"][nodes["Zip tooth"]["mesh"]]["primitives"]
    teeth = doc["accessors"][surface["attributes"]["POSITION"]]
    for side, bound, suffix in [(-1, "min", ""), (1, "max", ".001")]:
        tape, = doc["meshes"][nodes["Storm zip tape"+suffix]["mesh"]]["primitives"]
        edge = doc["accessors"][tape["attributes"]["POSITION"]][bound][0]
        assert 0 < side*(edge - teeth[bound][0]) < .006
    assert teeth["min"][1] < .84
    for suffix in ("", ".001"):
        assert abs(peak("Storm padding"+suffix) - peak("Inner braid"+suffix)) < .003
    assert not {"BuckleR", "BuckleL"} & nodes.keys()
    sides = set()
    for guard in (n for name, n in nodes.items() if name.startswith("Boot guard")):
        attrs = doc["meshes"][guard["mesh"]]["primitives"][0]["attributes"]
        assert {"COLOR_0", "TEXCOORD_0", "WEIGHTS_0", "JOINTS_0"} <= attrs.keys()
        box = doc["accessors"][attrs["POSITION"]]
        assert .12 < box["min"][1] < .16 and .24 < box["max"][1] < .28
        assert box["max"][0] < -.13 or box["min"][0] > .13
        sides.add(box["min"][0] > 0)
    assert sides == {False, True}
    # Keep the inside edge of the saddle outside the throat opening.
    for node in nodes.values():
        if node["name"].split(".")[0] == "Storm collar":
            surface, = doc["meshes"][node["mesh"]]["primitives"]
            box = doc["accessors"][surface["attributes"]["POSITION"]]
            assert box["min"][1] < 1.18  # extend to the zip, below the shirt neckline
    for label in ("Jacket saddle", "Jacket lining"):
        pair = [n for name, n in nodes.items() if name.split(".")[0] == label]
        assert len(pair) == 2
        for node in pair:
            surface, = doc["meshes"][node["mesh"]]["primitives"]
            box = doc["accessors"][surface["attributes"]["POSITION"]]
            assert box["max"][0] < -.085 or box["min"][0] > .085
    for label in ("Jacket", "Jacket cuff", "Jacket saddle", "Jacket epaulette",
                  "Jacket lining", "Storm collar", "Storm collar binding", "Storm gusset",
                  "Storm padding", "Storm padding.001", "Chain link", "Undercut fade"):
        node = nodes[label]
        assert node["skin"] == nodes["RookBody"]["skin"]
        attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        assert {"TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"} <= attrs.keys()
        if label == "Chain link":
            continue
        uv = doc["accessors"][attrs["TEXCOORD_0"]]
        view = doc["bufferViews"][uv["bufferView"]]
        assert uv["componentType"] == 5126
        start = 28 + length + view.get("byteOffset", 0) + uv.get("byteOffset", 0)
        coords = [struct.unpack_from("<ff", raw, start + i * view.get("byteStride", 8))
                  for i in range(uv["count"])]
        # Panel rows and columns retain their own coordinates through each bend.
        u, v = (set(axis) for axis in zip(*coords))
        assert min(len(u), len(v)) >= 10
        assert len(u) * len(v) == len(set(coords)), label


def studio_geometry(agent):
    raw = (GODOT_COMBAT_PROJECT_DIR / f"cinematics/{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20 + length])

    def vectors(index, size=4):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        vector = struct.Struct(f"<{size}" + {5121: "B", 5123: "H", 5126: "f"}[accessor["componentType"]])
        for i in range(accessor["count"]):
            yield vector.unpack_from(raw, start + i * view.get("byteStride", vector.size))

    return doc, vectors


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_trouser_wrap_and_field_pocket(agent):
    doc, vectors = studio_geometry(agent)
    nodes = {n["name"]: n for n in doc["nodes"] if "mesh" in n}

    def attributes(node):
        return doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]

    attrs = attributes(nodes["Trousers"])
    # Godot reads one minus the Blender V coordinate. The wear gradient
    # must stay centred on the knee, even on the inside of a bent leg.
    rings = {-1: [], 1: []}
    for (x, y, _), (u, v) in zip(vectors(attrs["POSITION"], 3),
                                  vectors(attrs["TEXCOORD_0"], 2), strict=True):
        assert abs(v + y - 1) < 1e-5
        if abs(y - .58) < .035:
            rings[-1 if x < 0 else 1].append(u)
    for ring in rings.values():
        assert .48 < max(ring) - min(ring) < .62

    for label, count in (("Field pocket", 1), ("Pocket flap", 1), ("Field welt", 6),
                         ("Pocket tab", 1), ("Pocket tack", 2)):
        pieces = [n for name, n in nodes.items() if name.split(".")[0] == label]
        assert len(pieces) == count
        for node in pieces:
            attrs = attributes(node)
            bones = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            assert {bones[j[0]] for j in vectors(attrs["JOINTS_0"])} == {"ThighR"}
            assert all(w[0] > .999 for w in vectors(attrs["WEIGHTS_0"]))


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_seat_blends_into_each_thigh_below_the_hip(agent):
    doc, vectors = studio_geometry(agent)
    node = next(n for n in doc["nodes"] if n["name"] == "Trousers")
    attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
    names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
    samples = {"L": [], "R": []}
    for (x, y, z), joints, weights in zip(vectors(attrs["POSITION"], 3),
            vectors(attrs["JOINTS_0"]), vectors(attrs["WEIGHTS_0"]), strict=True):
        if not (.045 < abs(x) < .135 and .67 < y < .72 and z < -.055):
            continue
        side = "L" if x > 0 else "R"
        used = {names[j]: w for j, w in zip(joints, weights) if w > .001}
        assert set(used) == {"Pelvis", "Thigh"+side}
        assert sum(used.values()) == pytest.approx(1., abs=.001)
        samples[side].append(used["Thigh"+side])
    for values in samples.values():
        assert len(values) >= 15
        assert .7 < sum(values)/len(values) < .9


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_cover_fold_moves_coat_and_trim_without_dragging_sleeves(agent):
    doc, _ = studio_geometry(agent)
    shell = "Jacket" if agent == "longshot" else "Jacket wrap"
    edge = "Armhole binding" if agent == "longshot" else "Hem"
    folded = []
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        mesh = doc["meshes"][node["mesh"]]
        names = mesh.get("extras", {}).get("targetNames", [])
        if "CoverFold" not in names:
            continue
        label = node["name"].split(".")[0]
        folded.append(label)
        assert label not in ("Trousers", "Gloves", "Undersuit")
        if agent != "longshot":
            assert label != "Jacket"
        surface = mesh["primitives"][0]
        change = surface["targets"][names.index("CoverFold")]["POSITION"]
        delta = doc["accessors"][change]
        assert delta["min"][1] >= 0 and delta["max"][1] <= .117
        if label in (shell, edge):
            assert delta["max"][1] > .07
            assert delta["min"][2] < .001
            assert delta["max"][2] > .01
    assert folded.count(shell) == folded.count(edge) == 2
    if agent != "longshot":
        assert "Zip tooth" in folded
    if agent == "rook":
        assert folded.count("Storm zip tape") == 2
    if agent == "oracle":
        for part in ("Rain pocket", "Rain flap pocket", "Rain pocket lip", "Stud rain pocket"):
            assert folded.count(part) == 2
        assert folded.count("Rain pocket seam") == 8
        assert folded.count("Waist tab") == 2
        assert folded.count("Tab seam") == 4
    if agent == "null":
        assert "Jacket quilting" in folded
        for label in ("Pocket facing", "Pocket slider", "Pocket pull", "Pocket tab stitch"):
            assert folded.count(label) == 2, label
        assert folded.count("Pocket welt") == folded.count("Pocket topstitch") == 4


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_front_welts_bend_with_hip_and_darts_clear_knee(agent):
    doc, vectors = studio_geometry(agent)
    for label, count in (("Slant welt", 2), ("Flex dart", 2), ("Welt stitching", 8),
                         ("Pocket binding", 4), ("Welt tack", 4)):
        pieces = [n for n in doc["nodes"] if n["name"].split(".")[0] == label]
        assert len(pieces) == count
        sides = []
        for node in pieces:
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
            points = list(vectors(attrs["POSITION"], 3))
            side = "L" if points[0][0] > 0 else "R"
            sides.append(side)
            used = {names[j] for joints, weights in zip(vectors(attrs["JOINTS_0"]),
                    vectors(attrs["WEIGHTS_0"]), strict=True)
                    for j, w in zip(joints, weights) if w > .001}
            assert used <= {"Pelvis", "Thigh"+side}
            if label == "Slant welt":
                assert used == {"Pelvis", "Thigh"+side}
            if label == "Flex dart":
                assert used == {"Thigh"+side}
                assert min(y for x, y, z in points) > .54
        assert sides.count("L") == sides.count("R")


@pytest.mark.parametrize("agent,front", [
    ("longshot", "Boot tongue"), ("rook", "Boot guard"),
    ("null", "Boot gaiter"), ("oracle", "Shin plate"),
])
def test_leg_panels_follow_their_own_limb(agent, front):
    doc, vectors = studio_geometry(agent)
    for label, bone in [(front, "Shin"), ("Thigh inset", "Thigh")]:
        panels = [node for node in doc["nodes"] if node["name"].startswith(label)]
        assert len(panels) == 2
        sides = set()
        for node in panels:
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            points = list(vectors(attrs["POSITION"], 3))
            side = "L" if points[0][0] > 0 else "R"
            sides.add(side)
            assert {names[j[0]] for j in vectors(attrs["JOINTS_0"])} == {bone + side}
            assert max(y for _, y, _ in points) - min(y for _, y, _ in points) > .10
            assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
        assert sides == {"L", "R"}


@pytest.mark.parametrize("agent,height", [
    ("longshot", .122), ("rook", .149), ("oracle", .184), ("null", .169),
])
def test_knee_shells_have_matching_fronts(agent, height):
    doc, vectors = studio_geometry(agent)
    pads = [n for n in doc["nodes"] if n["name"].startswith("Knee reinforcement")]
    assert len(pads) == 2
    for pad in pads:
        attrs = doc["meshes"][pad["mesh"]]["primitives"][0]["attributes"]
        ys = [y for _, y, _ in vectors(attrs["POSITION"], 3)]
        assert max(ys) - min(ys) == pytest.approx(height, abs=.006)
        # The Blender solidify modifier exports the source grid first,
        # then its lining. Mirroring must preserve the front winding.
        normals = list(vectors(attrs["NORMAL"], 3))
        outer = normals[:len(normals)//2]
        assert sum(z for _, _, z in outer) > .52 * len(outer)


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_vamp_follows_foot_and_clears_ground(agent):
    doc, vectors = studio_geometry(agent)
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    for label in ("Boot cap", "Vamp welt"):
        bounds = []
        for side in "LR":
            node = nodes[label + side]
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            assert {names[j[0]] for j in vectors(attrs["JOINTS_0"])} == {"Foot"+side}
            assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
            points = list(vectors(attrs["POSITION"], 3))
            assert min(y for _, y, _ in points) > .012
            assert max(y for _, y, _ in points) < .081
            assert max(z for _, _, z in points) > .14
            bounds.append((min(abs(x) for x, _, _ in points), max(abs(x) for x, _, _ in points)))
        assert bounds[0] == pytest.approx(bounds[1], abs=.0001)


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_boot_tread_contact_and_grain(agent):
    doc, vectors = studio_geometry(agent)
    for side in "LR":
        node = next(n for n in doc["nodes"] if n["name"] == "Sole tread"+side)
        attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
        points = list(vectors(attrs["POSITION"], 3))
        assert min(y for _, y, _ in points) == pytest.approx(.00076, abs=.0001)
        assert {names[js[0]] for js in vectors(attrs["JOINTS_0"])} == {"Foot"+side}
        contacts = [(z, v) for (_, y, z), (_, v) in zip(points, vectors(attrs["TEXCOORD_0"], 2), strict=True)
                    if y < .001]
        assert len(contacts) >= 72
        assert max(v for _, v in contacts)-min(v for _, v in contacts) > .21


@pytest.mark.parametrize("agent,back,front", [
    ("longshot", .231, .238), ("rook", .295, .272),
    ("oracle", .252, .281), ("null", .316, .280),
])
def test_shaft_profile_and_quarter_follow_the_shin(agent, back, front):
    doc, vectors = studio_geometry(agent)
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    for side in "LR":
        for label in ("Boot shaft", "Boot belt", "Boot rim", "Quarter stitch"):
            node = nodes[label+side]
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            assert {"TEXCOORD_0", "COLOR_0"} <= attrs.keys()
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            assert {names[j[0]] for j in vectors(attrs["JOINTS_0"])} == {"Shin"+side}
            points = list(vectors(attrs["POSITION"], 3))
            assert min(y for x,y,z in points) > .11
            if label == "Boot shaft":
                # Sample the sagittal section along the sloping shin.
                centre = [(y,z) for x,y,z in points
                          if abs(abs(x)-(.219-.168*(y-.11776))) < .004]
                assert max(y for y,z in centre if z < -.06) == pytest.approx(back, abs=.004)
                assert max(y for y,z in centre if z > .065) == pytest.approx(front, abs=.004)
                uv = list(vectors(attrs["TEXCOORD_0"], 2))
                assert max(u for u,v in uv)-min(u for u,v in uv) > .39
        for label in ("Boot counter", "Boot heel welt", "Boot sole welt"):
            node = nodes[label+side]
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            assert {names[j[0]] for j in vectors(attrs["JOINTS_0"])} == {"Foot"+side}
            assert all(.012 < y < .08 for x,y,z in vectors(attrs["POSITION"], 3))


@pytest.mark.parametrize("agent", ["rook", "oracle", "null", "longshot"])
def test_sleeve_roots_blend_into_the_correct_arm(agent):
    doc, vectors = studio_geometry(agent)
    for label in (agent.title()+"Body", "Undersuit", "Trousers"):
        node = next(n for n in doc["nodes"] if n["name"] == label)
        attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
        hip = set()
        for (x, y, _), js, ws in zip(vectors(attrs["POSITION"], 3),
                                      vectors(attrs["JOINTS_0"]),
                                      vectors(attrs["WEIGHTS_0"]), strict=True):
            if .16 < abs(x) < .20 and .83 < y < .87:
                hip.update(names[j] for j, w in zip(js, ws) if w > .01)
        assert hip and hip <= {"Pelvis", "Spine"}, (label, hip)
    trim = {"rook": ("Jacket sleeve cap", "Jacket epaulette", "Jacket lining", "Jacket bracer"),
            "oracle": ("Rain flap", "Patch", "Sleeve reinforcement"),
            "null": ("Shoulder shell", "Shoulder inset", "Shoulder crest", "Chevron fillet",
                     "Collar guard", "Sleeve reinforcement", "Shoulder return")}
    mounts = {}
    panels = (("Gloves binding", "Wrist band", "Wrist stitch") if agent == "longshot"
              else ("Jacket", "Jacket cuff", "Jacket saddle", *trim[agent]))
    for panel in panels:
        sides = []
        for node in doc["nodes"]:
            if node["name"].split(".")[0] != panel:
                continue
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            joints = vectors(attrs["JOINTS_0"])
            weights = vectors(attrs["WEIGHTS_0"])
            bindings = {tuple((names[j], round(w, 4)) for j, w in zip(js, ws) if w > .01)
                        for js, ws in zip(joints, weights, strict=True)}
            influences = {joint for binding in bindings for joint, _ in binding}
            if panel in ("Shoulder crest", "Collar guard", "Chevron fillet"):
                assert doc["accessors"][attrs["POSITION"]]["min"][0] > 0
            if panel == "Shoulder return":
                # The seam turns in under the crown of the rigid plate.
                assert len(bindings) > 1
                points = list(vectors(attrs["POSITION"], 3))
                crown = [abs(x) for x, _, z in points if abs(z-.02) < .01]
                assert crown and max(crown) < .26
            elif panel.startswith("Shoulder") or panel == "Chevron fillet":
                assert len(bindings) == 1
                key = frozenset(influences)
                assert mounts.setdefault(key, bindings) == bindings
            sides.append(influences)
        if panel == "Shoulder crest":
            assert sides == [{"Chest", "ArmL"}]
            continue
        if panel == "Chevron fillet":
            assert sides == [{"Chest", "ArmL"}]*4
            continue
        if panel == "Collar guard":
            assert sides == [{"Chest"}]*3
            continue
        assert len(sides) == 2
        if panel == "Jacket lining":
            assert sides == [{"Chest"}, {"Chest"}]
        elif panel == "Jacket cuff" or agent == "longshot":
            assert {"ForearmL"} in sides and {"ForearmR"} in sides
        elif panel in ("Sleeve reinforcement", "Jacket bracer"):
            for side in ("L", "R"):
                assert {"Arm"+side, "Forearm"+side} in sides
        elif panel == "Jacket":
            for side in ("L", "R"):
                assert {"Chest", "Arm"+side, "Forearm"+side} in sides
        else:
            assert {"Chest", "ArmL"} in sides and {"Chest", "ArmR"} in sides


def test_oracle_snaps_track_the_flap_through_cover():
    from math import dist

    doc, vectors = studio_geometry("oracle")

    def poses(label):
        for node in doc["nodes"]:
            if node["name"].split(".")[0] != label:
                continue
            mesh = doc["meshes"][node["mesh"]]
            surface, = mesh["primitives"]
            index = mesh["extras"]["targetNames"].index("CoverFold")
            points = list(vectors(surface["attributes"]["POSITION"], 3))
            offsets = list(vectors(surface["targets"][index]["POSITION"], 3))
            yield [[(x+t*dx, y+t*dy, z+t*dz)
                    for (x,y,z),(dx,dy,dz) in zip(points, offsets, strict=True)]
                   for t in (0, .5, 1)]

    snaps = list(poses("Stud rain pocket"))
    flaps = list(poses("Rain flap pocket"))
    assert len(snaps) == len(flaps) == 2
    for snap in snaps:
        flap, = [f for f in flaps if f[0][0][0]*snap[0][0][0] > 0]
        centres = [tuple((min(a)+max(a))/2 for a in zip(*frame)) for frame in snap]
        assert centres[-1][1] - centres[0][1] > .01
        for centre, panel in zip(centres, flap, strict=True):
            assert min(dist(centre,p) for p in panel) < .005


@pytest.mark.parametrize("model", ["wraith", "robot01", "robot02", "robot03", "robot04", "robot05", "robot06", "robot07", "robot08", "robot09", "robot10", "robot11", "robot12", "robot13", "robot14", "robot15", "robot16", "robot17", "robot18", "robot19"])
def test_wraith_helmet_clears_chassis_rails_during_dialogue(model):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "--script", "res://tests/studio_collar.gd", "--", model],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log, log
    assert "COLLAR_CLEARANCE_MM" in log and "BACKDROP_MARGIN_MM" in log, log


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
def test_wraith_shoulder_keeps_ochre_when_raised(tmp_path):
    from PIL import Image

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    sheet = tmp_path / "lift.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--audio-driver", "Dummy",
         "--quit-after", "80", "--resolution", "1920x1080", "--fixed-fps", "24",
         "--script", "res://tests/studio_listen.gd", "--", sheet.as_posix()],
        capture_output=True, text=True, timeout=90,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    with Image.open(sheet) as image:
        # Second pose, 25/24 seconds. The key used to wash out the lower rim.
        guard = list(image.crop((852, 145, 913, 211)).convert("RGB").getdata())
        assert sum(r > 240 and g > 210 for r, g, b in guard) < 100
        assert sum(r > 110 and r > 1.3*g and g > 1.5*b for r, g, b in guard) > 800


def test_radio_edit_holds_opposing_eyelines_across_each_cut():
    from tools.cut_studio_dialogue import TAKES

    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    takes = [(name.lower().split("-")[0], start, stop) for name, start, stop in TAKES]
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "--script", "res://tests/studio_eyelines.gd", "--",
         *(f"{name}:{start}:{stop}" for name, start, stop in takes)],
        capture_output=True, text=True, timeout=40,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SCRIPT ERROR" not in log, log
    angles = {}
    for line in log.splitlines():
        if line.startswith("EYELINE "):
            _, actor, frame, angle = line.split()
            angles[actor, int(frame)] = float(angle)
    outgoing = None
    for actor, start, stop in takes:
        track = [angles[actor, i] for i in range(start, stop)]
        assert all(math.isfinite(a) for a in track)
        assert max(abs(b-a) for a, b in zip(track, track[1:])) < 5, actor
        # Hold opposite sides of the lens for five frames on either
        # side of a cut. A glance straight into camera is ambiguous.
        if outgoing:
            incoming = track[:5]
            assert min(map(abs, outgoing + incoming)) > 6, (actor, outgoing, incoming)
            assert all(a*b < 0 for a in outgoing for b in incoming), (actor, outgoing, incoming)
        outgoing = track[-5:]


@pytest.mark.parametrize("model", ["wraith", "robot01", "robot02", "robot03", "robot04", "robot05", "robot06", "robot07", "robot08", "robot09", "robot10", "robot11", "robot12", "robot13", "robot14", "robot15", "robot16", "robot17", "robot18", "robot19"])
def test_wraith_listening_gesture(model):
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "--script", "res://tests/studio_listen.gd", "--", f"--model={model}"],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "ERROR:" not in log and "LISTEN_MM " in log, log
    assert "REPLY_TIMING " in log, log


@pytest.mark.parametrize("model,emitter,plate", [
    ("robot02", "Optic bridge", "Forehead shutter"),
    ("robot03", "Optic blade", "Respirator"),
    ("robot04", "Optic arc", "Sun crest"),
    ("robot05", "Optic iris", "Steel brow"),
    ("robot06", "Optic amber", "Amber rib"),
    ("robot07", "Optic rose", "Long beak"),
    ("robot08", "Optic ice", "Slate keel"),
    ("robot09", "Optic green", "Lime carapace"),
    ("robot10", "Optic ember", "Rampart wedge"),
    ("robot11", "Optic aqua", "Orange spar"),
    ("robot12", "Optic fuchsia", "Lilac shell"),
    ("robot13", "Optic horizon", "Teal hood"),
    ("robot14", "Optic orchid", "Gilt casque"),
    ("robot15", "Optic iris", "Ceramic mask"),
    ("robot16", "Optic topaz", "Ochre arch"),
    ("robot17", "Optic violet", "Orchid crown"),
    ("robot18", "Optic polar", "Polar crest"),
    ("robot19", "Optic acid", "Jade scale"),
])
def test_recruit_helmet_fittings(model, emitter, plate):
    doc, vectors = studio_geometry(model)
    nodes = doc["nodes"]
    helmet = next(n for n in nodes if n["name"] == "Helmet")
    pieces = [nodes[i] for i in helmet["children"]]
    for prefix, count in [(emitter, 4 if model == "robot09" else 2), (plate, 2), ("Acoustic port", 38)]:
        assert sum(p["name"].startswith(prefix) for p in pieces) == count
    for part in pieces:
        if part["name"].startswith(emitter):
            surface, = doc["meshes"][part["mesh"]]["primitives"]
            assert doc["materials"][surface["material"]]["name"] == "Lens"
            coords = list(vectors(surface["attributes"]["TEXCOORD_0"], 2))
            assert max(y for _, y in coords) - min(y for _, y in coords) > .95


def test_robot01_optics_and_chin_are_on_separate_pivots():
    doc, vectors = studio_geometry("robot01")
    nodes = doc["nodes"]

    def plates(parent, prefix):
        pivot = next(node for node in nodes if node["name"] == parent)
        return [nodes[i] for i in pivot["children"] if nodes[i]["name"].startswith(prefix)]

    assert len(plates("Helmet", "Amber crown rail")) == 2
    assert len(plates("Mandible", "Amber chin")) == 1
    assert len(plates("Mandible", "Grille tooth")) == 8
    eyes = plates("Helmet", "Optic")
    assert len(eyes) == 2
    for eye in eyes:
        surface, = doc["meshes"][eye["mesh"]]["primitives"]
        assert doc["materials"][surface["material"]]["name"] == "Lens"
        coords = list(vectors(surface["attributes"]["TEXCOORD_0"], 2))
        assert len(set(coords)) >= 32
        for axis in zip(*coords):
            assert min(axis) < .04 and max(axis) > .96


@pytest.mark.parametrize("model", ["wraith", "robot01", "robot02", "robot03", "robot04", "robot05", "robot06", "robot07", "robot08", "robot09", "robot10", "robot11", "robot12", "robot13", "robot14", "robot15", "robot16", "robot17", "robot18", "robot19"])
def test_wraith_shoulder_guards_move_with_their_own_arm(model):
    doc, vectors = studio_geometry(model)
    nodes = doc["nodes"]

    def attached(label, prefix):
        pivot = next(node for node in nodes if node["name"] == label)
        return [i for i in pivot["children"]
                if "mesh" in nodes[i] and nodes[i]["name"].startswith(prefix)]

    armour = {"robot06": ("Blast lip", "Impact frame"),
              "robot07": ("Amethyst dome", "Golden gorget"),
              "robot08": ("Outer flange", "Raised collar shield"),
              "robot09": ("Green scute", "Pectoral leaf"),
              "robot10": ("Red ramp", "Red mantle"),
              "robot11": ("Amber dome", "Orange sash"),
              "robot12": ("Iris plate", "Lilac yoke"),
              "robot13": ("Jade wing", "Teal breastplate"),
              "robot14": ("Split epaulet", "Gold sash"),
              "robot15": ("Sentinel arc", "Red crossbar"),
              "robot16": ("Foundry shell", "Amber cuirass"),
              "robot17": ("Royal arch", "Purple baldric"),
              "robot18": ("Arctic shell", "Polar breastplate"),
              "robot19": ("Chartreuse guard", "Green harness")}
    if model in armour:
        shoulder, breast = armour[model]
        assert len(attached("Chassis", breast)) == 2
        for side in "LR":
            assert len(attached("Arm"+side, shoulder)) == 1
    for part in ("Epaulette", "Shoulder guard", "Shoulder inset",
                 "Guard seal", "Guard hatch", "Guard sill", "Cap seal", "Cap facing", "Cap accent"):
        left, right = (attached("Arm"+side, part) for side in "LR")
        assert len(left) == len(right) == 1 and left != right
    for side in "LR":
        assert len(attached("Arm"+side, "Guard tally")) == 3
        assert len(attached("Arm"+side, "Cap fin")) == 4
        # The glTF cylinder rotates -90 degrees about Z. Check clearance
        # along the 45 degree chamfer rather than its front projection.
        for label in ("Axle", "Bearing"):
            index, = attached("Arm"+side, label)
            node = nodes[index]
            assert node["rotation"] == pytest.approx([0, 0, -2**-.5, 2**-.5])
            surface, = doc["meshes"][node["mesh"]]["primitives"]
            points = vectors(surface["attributes"]["POSITION"], 3)
            assert max(abs(y)-x for x, y, _ in points) < .129
    for part, count in (("Scapular frame", 2), ("Clavicle ridge", 2), ("Clavicle fin", 8),
                        ("Flank lamella", 6), ("Flank lip", 6), ("Thorax braid", 4)):
        assert len(attached("Chassis", part)) == count, part
    assert len(attached("Chassis", "Collar loom")) == 6
    assert len(attached("Chassis", "Neck spindle")) == 1
    assert len(attached("Pelvis", "Abdominal wrap")) == 4
    assert len(attached("Pelvis", "Abdominal shield")) == 8
    for side in "LR":
        wrist = next(n for n in nodes if n["name"] == "Forearm"+side)
        palm_index, = [i for i in wrist["children"] if nodes[i]["name"] == "Palm"+side]
        assert nodes[palm_index]["translation"] == pytest.approx([0, -.32, 0])
        for part, count in (("Cuff scale", 12), ("Cuff lip", 1), ("Cuff piping", 1),
                            ("Bracer recess", 1), ("Bracer flash", 2), ("Tendon mark", 3)):
            assert len(attached("Forearm"+side, part)) == count, (side, part)
        for i in range(3):
            assert len(attached("Arm"+side, f"Slide{i}{side}")) == 1
        for label, count in (("Gauntlet", 1), ("Hand shield", 1), ("Hand rib", 3),
                             ("Proximal finger", 4), ("Knuckle", 4),
                             ("Thumb base", 1), ("Thumb hinge", 1)):
            assert len(attached("Palm"+side, label)) == count, (side, label)
        assert len(attached("Thumb"+side, "Thumb cap")) == 1
        for i in range(4):
            root = next(n for n in nodes if n["name"] == f"Digit{i}{side}")
            assert len(attached(root["name"], "Curled digit")) == 1
            assert f"Tip{i}{side}" in [nodes[k]["name"] for k in root["children"]]
            assert len(attached(root["name"], "Digit inlay")) == 1
            assert len(attached(f"Tip{i}{side}", "Pad trim")) == 1
            assert len(attached(f"Tip{i}{side}", "Finger pad")) == 1
        for limb, shell in [("Arm", "Upper sleeve"), ("Forearm", "Vambrace")]:
            pivot = limb + side
            assert len(attached(pivot, shell)) == 1
            assert len(attached(pivot, "Sleeve vent")) == 3
            assert len(attached(pivot, "Joint hub")) == 3


def test_wraith_waist_wraps_around_the_pelvis():
    doc, vectors = studio_geometry("wraith")
    nodes = doc["nodes"]
    hips = next(node for node in nodes if node["name"] == "Pelvis")
    for label, count in (("Oblique scale", 8), ("Flank inlay", 8), ("Hip guard", 2),
                         ("Buckle face", 1), ("Buckle chevron", 1)):
        parts = [nodes[i] for i in hips["children"] if nodes[i]["name"].split(".")[0] == label]
        assert len(parts) == count, label
        for part in parts:
            primitive, = doc["meshes"][part["mesh"]]["primitives"]
            attrs = primitive["attributes"]
            assert "COLOR_0" in attrs
            points = list(vectors(attrs["POSITION"], 3))
            assert min(z for x, y, z in points) > 0
            if label == "Oblique scale":
                inner = [z for x, y, z in points if abs(x) < .085]
                outer = [z for x, y, z in points if abs(x) > .126]
                assert max(inner) - max(outer) > .035


def test_wraith_back_plates_follow_their_rigid_segments():
    doc, vectors = studio_geometry("wraith")
    nodes = doc["nodes"]
    groups = {
        "Chassis": {"Dorsal keel": 1, "Keel scale": 4, "Scapula shell": 2,
                    "Dorsal louvre": 10, "Scapula rim": 2},
        "Helmet": {"Occipital panel": 2, "Occipital stripe": 2, "Nape slot": 6},
        "Pelvis": {"Lumbar lamella": 8, "Lumbar edge": 8, "Sacral plate": 2},
    }
    for side in "LR":
        groups["Arm"+side] = {"Rear shoulder plate": 1, "Rear shoulder rib": 3,
                              "Rear sleeve": 1, "Rear tendon": 1}
        groups["Forearm"+side] = {"Rear sleeve": 1, "Rear tendon": 1}
    for pivot, panels in groups.items():
        parent = next(n for n in nodes if n["name"] == pivot)
        for label, count in panels.items():
            parts = [nodes[i] for i in parent["children"] if nodes[i]["name"].split(".")[0] == label]
            assert len(parts) == count, (pivot, label)
            for part in parts:
                surface, = doc["meshes"][part["mesh"]]["primitives"]
                attrs = surface["attributes"]
                depth = [z for x, y, z in vectors(attrs["POSITION"], 3)]
                assert min(depth) < -.05 and max(depth) <= .006
                assert "COLOR_0" in attrs


@pytest.mark.parametrize("side", ["L", "R"])
def test_wraith_leg_armour_tracks_joint_and_preserves_sole_height(side):
    doc, vectors = studio_geometry("wraith")
    nodes = doc["nodes"]
    panels = {"Leg wrap": 1, "Leg facet": 2, "Leg rail": 2, "Leg chevron": 4,
              "Inset rib": 2, "Leg seal": 1}
    for joint, counts in [("Thigh", panels), ("Shin", {**panels, "Patella guard": 1}),
                          ("Foot", {"Sole tooth": 4, "Toe guard": 2, "Tread": 1})]:
        parent = next(n for n in nodes if n["name"] == joint + side)
        for label, count in counts.items():
            parts = [nodes[i] for i in parent["children"] if nodes[i]["name"].split(".")[0] == label]
            assert len(parts) == count, (joint, side, label)
            for part in parts:
                surface, = doc["meshes"][part["mesh"]]["primitives"]
                attrs = surface["attributes"]
                assert "COLOR_0" in attrs
                points = list(vectors(attrs["POSITION"], 3))
                if label in ("Tread", "Sole tooth"):
                    assert min(y for x, y, z in points) == pytest.approx(-.064, abs=.0001)
                if label == "Leg facet":
                    assert min(z for x, y, z in points) > 0
                    assert min(y for x, y, z in points) >= -.317


def test_null_shoulder_tape_tracks_the_stitches():
    from math import dist

    doc, vectors = studio_geometry("null")
    for sign, arm in ((1, "ArmL"), (-1, "ArmR")):
        panels, stitches = [], []
        for node in doc["nodes"]:
            part = node["name"].split(".")[0]
            if part not in ("Safety stripe", "Tape seam", "Tape tack"):
                continue
            attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
            names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
            points = list(vectors(attrs["POSITION"], 3))
            if points[0][0]*sign < 0:
                continue
            weighted = []
            for point, joints, weights in zip(points, vectors(attrs["JOINTS_0"]),
                                               vectors(attrs["WEIGHTS_0"]), strict=True):
                by_name = {names[j]: w for j, w in zip(joints, weights) if w > 0}
                assert by_name.keys() <= {"Chest", arm}
                weighted.append((point, by_name.get(arm, 0)))
            if part == "Safety stripe":
                panels.append(weighted)
            else:
                stitches.append(weighted)
        panel, = panels
        assert len(stitches) == 4
        # Check both physical proximity and the change in arm influence.
        for thread in stitches:
            for point, weight in thread[::32]:
                gap, influence = min((dist(point, p), w) for p, w in panel)
                assert gap < .004 and abs(influence-weight) < .04, (gap, influence, weight)


def test_rook_sternum_relief_and_lapel_shadows():
    from statistics import mean

    meshes, vectors = facial_meshes("rook")
    attrs = meshes["RookBody"]["primitives"][0]["attributes"]
    chest = [(abs(x), z, b) for (x, y, z), (_, _, b, _) in zip(
        vectors(attrs["POSITION"], 3), vectors(attrs["COLOR_0"], 4), strict=True
    ) if 1.26 < y < 1.31 and z > .058]
    middle = mean(z for u, z, _ in chest if u < .012)
    muscle = mean(z for u, z, _ in chest if .036 <= u < .054)
    exposed = mean(b for u, _, b in chest if .036 <= u < .054)
    under_lapel = mean(b for u, _, b in chest if .078 <= u < .095)
    assert .007 < muscle - middle < .016
    assert .32 < under_lapel < exposed - .25


@pytest.mark.parametrize("agent,chain", [("null", "Stud necklace"), ("rook", "Chain")])
def test_chain_follows_both_clavicles(agent, chain):
    from math import dist

    meshes, vectors = facial_meshes(agent)

    def samples(name, attribute="POSITION"):
        return vectors(meshes[name]["primitives"][0]["attributes"][attribute], 3)

    # Approximate signed clearance with the closest skin tangent plane.
    body = agent.title()+"Body"
    skin = [(p, n) for p, n in zip(samples(body), samples(body, "NORMAL"), strict=True)
            if 1.29 < p[1] < 1.44 and abs(p[0]) < .115]
    cord = list(samples(chain))[::4]
    for side in (-1, 1):
        gaps = []
        for point in cord:
            if side*point[0] > .057 and point[1] > 1.344:
                contact, normal = min(skin, key=lambda pair: dist(pair[0], point))
                gaps.append(sum((a-b)*n for a, b, n in zip(point, contact, normal)))
        assert gaps and 0 < min(gaps) <= max(gaps) < .003


def test_null_collar_and_earrings_use_the_rigid_frames_in_the_motion_check():
    doc, vectors = studio_geometry("null")
    heights = []
    for node in doc["nodes"]:
        part = node["name"].split(".")[0]
        if part not in ("Raised collar", "Collar roll", "Collar facing", "Collar lip",
                        "Collar cord", "Collar guard", "Collar pad", "Collar rebate", "Stud hoop"):
            continue
        attrs = doc["meshes"][node["mesh"]]["primitives"][0]["attributes"]
        names = [doc["nodes"][i]["name"] for i in doc["skins"][node["skin"]]["joints"]]
        # The bottom of the lapel follows the spine below the rigid collar.
        bones = {names[j] for (_, y, _), js, ws in zip(vectors(attrs["POSITION"], 3),
                 vectors(attrs["JOINTS_0"]), vectors(attrs["WEIGHTS_0"]), strict=True)
                 if y >= 1.26 for j, w in zip(js, ws) if w > 0}
        assert bones == ({"Head"} if part == "Stud hoop" else {"Chest"}), part
        if part == "Collar roll":
            heights.append(max(y for x, y, z in vectors(attrs["POSITION"], 3)))
    assert len(heights) == 2 and all(1.51 < y < 1.53 for y in heights)


def test_null_collar_pads_bridge_the_facing_and_all_three_plates():
    from math import dist

    meshes, vectors = facial_meshes("null")

    def points(name):
        attrs = meshes[name]["primitives"][0]["attributes"]
        return list(vectors(attrs["POSITION"], 3))

    facing = [p for name in meshes if name.startswith("Collar facing")
              for p in points(name) if p[0] > 0 and p[1] > 1.32]
    for suffix in ("", ".001", ".002"):
        pad = points("Collar pad"+suffix)
        plate = points("Collar guard"+suffix)
        # Compare over the pad height so a single touching corner cannot pass.
        lo, hi = min(p[1] for p in pad), max(p[1] for p in pad)
        for band in range(3):
            samples = [p for p in pad if band <= 3*(p[1]-lo)/(hi-lo) < band+1]
            for layer in (plate, facing):
                assert min(dist(p,q) for p in samples for q in layer) < .003


def test_null_collar_has_recessed_cross_stitching_on_both_sides():
    from math import hypot

    meshes, vectors = facial_meshes("null")
    halves = [mesh for name, mesh in meshes.items() if name.split(".")[0] == "Raised collar"]
    assert len(halves) == 2
    for mesh in halves:
        attrs = mesh["primitives"][0]["attributes"]
        uv = list(vectors(attrs["TEXCOORD_0"], 2))
        us = sorted({u for u, _ in uv})
        ts = sorted({t for _, t in uv}, reverse=True)
        # Sample the inside surface. At five eighths of the collar height,
        # the two stitch families alternate with the raised padding.
        radius = {}
        for (u, t), (x, _, z) in zip(uv, vectors(attrs["POSITION"], 3), strict=True):
            if t == ts[5*(len(ts)-1)//8]:
                radius[u] = min(radius.get(u, 1.), hypot(x, z-.021))
        step = (len(us)-1)//20
        for i in (11, 13, 15):
            neighbours = (radius[us[(i-1)*step]] + radius[us[(i+1)*step]])/2
            assert .002 < radius[us[i*step]]-neighbours < .008


def test_wraith_enamel_is_confined_to_paired_chest_insets():
    doc, _ = studio_geometry("wraith")
    insets = []
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        for surface in doc["meshes"][node["mesh"]]["primitives"]:
            material = doc["materials"][surface["material"]]
            if material["name"] != "Ochre enamel":
                continue
            insets.append(node["name"])
            finish = material["pbrMetallicRoughness"]
            assert finish["metallicFactor"] == pytest.approx(.32)
            assert finish["roughnessFactor"] == pytest.approx(.44)
    assert sorted(insets) == ["Chest enamel inset", "Chest enamel inset.001"]


def test_wraith_contact_and_bevel_channels():
    doc, vectors = studio_geometry("wraith")
    grains = set()
    for node in doc["nodes"]:
        if "mesh" not in node:
            continue
        surface, = doc["meshes"][node["mesh"]]["primitives"]
        attrs = surface["attributes"]
        if doc["materials"][surface["material"]]["name"] in ("Lens", "Reactor"):
            assert "COLOR_0" not in attrs
            continue
        colour = doc["accessors"][attrs["COLOR_0"]]
        assert colour["count"] == doc["accessors"][attrs["POSITION"]]["count"]
        if node["name"].split(".")[0] in ("Crown", "Collar rail", "Epaulette", "Cap facing"):
            assert colour["normalized"]
            peak = {5121: 255, 5123: 65535}[colour["componentType"]]
            colors = list(vectors(attrs["COLOR_0"]))
            assert {c[1] for c in colors} == {0, peak}
            assert min(c[0] for c in colors) < .6 * peak
            assert max(c[0] for c in colors) > .95 * peak
            grain, = {c[2] for c in colors}
            assert 0 < grain < peak
            grains.add(grain)
    assert len(grains) == 8


def test_wraith_mask_tapers_below_paired_optics():
    doc, vectors = studio_geometry("wraith")

    def bounds(name):
        node = next(n for n in doc["nodes"] if n["name"] == name)
        surface, = doc["meshes"][node["mesh"]]["primitives"]
        xyz = list(vectors(surface["attributes"]["POSITION"], 3))
        return [(min(axis), max(axis)) for axis in zip(*xyz)]

    left, right = sorted([bounds("Optic")[0], bounds("Optic.001")[0]])
    assert left == pytest.approx((-right[1], -right[0]), abs=.0003)
    assert .039 < right[1]-right[0] < .044
    assert .023 < right[0]-left[1] < .028
    chin, skull = bounds("Chin")[0], bounds("Skull")[0]
    assert .045 < chin[1]-chin[0] < .049
    assert .159 < skull[1]-skull[0] < .166
    # Keep the backing recessed below the central ridge.
    for suffix in ("", ".001"):
        assert bounds("Nasal flange"+suffix)[2][1] - bounds("Nose")[2][1] > .01


def test_wraith_mask_articulation_and_emitter_coordinates():
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics/wraith_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+length])
    nodes = doc["nodes"]
    parents = {child: node["name"] for node in nodes for child in node.get("children", [])}
    for label, count, parent in [
        ("Optic", 2, "Helmet"), ("Orbital rim", 2, "Helmet"),
        ("Bridge fillet", 2, "Helmet"), ("Brow clasp", 2, "Helmet"),
        ("Crown arch", 2, "Helmet"), ("Crown socket", 4, "Helmet"),
        ("Dorsal vent", 8, "Helmet"), ("Audio grille", 2, "Helmet"),
        ("Audio fin", 10, "Helmet"), ("Audio socket", 16, "Helmet"),
        ("Infraorbital", 2, "Helmet"), ("Cheek tile", 2, "Mandible"),
        ("Chin brace", 2, "Mandible"), ("Jaw grille", 3, "Mandible"),
        ("Mantle facing", 2, "Chassis"), ("Core bezel", 12, "Chassis"),
        ("Mantle seal", 2, "Chassis"), ("Mantle shell", 2, "Chassis"),
        ("Mantle fold", 2, "Chassis"), ("Mantle border", 2, "Chassis"),
        ("Mantle rib", 6, "Chassis"),
        ("Collar rail", 2, "Chassis"), ("Collar runner", 2, "Chassis"),
        ("Collar ceramic", 2, "Chassis"), ("Collar recess", 6, "Chassis"),
        ("Collar pivot", 2, "Chassis"), ("Collar cap", 8, "Chassis"),
    ]:
        parts = [i for i,n in enumerate(nodes) if n["name"].split(".")[0] == label]
        assert len(parts) == count
        assert all(parents[i] == parent for i in parts)
        if label in ("Crown arch", "Mantle shell"):
            finishes = set()
            for i in parts:
                surface, = doc["meshes"][nodes[i]["mesh"]]["primitives"]
                finishes.add(doc["materials"][surface["material"]]["name"])
                box = doc["accessors"][surface["attributes"]["POSITION"]]
                if label == "Crown arch":
                    assert box["max"][1] > .13
                    assert box["min"][2] < -.07 and box["max"][2] > .06
                else:
                    # Preserve the 52 mm bezel radius and stand proud of the chest.
                    assert box["min"][0] > .052 or box["max"][0] < -.052
                    assert box["max"][2] > .19
            assert finishes == {"Palladium", "Violet"}
    emitters = []
    for mesh in doc["meshes"]:
        for surface in mesh["primitives"]:
            name = doc["materials"][surface["material"]]["name"]
            if name in ("Lens", "Reactor"):
                emitters.append(name)
                uv = doc["accessors"][surface["attributes"]["TEXCOORD_0"]]
                assert uv["count"] == doc["accessors"][surface["attributes"]["POSITION"]]["count"]
    assert sorted(emitters) == ["Lens", "Lens", "Reactor"]


@pytest.mark.skipif(os.getenv("CYBERCITY_TEST_STUDIO_GPU") != "1", reason="requires GPU display")
@pytest.mark.parametrize("agent", ["longshot", "oracle", "null", "rook"])
def test_arrival_glove_covers_thumb_web(tmp_path, agent):
    from PIL import Image, ImageChops

    engine = find_godot_executable()
    catalogue = Path(os.environ.get(
        "CYBERCITY_DEV_3D_CATALOGUE", "E:/CyberCity2085-3d-runtime/current-catalogue"
    ))
    if not engine or not (catalogue / "actors_3d/individual").is_dir():
        pytest.skip("Godot and the native actor catalogue are required")
    frame = tmp_path / "hands.png"
    result = subprocess.run(
        [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()), "--quit-after", "150",
         "res://scenes/studio_tactical_review.tscn", "--", f"--catalogue={catalogue.as_posix()}",
         f"--capture={frame.as_posix()}", f"--tailoring={agent}", "--clip=Walk",
         "--arrival", "--hands", "--cycle", "--hide-props"],
        capture_output=True, text=True, timeout=100,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "SHADER ERROR" not in log and "SCRIPT ERROR" not in log, log
    with Image.open(frame) as sheet:
        assert sheet.size == (3840, 1920)
        assert ImageChops.difference(sheet.crop((0, 960, 480, 1440)),
                                     sheet.crop((1920, 960, 2400, 1440))).getbbox()
        # Isolate the right thumb even when Rook's prop normally occludes it.
        for x in range(0, 3840, 480):
            patch = sheet.crop((x+220, 132, x+296, 191)).convert("RGB")
            assert patch.getcolors(32) is None
            assert sum(r > 85 and r > 1.35*g and g > 1.15*b for r, g, b in patch.getdata()) < 8


@pytest.mark.parametrize("agent", ["rook", "longshot", "oracle", "null"])
def test_glove_padding_follows_the_back_of_each_hand(agent):
    meshes, vectors = facial_meshes(agent)
    attrs = meshes["Gloves"]["primitives"][0]["attributes"]
    points = list(zip(vectors(attrs["POSITION"], 3), vectors(attrs["TEXCOORD_1"], 2), strict=True))
    for sign in (-1, 1):
        # UV2 is unrolled in metres. Check both the sculpted centre and
        # the falloff at the wrist and the roots of the fingers.
        def depth(height):
            return max(
                .66665*(abs(x)-.412)+.72417*(y-1.07676)+.17651*(z-.156)
                for (x,y,z), (u,v) in points
                if sign*x > 0 and abs(u-.0024) < .014 and abs(1-v-height) < .006
            )
        assert .023 < depth(.05) < .03
        assert depth(.05) > max(depth(.02), depth(.099)) + .002


@pytest.mark.parametrize("agent", ["rook", "longshot", "oracle", "null"])
def test_closed_thumb_web_keeps_inner_and_outer_edges_in_order(agent):
    from statistics import mean

    meshes, vectors = facial_meshes(agent)
    for label in (agent.title()+"Body", "Gloves"):
        mesh = meshes[label]
        part, = mesh["primitives"]
        curl = part["targets"][mesh["extras"]["targetNames"].index("Curl")]
        points = vectors(part["attributes"]["POSITION"], 3)
        offsets = vectors(curl["POSITION"], 3)
        inner, outer = [], []
        for (x, y, z), (dx, dy, dz) in zip(points, offsets, strict=True):
            if x > -.355:
                continue
            # Project into the right hand's rest frame at the thumb web.
            x, y, z = x+.412, y-1.07676, z-.156
            if abs(-.44971*x-.57962*y+.67956*z-.10) > .005:
                continue
            width = .59443*x+.37365*y+.71207*z
            bent = width+.59443*dx+.37365*dy+.71207*dz
            if abs(width-.045) < .0025:
                inner.append(bent)
            if abs(width-.065) < .0025:
                outer.append(bent)
        assert inner and outer
        assert mean(outer) > mean(inner)+.002, label


@pytest.mark.parametrize("agent", ["rook", "longshot", "oracle", "null"])
def test_arrival_hand_and_glove_both_deform(agent):
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics" / f"{agent}_studio.glb").read_bytes()
    length = struct.unpack_from("<I", raw, 12)[0]
    doc = json.loads(raw[20:20+length])
    nodes = {node["name"]: node for node in doc["nodes"] if "mesh" in node}
    for label in (agent.title()+"Body", "Gloves"):
        mesh = doc["meshes"][nodes[label]["mesh"]]
        index = mesh["extras"]["targetNames"].index("Curl")
        part, = mesh["primitives"]
        delta = doc["accessors"][part["targets"][index]["POSITION"]]
        assert max(abs(x) for x in delta["min"]+delta["max"]) > .01


@pytest.mark.parametrize("agent", ["rook", "longshot", "oracle", "null"])
def test_relaxed_fingers_leave_the_opposite_hand_and_wrist_fixed(agent):
    meshes, vectors = facial_meshes(agent)
    for label in (agent.title()+"Body", "Gloves"):
        mesh = meshes[label]
        part, = mesh["primitives"]
        for side, sign in (("L", 1), ("R", -1)):
            index = mesh["extras"]["targetNames"].index("Relax"+side)
            delta = vectors(part["targets"][index]["POSITION"], 3)
            rest = vectors(part["attributes"]["POSITION"], 3)
            moved = [(p, d) for p, d in zip(rest, delta) if max(map(abs, d)) > 1e-5]
            assert len(moved) > 40
            assert all(x*sign > .355 and y < 1.10 and z > .131 for (x,y,z), _ in moved)
            assert .015 < max(max(map(abs, d)) for _, d in moved) < .14


@pytest.mark.parametrize("agent", ["rook", "longshot", "oracle", "null"])
def test_speech_moves_chin_below_lower_lip_and_preserves_upper_face(agent):
    meshes, vectors = facial_meshes(agent)
    face = meshes[agent.title()+"Body"]
    surface, = face["primitives"]
    speak = face["extras"]["targetNames"].index("Speak")
    rest = vectors(surface["attributes"]["POSITION"], 3)
    delta = vectors(surface["targets"][speak]["POSITION"], 3)
    chin = []
    for (x, y, z), movement in zip(rest, delta):
        if abs(x) < .02 and 1.399 < y < 1.418 and z > .135:
            chin.append(movement[1])
        if y > 1.488:
            assert max(map(abs, movement)) < .0001
    assert chin and min(chin) < -.004
    cavity, = meshes["Mouth"]["primitives"]
    assert "COLOR_0" in cavity["attributes"]
