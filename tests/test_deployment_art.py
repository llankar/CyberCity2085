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
