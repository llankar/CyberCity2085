"""Contextual art shared by the deployment screen and the package smoke check."""

from game.battle_maps import infer_battle_environment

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
