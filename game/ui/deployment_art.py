"""Contextual art shared by the deployment screen and the package smoke check."""

from functools import lru_cache
from pathlib import Path
from zlib import crc32

from game.battle_maps import infer_battle_environment

CITY_ART = Path("game/ui/Backgrounds")


def mission_backdrop(mission):
    """Keep the same location from the map to the briefing."""
    title = str(getattr(mission, "title", "") or "")
    key = str(getattr(mission, "id", None) or title)
    context = f"{key} {title} {getattr(mission, 'district', '')}".lower()
    if infer_battle_environment(mission) == "wasteland":
        choices = (1, 9, 13)
    elif any(word in context for word in ("metro", "rail", "transit", "subway", "train")):
        choices = (14,)
    elif any(word in context for word in ("market", "bazaar", "souk")):
        choices = (15,)
    elif any(word in context for word in ("corporate", "arcology", "tower", "executive")):
        choices = (11, 12, 16)
    elif any(word in context for word in ("slum", "industrial", "dock", "scrap", "under")):
        choices = (2, 3, 4, 5, 6, 7, 8, 10)
    else:
        choices = (11, 12, 14, 15, 16, 17)
    number = choices[crc32(key.encode()) % len(choices)]
    return (CITY_ART / f"UI Cybercity 20285 Background ({number}).png").as_posix()


@lru_cache(maxsize=17)
def mission_banner(path):
    """Cache only a small central crop for the scrolling map dossier."""
    import arcade
    from PIL import Image, ImageOps

    try:
        with Image.open(path) as source:
            return arcade.Texture(ImageOps.fit(source.convert("RGBA"), (840, 280)))
    except OSError:
        return None

TITLE_SKYLINE = "assets/ui/backgrounds/title_skyline.jpg"
DEBRIEF_SAFEHOUSE = "assets/ui/backgrounds/debrief_safehouse.jpg"

DEPLOYMENT_ART = {
    variant: f"assets/ui/backgrounds/deployment_{variant}.jpg"
    for variant in ("badlands", "transit", "corporate", "city")
}


def deployment_art_path(mission):
    """Choose an illustrated approach to the selected tactical zone."""
    context = " ".join(
        str(getattr(mission, field, "")).lower()
        for field in ("id", "title", "district")
    )
    if infer_battle_environment(mission) == "wasteland":
        variant = "badlands"
    elif any(word in context for word in ("metro", "subway", "train", "transit", "rail", "station")):
        variant = "transit"
    elif any(word in context for word in ("corporate", "laboratory", "datavault", "data vault", "arcology")):
        variant = "corporate"
    else:
        variant = "city"
    return DEPLOYMENT_ART[variant]
