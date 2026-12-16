"""Regression checks for the standalone cinematic character."""
import json
import struct
import subprocess

import pytest

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable


@pytest.fixture(scope="module")
def studio_document():
    raw = (GODOT_COMBAT_PROJECT_DIR / "cinematics/longshot_studio.glb").read_bytes()
    length, kind = struct.unpack_from("<I4s", raw, 12)
    assert kind == b"JSON"
    doc = json.loads(raw[20:20 + length])
    return raw, length, doc


def test_studio_portrait_geometry(studio_document):
    _, _, doc = studio_document
    teeth = [n for n in doc["nodes"] if n["name"].startswith("Incisors")]
    assert len(teeth) == 6
    body = next(n for n in doc["nodes"] if n["name"] == "LongshotBody")
    assert all(n["skin"] == body["skin"] for n in teeth)
    locks = [n for n in doc["nodes"] if n["name"].startswith("Lock")]
    assert locks
    for node in locks:
        for surface in doc["meshes"][node["mesh"]]["primitives"]:
            assert "TEXCOORD_0" in surface["attributes"]


def test_studio_body_has_blended_neck_and_facial_controls(studio_document):
    raw, length, doc = studio_document
    nodes = {node["name"]: node for node in doc["nodes"]}
    body = nodes["LongshotBody"]
    joints = [doc["nodes"][j]["name"] for j in doc["skins"][body["skin"]]["joints"]]
    for part in ("Neck knit", "Yoke", "Jacket", "Buckle", "Mouth", "Incisors"):
        assert nodes[part]["skin"] == body["skin"]
    mesh = doc["meshes"][body["mesh"]]
    controls = {"Blink", "Concern", "Speak", "Round", "Curl", "RelaxL", "RelaxR"}
    controls.update(("Question", "Focus", "Spread", "Press", "Labial", "RoundedOpen"))
    assert set(mesh["extras"]["targetNames"]) == controls
    prim, = mesh["primitives"]
    assert len(prim["targets"]) == len(controls)
    for target in prim["targets"]:
        delta = doc["accessors"][target["POSITION"]]
        assert max(abs(v) for v in delta["min"] + delta["max"]) > 0.001
    for part in ("Neck knit", "Harness", "Shoulder panels"):
        garment = doc["meshes"][nodes[part]["mesh"]]
        assert "TEXCOORD_0" in garment["primitives"][0]["attributes"]
    assert {"TEXCOORD_0", "TEXCOORD_1"} <= prim["attributes"].keys()

    def vectors(name):
        accessor = doc["accessors"][prim["attributes"][name]]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        fmt = struct.Struct("<4" + {5121: "B", 5123: "H", 5126: "f"}[accessor["componentType"]])
        for i in range(accessor["count"]):
            yield fmt.unpack_from(raw, start + i * view.get("byteStride", fmt.size))

    blends = [set(joints[j] for j, w in zip(ids, weights) if w > 0.01)
              for ids, weights in zip(vectors("JOINTS_0"), vectors("WEIGHTS_0"))]
    for adjacent in ("Head", "Chest"):
        assert any({"Neck", adjacent} <= bones for bones in blends)


def test_sleeveless_vest_follows_arcade_silhouette(studio_document):
    _, _, doc = studio_document
    nodes = {node["name"]: node for node in doc["nodes"]}

    def bounds(prefix):
        boxes = []
        for name, node in nodes.items():
            if name.split(".")[0] != prefix:
                continue
            assert node["skin"] == nodes["LongshotBody"]["skin"]
            surface, = doc["meshes"][node["mesh"]]["primitives"]
            assert {"TEXCOORD_0", "COLOR_0", "JOINTS_0", "WEIGHTS_0"} <= surface["attributes"].keys()
            boxes.append(doc["accessors"][surface["attributes"]["POSITION"]])
        assert boxes, prefix
        return boxes

    # glTF coordinates are in metres. The scoop neck is below the
    # clavicle, with separate plates on either side of the jersey.
    jersey, = bounds("Neck knit")
    assert 1.26 < jersey["max"][1] < 1.33
    # The visible knit runs down to the belt under both harness ends.
    # The folded tape and thread should follow the scoop below the neck.
    assert .83 < jersey["min"][1] < .87
    tape, = bounds("Ribbing binding")
    thread, = bounds("Ribbing stitch")
    assert 1.25 < tape["min"][1] < thread["min"][1] < 1.28
    assert 1.30 < thread["max"][1] < tape["max"][1] < 1.33
    for trim in (tape, thread):
        assert trim["min"][0] < -.105 and trim["max"][0] > .105
        assert trim["min"][2] > .09
    plates = bounds("Breastplate")
    assert len(plates) == 6
    assert sum(box["max"][0] < -.025 for box in plates) == 3
    assert sum(box["min"][0] > .025 for box in plates) == 3
    assert len(bounds("Armhole binding")) == 4
    assert len(bounds("Harness band")) == 6
    assert len(bounds("Yoke padding")) == 2
    for label in ("Shoulder panels", "Scale recess", "Scale enamel", "Scale notch"):
        parts = bounds(label)
        assert len(parts) == 4
        assert sum(b["max"][0] < -.09 for b in parts) == 2
        assert sum(b["min"][0] > .09 for b in parts) == 2
        assert all(1.35 < b["min"][1] < b["max"][1] < 1.45 for b in parts)
        if label == "Shoulder panels":
            assert all(b["max"][2]-b["min"][2] > .04 for b in parts)
    assert len(bounds("Yoke gusset")) == 4
    lining = bounds("Yoke lining")
    assert len(lining) == 2
    for box in lining:
        assert box["min"][1] < 1.29 and box["max"][1] > 1.33
        assert box["max"][2] < 0
        assert box["min"][0] <= .001 and box["max"][0] >= -.001
    clasp, = bounds("Breastplate clasp")
    assert clasp["min"][0] > 0
    mount, = bounds("Plate mount")
    assert mount["min"][0] < -.09 and mount["max"][0] > .09
    for box in bounds("Jacket"):
        assert box["min"][0] > -.21 and box["max"][0] < .21


