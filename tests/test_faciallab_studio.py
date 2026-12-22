"""Static portrait routing and live asset contract. Does not launch a battle."""
import json
from pathlib import Path
import struct

import pytest

from game.character import Character
from game.combat.godot_bridge import _agent_payload


PORTRAITS = {
    "female02": ("Warden", "Sniper-19", "Psi-60"),
    "female07": ("Samurai-92", "Echo", "Psi-62"),
    "female09": ("Samurai-96", "Sniper-65", "Psi-10"),
    "female11": ("Samurai-23", "Sniper-51", "Psi-37"),
    "female15": ("Samurai-31", "Sniper-156", "Oracle"),
    "male12": ("Viper", "Sniper-13", "Psi-57"),
    "male09": ("Samurai-11", "Sniper-37", "Psi-140"),
    "male06": ("Samurai-24", "Sniper-32", "Psi-41"),
    "male05": ("Samurai-16", "Sniper-103", "Psi-14"),
    "male03": ("Samurai-20", "Sniper-18", "Psi-44"),
    "male02": ("Samurai-116", "Sniper-151", "Psi-20"),
    "male01": ("Samurai-36", "Sniper-23", "Psi-66"),
    "male32": ("Samurai-38", "Sniper-11", "Psi-101"),
    "male31": ("Samurai-63", "Sniper-35", "Psi-59"),
    "male21": ("Samurai-39", "Sniper-143", "Psi-33"),
    "male19": ("Samurai-78", "Sniper-97", "Psi-63"),
    "male10": ("Samurai-10", "Sniper-15", "Psi-22"),
    "male08": ("Samurai-85", "Pulse", "Psi-129"),
    "male04": ("Samurai-56", "Sniper-20", "Psi-12"),
    "female49": ("Samurai-85", "Sniper-209", "Psi-22"),
    "female46": ("Samurai-45", "Sniper-16", "Psi-23"),
    "female45": ("Samurai-10", "Sniper-147", "Psi-102"),
    "female43": ("Samurai-29", "Sniper-77", "Psi-70"),
    "female40": ("Samurai-48", "Sniper-39", "Veil"),
    "female39": ("Samurai-71", "Sniper-49", "Hex"),
    "female33": ("Samurai-256", "Sniper-33", "Psi-101"),
    "female28": ("Samurai-9", "Sniper-36", "Psi-31"),
    "female21": ("Samurai-19", "Sniper-192", "Psi-129"),
    "female19": ("Samurai-24", "Sniper-114", "Psi-169"),
    "female18": ("Samurai-12", "Sniper-46", "Psi-25"),
    "female16": ("Samurai-168", "Sniper-24", "Psi-57"),
    "female14": ("Samurai-22", "Iris", "Psi-54"),
    "female13": ("Samurai-56", "Sniper-69", "Psi-46"),
    "female05": ("Samurai-46", "Sniper-88", "Psi-14"),
    "female01": ("Samurai-33", "Sniper-119", "Psi-20"),
    "female50": ("Samurai-114", "Sniper-57", "Psi-135"),
    "female44": ("Kestrel", "Sniper-13", "Wisp"),
    "female41": ("Samurai-32", "Sniper-55", "Psi-96"),
    "female35": ("Samurai-49", "Sniper-11", "Siren"),
    "female34": ("Samurai-231", "Sniper-45", "Psi-19"),
    "female26": ("Mantis", "Sniper-163", "Psi-9"),
    "female24": ("Samurai-59", "Sniper-100", "Psi-21"),
    "female23": ("Samurai-74", "Sniper-20", "Morrow"),
    "female22": ("Samurai-258", "Sniper-56", "Psi-97"),
    "female17": ("Samurai-42", "Sniper-116", "Psi-48"),
    "female25": ("Samurai-13", "Sniper-60", "Psi-39"),
    "female30": ("Samurai-16", "Sniper-12", "Psi-11"),
    "female31": ("Rook", "Sniper-21", "Psi-77"),
    "female37": ("Samurai-15", "Ghost", "Psi-43"),
    "female47": ("Samurai-30", "Sniper-35", "Psi-61"),
    "male11": ("Samurai-57", "Sniper-31", "Psi-85"),
    "male17": ("Samurai-50", "Sniper-110", "Psi-9"),
    "male24": ("Samurai-142", "Sniper-50", "Psi-13"),
    "male27": ("Ash", "Sniper-104", "Psi-37"),
    "male34": ("Samurai-17", "Sniper-74", "Psi-21"),
    "male43": ("Samurai-23", "Sniper-25", "Psi-51"),
    "male47": ("Samurai-42", "Vanta", "Null"),
    "male50": ("Samurai-14", "Sniper-58", "Psi-28"),
}


