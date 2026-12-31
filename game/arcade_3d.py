"""Portrait-specific GLB aliases for Arcade recruits with reviewed models."""

ARCADE_RECRUIT_MODELS = {
    f"agent_male_{index:02}": f"arcade_tripo_agent_male_{index:02}"
    for index in (
        2, 4, 5, 7, 8, 9, 10, 11, 12, 15, 19, 20,
        22, 23, 24, 25, 26, 27, 28, 29, 31, 34, 35, 37,
        38, 39, 41, 43, 44, 46, 47, 48, 50,
    )
} | {
    f"agent_female_{index:02}": f"arcade_tripo_agent_female_{index:02}"
    for index in (
        1, 2, 3, 4, 7, 8, 9, 10, 11, 13, 14, 15,
        16, 17, 18, 19, 22, 23, 26, 27, 29, 31, 34, 35,
        37, 38, 39, 40, 41, 42, 44, 45, 46, 47, 49, 50,
    )
}

ARCADE_ARMOR_MODELS = {
    "power_armor_01": "arcade_tripo_power_armor",
    **{f"power_armor_{index:02}": f"arcade_tripo_power_armor_{index:02}" for index in range(2, 26)},
}
