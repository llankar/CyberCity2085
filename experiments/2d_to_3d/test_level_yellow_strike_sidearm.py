from copy import deepcopy

import numpy as np
import pytest

from finish_faction_human_snipers import shoot_tracks, shoot_transforms
from glb_document import Glb
from level_yellow_strike_sidearm import level_shot
from portable_catalogue import LAB


def test_yellow_strike_levels_only_the_shooting_wrist():
    path = LAB / "current-catalogue/actors_3d/individual/agent_diverse_17_yellow_strike.glb"
    if not path.is_file():
        pytest.skip("External Yellow Strike GLB is unavailable")
    actor = Glb(path)
    original = deepcopy(actor.doc)
    axis, hand = level_shot(actor)
    tracks = shoot_tracks(actor)
    facing = shoot_transforms(actor, tracks, .22)(hand)[:3, :3] @ axis
    assert np.dot(facing / np.linalg.norm(facing), [0, 0, 1]) > .99
    for field in ("nodes", "meshes", "skins", "textures", "materials"):
        assert actor.doc[field] == original[field]
    shoot = next(clip for clip in actor.doc["animations"] if clip["name"] == "Shoot")
    index = next(channel["sampler"] for channel in shoot["channels"]
                 if channel["target"] == {"node": hand, "path": "rotation"})
    original_shoot = next(clip for clip in original["animations"] if clip["name"] == "Shoot")
    assert shoot["samplers"][index] != original_shoot["samplers"][index]
    shoot["samplers"][index] = original_shoot["samplers"][index]
    assert actor.doc["animations"] == original["animations"]