@pytest.mark.parametrize("name", ["Siren", "Psi-104"])
def test_female35_psi_portrait(name):
    payload = _agent_payload(Character(name, role="psi", sex="female"))
    assert payload["portrait_path"] == "assets/ui/portraits/agent_female_35.png"
    assert payload["studio_profile"] == "female35"


def test_nova_uses_hex_portrait():
    payload = _agent_payload(Character("Nova", role="psi", sex="female"))
    assert payload["portrait_path"] == "assets/ui/portraits/agent_female_39.png"
    assert payload["studio_profile"] == "female39"


@pytest.mark.parametrize("name,role", [("Iris", "sniper"), ("Siren", "psi")])
def test_additional_male47_aliases(name, role):
    payload = _agent_payload(Character(name, role=role, sex="male"))
    assert payload["portrait_path"] == "assets/ui/portraits/agent_male_47.png"
    assert payload["studio_profile"] == "male47"


@pytest.mark.parametrize("profile", PORTRAITS)
@pytest.mark.parametrize("role", ("samurai", "sniper", "psi"))
def test_portrait_aliases(profile, role):
    name = PORTRAITS[profile][("samurai", "sniper", "psi").index(role)]
    sex = profile[:-2]
    payload = _agent_payload(Character(name, role=role, sex=sex))
    assert payload["portrait_path"] == f"assets/ui/portraits/agent_{sex}_{profile[-2:]}.png"
    assert payload["studio_profile"] == profile


