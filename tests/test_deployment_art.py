from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from game.ui.components.utilities.handoff import deployment_art_path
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
    assert ("assets/ui", "assets/ui") in {
        (Path(source).as_posix(), destination)
        for source, destination in runtime_asset_data(Path("assets"))
    }
    with Image.open(path) as image:
        assert image.format == "JPEG"
        assert image.width <= 1920 and image.height <= 1080
        image.verify()
