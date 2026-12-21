from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from game.ui.deployment_art import deployment_art_path
from tools.packaging_helpers import runtime_asset_data


@pytest.mark.parametrize(
    ("environment", "title", "variant"),
    [
        ("wasteland", "Rail Crossing", "badlands"),
        ("city", "Metro Station", "transit"),
        ("city", "Corporate Laboratory", "corporate"),
        ("city", "Night Patrol", "city"),
    ],
)
def test_deployment_art_matches_mission_and_is_packaged(environment, title, variant):
    mission = SimpleNamespace(battle_environment=environment, title=title)
    path = Path(deployment_art_path(mission))
    assert path.name == f"deployment_{variant}.jpg"
    assert ("assets/ui/backgrounds", "assets/ui/backgrounds") in {
        (Path(source).as_posix(), destination)
        for source, destination in runtime_asset_data(Path("assets"))
    }
    with Image.open(path) as image:
        assert image.format == "JPEG"
        assert image.width <= 1920 and image.height <= 1080
        image.verify()


@pytest.mark.parametrize("name", ["title_skyline", "debrief_safehouse"])
def test_additional_ui_background_is_a_decodable_runtime_jpeg(name):
    with Image.open(Path("assets/ui/backgrounds") / f"{name}.jpg") as image:
        assert image.format == "JPEG"
        assert image.width <= 1920 and image.height <= 1080
        image.load()

def test_cybercity_mission_backdrops_are_reachable_and_packaged():
    from game.ui.deployment_art import CITY_ART, mission_backdrop, mission_banner

    entries = dict(runtime_asset_data(Path("assets")))
    assert entries[str(CITY_ART)] == "game/ui/Backgrounds"
    paths = set()
    for title in ("Market", "Metro", "Corporate", "Industrial", "Night", "Desert"):
        for i in range(64):
            mission = SimpleNamespace(id=str(i), title=title,
                                      battle_environment="wasteland" if title == "Desert" else "city")
            path = mission_backdrop(mission)
            assert path == mission_backdrop(mission)
            if title == "Desert":
                assert path.endswith(("(1).png", "(9).png", "(13).png"))
            paths.add(Path(path))
    assert paths == set(CITY_ART.glob("*.png"))
    assert len(paths) == 17
    for path in paths:
        banner = mission_banner(str(path))
        assert (banner.width, banner.height) == (840, 280)
    assert mission_banner("missing-background.png") is None