@pytest.mark.parametrize("profile", PORTRAITS)
def test_local_studio_asset(profile):
    project = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui"
    with (project / f"cinematics/{profile}_studio.glb").open("rb") as stream:
        magic, version, size, length, kind = struct.unpack("<4sIII4s", stream.read(20))
        assert (magic, version, kind) == (b"glTF", 2, b"JSON")
        doc = json.loads(stream.read(length))
        assert stream.seek(0, 2) == size
    nodes = {node["name"]: node for node in doc["nodes"]}
    if "FacialLabHead" not in nodes:
        pytest.skip("Local FacialLab export required, large GLBs excluded from source checkpoints")
    head = nodes["FacialLabHead"]
    if profile == "male12":
        assert {"Radio Viper hoop", "Radio Viper return", "Lock Atelier M12"} <= nodes.keys()
    if profile == "male09":
        assert {"Radio cushion", "Radio casing", "Lock Atelier M09"} <= nodes.keys()
    if profile == "male06":
        assert {"Rain liner", "Raised collar", "Lock Atelier M06"} <= nodes.keys()
    if profile == "male05":
        assert {"Rain liner", "Raised collar", "Lock Atelier M05"} <= nodes.keys()
    if profile == "male03":
        assert {"Silver bridge", "Silver temple", "Silver temple.001", "Lock Atelier M03"} <= nodes.keys()
        for name in ("Silver lens", "Silver lens.001"):
            primitive = doc["meshes"][nodes[name]["mesh"]]["primitives"][0]
            material = doc["materials"][primitive["material"]]
            assert material["alphaMode"] == "BLEND"
            assert 0 < material["pbrMetallicRoughness"]["baseColorFactor"][3] < 0.25
    if profile == "male02":
        assert {"Ear radio shell", "Ear radio inlay", "Rain roll", "Lock Atelier M02"} <= nodes.keys()
    if profile == "male01":
        assert {"Throat guard", "Amber collar quadrant", "Raised collar", "Lock Atelier M01"} <= nodes.keys()
    if profile == "male32":
        assert {"Radio cuff", "Raised collar", "Lock Atelier M32"} <= nodes.keys()
    if profile == "male31":
        assert {"Radio shell", "Raised collar", "Lock Atelier M31"} <= nodes.keys()
    if profile == "male21":
        assert {"Collar lip", "Raised collar", "Lock Atelier M21"} <= nodes.keys()
    if profile == "male19":
        assert {"Stud necklace", "Raised collar", "Lock Atelier M19"} <= nodes.keys()
    if profile == "male10":
        assert {"Rain liner", "Raised collar", "Lock Atelier M10"} <= nodes.keys()
    if profile == "male08":
        assert {"Nape", "Raised collar", "Comms antenna", "Lock Atelier M08"} <= nodes.keys()
    if profile == "male04":
        assert {"Nape", "Raised collar", "Rain roll", "Lock Atelier M04"} <= nodes.keys()
    if profile == "female49":
        assert {"Radio shell", "Radio yoke", "Raised collar", "Lock Atelier F49"} <= nodes.keys()
    if profile == "female46":
        assert {"Radio clip.002", "Radio mount", "Radio onyx", "Raised collar", "Lock Atelier F46"} <= nodes.keys()
    if profile == "female45":
        assert {"Radio mount", "Radio ruby", "Raised collar", "Lock Atelier F45"} <= nodes.keys()
    if profile == "female43":
        assert {"Radio shell", "Radio yoke", "Radio band", "Radio band rim", "Raised collar", "Lock Atelier F43"} <= nodes.keys()
    if profile == "female40":
        assert {"Radio hoop", "Radio drop", "Raised collar", "Lock Atelier F40"} <= nodes.keys()
    if profile == "female39":
        assert {"Raised collar", "Lock Atelier F39"} <= nodes.keys()
    if profile == "female33":
        assert {"Radio seal", "Raised collar", "Lock Atelier F33"} <= nodes.keys()
    if profile == "female28":
        assert {"Raised collar", "Lock Atelier F28"} <= nodes.keys()
    if profile == "female21":
        assert {"Radio left seal", "Radio boom", "Raised collar", "Lock Atelier F21"} <= nodes.keys()
    if profile == "female19":
        assert {"Collar roll", "Raised collar", "Lock Atelier F19"} <= nodes.keys()
    if profile == "female18":
        assert {"Radio yoke", "Radio shell", "Raised collar", "Lock Atelier F18"} <= nodes.keys()
    if profile == "female16":
        assert {"Radio grille", "Radio shell", "Raised collar", "Lock Atelier F16"} <= nodes.keys()
    if profile == "female14":
        assert {"Radio lens", "Radio pad", "Raised collar", "Lock Atelier F14"} <= nodes.keys()
    if profile == "female13":
        assert {"Radio shell", "Radio seal", "Raised collar", "Lock Atelier F13"} <= nodes.keys()
    if profile == "female05":
        assert {"Radio hoop", "Radio drop", "Raised collar", "Lock Atelier F05"} <= nodes.keys()
    if profile == "female01":
        assert {"Radio cheek", "Radio lead", "Radio wire", "Raised collar", "Lock Atelier F01"} <= nodes.keys()
    if profile == "female50":
        assert {"Radio cushion", "Radio cushion.001", "Radio boom", "Radio arch", "Radio capsule"} <= nodes.keys()
    if profile == "female41":
        assert {"Radio cushion", "Radio mic", "Radio diode", "Nape"} <= nodes.keys()
    if profile == "female35":
        assert {"Stud steel necklace", "Stud necklace clasp", "Nape"} <= nodes.keys()
    if profile == "female34":
        assert {"Radio drop L", "Radio drop R", "Stud chain", "Nape"} <= nodes.keys()
        assert "Braided tie" not in nodes
    if profile in ("female24", "female26"):
        assert {"Radio hoop L", "Radio hoop R", "Stud necklace", "Stud pendant", "Nape"} <= nodes.keys()
        assert "Tie" not in nodes
    if profile == "female23":
        assert {"Radio arc", "Radio pad", "Radio lead", "Choker", "Nape"} <= nodes.keys()
        assert not any(name.startswith(("Stud headphone", "Stud crown band")) for name in nodes)
    if profile in ("female09", "female15"):
        assert nodes["Nape"]["skin"] == head["skin"]
        assert "Collar welt" in nodes
        assert ("Choker" in nodes) == (profile == "female09")
    key = profile[0].upper() + profile[-2:]
    assert head["skin"] == nodes[profile.capitalize()+"Body"]["skin"] == nodes["Lock Atelier "+key]["skin"]
    bones = {doc["nodes"][idx]["name"] for idx in doc["skins"][head["skin"]]["joints"]}
    assert {"Head", "Neck", "Pelvis", "ArmL", "ArmR", "FootL", "FootR"} <= bones
    mesh = doc["meshes"][head["mesh"]]
    assert {"Blink", "Round", "Speak", "Concern", "Spread"} <= set(mesh["extras"]["targetNames"])
    assert {"COLOR_0", "TEXCOORD_0", "TEXCOORD_1", "WEIGHTS_0"} <= mesh["primitives"][0]["attributes"].keys()
    assert not any(name.startswith(("Globe", "Incisors", "Pupil")) for name in nodes)

def test_eye_light_uses_scan_depth():
    shader = Path(__file__).resolve().parents[1] / "godot/combat_missions_ui/shaders/studio_rebuilt.gdshader"
    code = shader.read_text(encoding="utf-8")
    assert code.index("float z=256.-UV2.y*512.") < code.index("eye*=smoothstep(55.,90.,z)") < code.index("EMISSION=skin")