def test_harness_sliders_move_as_rigid_units_with_the_chest(studio_document):
    raw, length, doc = studio_document

    def values(index):
        accessor = doc["accessors"][index]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        vector = struct.Struct("<4" + {5121: "B", 5123: "H", 5126: "f"}[accessor["componentType"]])
        for i in range(accessor["count"]):
            yield vector.unpack_from(raw, start + i * view.get("byteStride", vector.size))

    for label in ("Buckle", "Buckle bridge", "Harness fold"):
        parts = [n for n in doc["nodes"] if n["name"].split(".")[0] == label]
        assert len(parts) == 2
        sides = set()
        for node in parts:
            joints = [doc["nodes"][j]["name"] for j in doc["skins"][node["skin"]]["joints"]]
            surface, = doc["meshes"][node["mesh"]]["primitives"]
            attrs = surface["attributes"]
            pos = doc["accessors"][attrs["POSITION"]]
            assert pos["min"][0] * pos["max"][0] > 0
            sides.add(pos["min"][0] > 0)
            assert "COLOR_0" in attrs and "TEXCOORD_0" in attrs
            for ids, weights in zip(values(attrs["JOINTS_0"]), values(attrs["WEIGHTS_0"]), strict=True):
                assert [joints[j] for j, w in zip(ids, weights) if w] == ["Chest"]
        assert sides == {True, False}


@pytest.mark.parametrize("side", [-1, 1])
def test_deltoid_tapers_below_vest_without_round_cap(studio_document, side):
    raw, length, doc = studio_document
    body = next(n for n in doc["nodes"] if n["name"] == "LongshotBody")
    surface, = doc["meshes"][body["mesh"]]["primitives"]
    accessor = doc["accessors"][surface["attributes"]["POSITION"]]
    view = doc["bufferViews"][accessor["bufferView"]]
    start = 28 + length + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
    # Measure the lateral outline in metres along the diagonal rest arm.
    profile = []
    for i in range(accessor["count"]):
        x, y, z = struct.unpack_from("<3f", raw, start + i * view.get("byteStride", 12))
        if side*x < .18 or not -.013 < z < .040:
            continue
        dx, dy = side*x-.19, y-1.34176
        profile.append((.57*dx-.82*dy, .82*dx+.57*dy))

    def radius(distance):
        return max(r for d, r in profile if abs(d-distance) < .008)

    # The middle head runs down the arm before narrowing into the biceps.
    upper, middle, lower, insertion = map(radius, (.04, .055, .085, .13))
    assert .07 < upper <= middle + .002
    assert abs(middle-lower) < .004
    assert .005 < lower-insertion < .016
    # Extending the central fibres must not create a second bulge
    # or a hollow at the junction with the upper arm.
    taper = [radius(d) for d in (.055, .07, .085, .095, .10, .11, .13)]
    assert all(0 < a-b < .006 for a, b in zip(taper, taper[1:]))


def test_right_deltoid_has_ink_coordinates(studio_document):
    raw, length, doc = studio_document
    nodes = {node["name"]: node for node in doc["nodes"]}
    assert nodes["Undercut fade"]["skin"] == nodes["LongshotBody"]["skin"]
    mesh = doc["meshes"][nodes["LongshotBody"]["mesh"]]
    attrs = mesh["primitives"][0]["attributes"]

    def values(attribute, fmt):
        accessor = doc["accessors"][attrs[attribute]]
        view = doc["bufferViews"][accessor["bufferView"]]
        start = 28 + length + view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        stride = view.get("byteStride", struct.calcsize(fmt))
        for i in range(accessor["count"]):
            yield struct.unpack_from(fmt, raw, start + i * stride)

    # The ink must span both axes on the front of the right upper arm.
    # Its primary UV is outside the face projection.
    projected = [(u, v) for (x, y, z), (s, _), (u, v) in zip(
        values("POSITION", "<fff"), values("TEXCOORD_0", "<ff"), values("TEXCOORD_1", "<ff"))
        if x < -.20 and y > 1.22 and z > .025 and s < -.32 and 0 < u < 1 and 0 < v < 1]
    assert len(projected) > 20
    for axis in zip(*projected):
        assert max(axis) - min(axis) > .5


def test_studio_runs_full_shot():
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--fixed-fps", "24", "--quit-after", "168", "res://scenes/longshot_studio.tscn"],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "STUDIO_READY LongshotBody 17" in log, log
    assert "Missing Longshot shoulder art" not in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log


def test_longshot_eyes_converge_during_the_whole_dialogue():
    engine = find_godot_executable()
    if not engine:
        pytest.skip("Godot is required")
    result = subprocess.run(
        [engine, "--headless", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
         "--quit-after", "10", "--script", "res://tests/studio_gaze.gd"],
        capture_output=True, text=True, timeout=30,
    )
    log = result.stdout + result.stderr
    assert result.returncode == 0 and "GAZE_CHECKED 168 " in log, log
    assert "SPEECH_REPLAY 168" in log, log
    assert "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
