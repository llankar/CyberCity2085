"""Actual export/source coverage checks; not artistic or combat acceptance."""
import hashlib,json,struct,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];LAB=Path('E:/CyberCity2085-3d-lab/generated/phase2')

def exported_names(path):
 data=path.read_bytes();length,kind=struct.unpack_from('<II',data,12)
 if kind!=0x4e4f534a:raise ValueError('Missing GLB JSON')
 return {n.get('name','') for n in json.loads(data[20:20+length])['nodes']}

class OutdoorCoverage(unittest.TestCase):
 def check_source(self,name):
  source=ROOT/f'assets/maps/{name}.png';walls=json.loads(source.with_suffix('.walls.json').read_text())
  self.assertEqual(hashlib.sha256(source.read_bytes()).hexdigest(),walls['image_sha256'])
  return json.loads(source.with_suffix('.wall-traces.json').read_text())['walls']
 def test_residential_exports_surveyed_buildings(self):
  survey=self.check_source('city_district_apartment_block')
  expected={'Occludable_'+r['id'] for r in survey if any(k in r['id'] for k in ['building','tower','extension'])}
  actual={n for n in exported_names(LAB/'residential253/environment.glb') if n.startswith('Occludable_')}
  self.assertEqual(actual,expected)
 def test_ruins_preserve_wrecks_as_2d(self):
  survey=self.check_source('wasteland_outdoor_02_ashfield_ruins')
  expected={'Occludable_'+r['id'] for r in survey if 'wreck' not in r['id']}
  actual={n for n in exported_names(LAB/'wasteland254/environment.glb') if n.startswith('Occludable_')}
  self.assertEqual(actual,expected)

if __name__=='__main__':unittest.main()


def test_transit_interchange_entries_follow_building_cutaways():
    import json
    import struct

    import pytest
    from catalogue_test_assets import catalogue_environment

    for variant in ("06", "11", "12"):
        path = catalogue_environment(f"cybercity_street_{variant}_transit_interchange")
        if not path.is_file():
            pytest.skip("Build the interchange environments on E: first")
        with path.open("rb") as glb:
            size = struct.unpack("<4sIII4s", glb.read(20))[3]
            nodes = json.loads(glb.read(size))["nodes"]
        entries = {index for index, node in enumerate(nodes)
                   if " transit entry canopy" in node["name"]}
        assert entries
        for node in nodes:
            children = node.get("children", [])
            if entries.intersection(children):
                assert node["name"].startswith("Occludable_")
                assert any(" transit entry door" in nodes[index]["name"] for index in children)


def test_apartment_block_exports_street_fixtures_in_cutaway_groups():
    import json
    from pathlib import Path
    import struct

    import pytest

    folder = Path("E:/CyberCity2085-3d-lab/generated/phase2/residential317")
    if not (folder / "street_fixtures.json").is_file():
        pytest.skip("Build the residential street fixtures on E: first")
    traces = json.loads((folder / "street_fixtures.json").read_text())["walls"]
    with (folder / "environment.glb").open("rb") as glb:
        size = struct.unpack("<4sIII4s", glb.read(20))[3]
        data = json.loads(glb.read(size))
        nodes = data["nodes"]
    roots = {node["name"] for node in nodes if node.get("children")}
    assert len(traces) == 20
    assert {f"Occludable_{row['id']}" for row in traces} <= roots

    northwest = next(node for node in nodes if node["name"] == "Occludable_northwest_building")
    assert any(nodes[index]["name"] == "Northwest rooftop cargo" for index in northwest["children"])
    from collections import Counter

    roof_survey = json.loads(Path(__file__).with_name("residential_roofs317.json").read_text())
    labels = {"single": "Residential rooftop single fan",
              "cabinet": "Residential rooftop service cabinet",
              "twin": "Residential rooftop twin fan"}
    expected = Counter((f"Occludable_{building}", labels[variant[0] if variant else "twin"])
                       for building, _, _, *variant in roof_survey["fans"])
    exported = Counter((parent["name"], nodes[index]["name"].split(".")[0])
                       for parent in nodes for index in parent.get("children", [])
                       if nodes[index]["name"].split(".")[0] in labels.values())
    assert exported == expected
    coping = [node for node in nodes if node["name"].endswith(" roof coping")]
    assert len(coping) == 12
    assert all("crates" not in node["name"] for node in coping)
    for node in coping:
        top, = [part for part in data["meshes"][node["mesh"]]["primitives"]
                if data["materials"][part["material"]]["name"] == "Original residential roof artwork"]
        assert "TEXCOORD_0" in top["attributes"]
        assert data["accessors"][top["indices"]]["count"] >= 24
    sills = {index for index, node in enumerate(nodes)
             if node["name"].startswith("Residential projected window sill")}
    building_children = {index for node in nodes if node["name"].startswith("Occludable_")
                         for index in node.get("children", [])}
    assert sills and sills <= building_children
    for node in nodes:
        children = node.get("children", [])
        if any(" window" in nodes[index]["name"] and index not in sills
               and "mesh" in nodes[index] for index in children):
            assert len(sills.intersection(children)) == 1


def test_residential_cutaway_subfloor_contains_panel_joints():
    from PIL import Image

    phase = Path("E:/CyberCity2085-3d-lab/generated/phase2")
    path = phase / "residential317/street_floor.png"
    if not path.is_file():
        pytest.skip("Build the residential floor on E: first")
    previous = Image.open(phase / "residential284/floor.png").convert("RGB")
    current = Image.open(path).convert("RGB")
    # This point is inside the central-west building, away from street fixtures.
    x, y = round(550 * current.width / 1920), round(500 * current.height / 1080)
    region = (x, y, x + 35, y + 35)
    assert len(set(current.crop(region).getdata())) > len(set(previous.crop(region).getdata()))
