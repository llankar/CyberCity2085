"""Godot combat UI handoff tests."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from game.arcade_3d import ARCADE_ARMOR_MODELS, ARCADE_RECRUIT_MODELS
from game.character import Character
from game.combat.godot_bridge import (
    GODOT_COMBAT_PROJECT_DIR,
    _agent_payload,
    _asset_payload,
    _installed_3d_map,
    _map_payload,
    _squad_payload,
    build_godot_combat_command,
    build_godot_combat_payload,
    find_godot_executable,
    launch_godot_combat_ui,
    validate_godot_combat_payload,
    write_godot_combat_handoff,
)
from game.gamestate import GameState
from game.management.spec_ops_assets import ArmorRating, CombatRobot, WeaponHardpoint, asset_catalog
from game.mission_templates import MissionTemplate
from game.ui.screens import settings_screen


def test_studio_profiles_follow_arcade_for_all_recruits():
    from game.combat.godot_bridge import STUDIO_PORTRAITS
    from game.recruitment import ROLE_NAME_POOLS
    from tools.studio_portrait_coverage import portrait_groups

    groups = portrait_groups()
    assert len(groups) == 145
    assert STUDIO_PORTRAITS.keys() <= groups.keys()
    named = set()
    for key, members in groups.items():
        expected, asset = STUDIO_PORTRAITS.get(key, ("", None))
        for member in members:
            if member.name in ROLE_NAME_POOLS[member.role]:
                named.add((member.name, member.role, member.sex))
            unit = _agent_payload(Character(member.name, role=member.role, sex=member.sex))
            assert Path(unit["portrait_path"]).stem == key
            assert unit["studio_profile"] == expected
            assert unit.get("visual_asset") == (asset or ARCADE_RECRUIT_MODELS.get(key))
    assert len(named) == 56
    assert _agent_payload(Character("Rook", role="samurai", sex="female"))["studio_profile"] == "female31"


def test_named_squad_uses_distinct_staged_tactical_appearances():
    agents = [
        ("Rook", "samurai", "agent_samurai"),
        ("Longshot", "sniper", "agent_diverse_04_trench_sniper"),
        ("Oracle", "psi", "agent_psi"),
        ("Null", "psi", "agent_diverse_24_hooded_psion"),
    ]
    for name, role, expected in agents:
        assert _agent_payload(Character(name, role=role))["visual_asset"] == expected
        assert (Path("assets/units") / f"{expected}.png").is_file()
    assert _agent_payload(Character("Rook", role="medic"))["visual_asset"] == "arcade_tripo_agent_male_25"


def test_recruited_squad_matches_portraits_and_preserves_story_appearances():
    agents = [
        Character("Longshot", role="sniper"),
        Character("Vanta", role="sniper"),
        Character("Iris", role="sniper"),
        Character("Oracle", role="psi"),
        Character("Wisp", role="psi"),
    ]
    squad = _squad_payload(agents, {})
    models = {unit["name"]: unit["visual_asset"] for unit in squad}
    assert [unit["name"] for unit in squad] == [agent.name for agent in agents]
    assert models["Longshot"] == "agent_diverse_04_trench_sniper"
    assert models["Oracle"] == "agent_psi"
    for unit in squad:
        portrait = Path(unit["portrait_path"]).stem
        if unit["name"] in ("Vanta", "Iris", "Wisp"):
            assert unit["visual_asset"] == ARCADE_RECRUIT_MODELS[portrait]
    assert models["Vanta"] == models["Iris"]
    assert {unit["name"]: unit["visual_asset"] for unit in _squad_payload(reversed(agents), {})} == models


def test_robot_recruits_use_distinct_chassis_alongside_wraith():
    agents = [Character(name, role="robot") for name in ("Wraith-7", "Bastion", "Sentinel")]
    squad = _squad_payload(agents, {})
    assert squad[0]["visual_asset"] == "robot_combat"
    assert {unit["visual_asset"] for unit in squad[1:]} == {"robot_recruit_assault", "robot_recruit_sentinel"}
    for character, unit in zip(agents, squad, strict=True):
        assert {k: v for k, v in unit.items() if k != "visual_asset"} == {
            k: v for k, v in _agent_payload(character).items() if k != "visual_asset"
        }


def test_deployed_medics_preserve_portrait_models_and_use_fallback_when_unassigned():
    agents = [Character(name, role="medic") for name in ("Echo", "Iris", "Mara")]
    squad = _squad_payload(agents, {})
    assert [unit["visual_asset"] for unit in squad[:2]] == [
        ARCADE_RECRUIT_MODELS[Path(unit["portrait_path"]).stem] for unit in squad[:2]
    ]
    assert squad[2]["visual_asset"] in {
        "agent_diverse_06_street_medic",
        "agent_diverse_15_chrome_medic",
        "agent_diverse_20_cyber_doc",
    }
    assert all("First Aid" in unit["available_actions"] for unit in squad)


def test_k9_campaign_model_survives_purchase_and_rename():
    assets = {asset.id: asset for asset in asset_catalog()}
    breacher = assets["cat_robot_k9"]
    for asset_id in ("cat_robot_k9", "cat_robot_k9_012", "robot_k9_01"):
        breacher.id = asset_id
        breacher.name = "Renamed"
        payload = _asset_payload(breacher, {})
        assert payload["visual_asset"] == "robot_k9_breacher"
        assert {"Shock Burst", "Grenade"} <= set(payload["actions"])
    titan = assets["cat_robot_titan_bot"]
    for asset_id in ("cat_robot_titan_bot", "cat_robot_titan_bot_013"):
        titan.id = asset_id
        payload = _asset_payload(titan, {})
        assert payload["visual_asset"] == "robot_titan_combat"
        assert {"Rail Shot", "Fire Spray"} <= set(payload["actions"])


def test_aegis_and_mantis_have_distinct_tactical_appearances():
    assets = {asset.id: asset for asset in asset_catalog()}
    aegis = assets["cat_armor_aegis"]
    for asset_id in ("cat_armor_aegis", "cat_armor_aegis_014"):
        aegis.id = asset_id
        payload = _asset_payload(aegis, {})
        assert payload["visual_asset"] == "power_armor_aegis"
        assert payload["portrait_path"] == "assets/ui/portraits/power_armor_aegis.png"
        assert {"Plasma Shot", "Shield Bash"} <= set(payload["actions"])
    mantis = assets["cat_armor_mantis"]
    selected = set()
    for index in range(1, 251):
        mantis.id = f"cat_armor_mantis_{index:03}"
        payload = _asset_payload(mantis, {})
        assert payload["visual_asset"] == ARCADE_ARMOR_MODELS[Path(payload["portrait_path"]).stem]
        selected.add(payload["visual_asset"])
    assert selected == set(ARCADE_ARMOR_MODELS.values())
    titan = assets["cat_armor_titan"]
    for asset_id in ("cat_armor_titan", "cat_armor_titan_014"):
        titan.id = asset_id
        payload = _asset_payload(titan, {})
        assert payload["visual_asset"] == "power_armor_heavy"
        assert payload["portrait_path"] == "assets/ui/portraits/power_armor_heavy_pilot.png"
        assert {"Minigun Spray", "Rocket Volley"} <= set(payload["actions"])


def test_equipped_weapon_and_cybereyes_modify_tactical_loadout():
    from game.management.equipment import AgentLoadout, default_equipment_catalog

    catalog = default_equipment_catalog()
    weapons = {item.id: item for item in catalog["primary_weapon"]}
    agent = Character("Rook", role="samurai")
    agent.loadout = AgentLoadout()
    bare = _agent_payload(agent)

    agent.loadout.equip("primary_weapon", weapons["katana"])
    blade = _agent_payload(agent)
    assert blade["melee_power"] == bare["melee_power"] + 4
    assert "Katana Slash" in blade["available_actions"]

    agent.loadout.equip("primary_weapon", weapons["plasma_carbine"])
    rifle = _agent_payload(agent)
    assert rifle["aim"] == bare["aim"] + 3
    assert "Plasma Burst" in rifle["available_actions"]
    assert "Katana Slash" not in rifle["available_actions"]

    agent.loadout.equip("armor", catalog["armor"][0])
    agent.installed_cyberware = ["predator_optics"]
    augmented = _agent_payload(agent)
    assert augmented["defense"] == rifle["defense"] + 1
    assert augmented["aim"] == rifle["aim"] + 3
    assert augmented["vision_range"] == 17
    assert augmented["humanity"] == 3


def test_installed_map_resolution_preserves_the_2d_fallback(tmp_path):
    original = "assets/maps/warehouse_variant.png"
    index = tmp_path / "maps_3d.json"
    assert _installed_3d_map(tmp_path, original) is None
    index.write_text("malformed", encoding="utf-8")
    assert _installed_3d_map(tmp_path, original) is None
    for model in ("maps_3d/../warehouse.glb", "maps_3d/warehouse.glb"):
        index.write_text(json.dumps({"warehouse_variant": model}), encoding="utf-8")
        assert _installed_3d_map(tmp_path, original) is None
    (tmp_path / "maps_3d").mkdir()
    (tmp_path / "maps_3d/warehouse.glb").touch()
    assert _installed_3d_map(tmp_path, original) == "maps_3d/warehouse.glb"


def test_source_launch_resolves_the_development_catalogue(tmp_path, monkeypatch):
    installed = tmp_path / "game"
    installed.mkdir()
    monkeypatch.chdir(installed)
    monkeypatch.setenv("CYBERCITY_DEV_3D_CATALOGUE", str(tmp_path))
    (tmp_path / "maps_3d").mkdir()
    model = tmp_path / "maps_3d/warehouse.glb"
    model.touch()
    (tmp_path / "maps_3d.json").write_text(
        json.dumps({"warehouse": "maps_3d/warehouse.glb"}), encoding="utf-8"
    )
    from game.battle_maps import BattleMapEntry

    with patch("game.combat.godot_bridge.select_battle_map_entry",
               return_value=BattleMapEntry("warehouse", "warehouse.png", "Warehouse", "city", "industrial")), \
         patch("game.map_geometry.load_map_geometry", return_value={}):
        assert _map_payload(_mission())["model_3d"] == model.as_posix()
        monkeypatch.delenv("CYBERCITY_DEV_3D_CATALOGUE")
        monkeypatch.setattr("game.combat.godot_bridge._DEFAULT_DEV_3D_CATALOGUE", str(tmp_path))
        launch_path = Path(__file__).resolve().parents[1] / ".vscode/launch.json"
        launch = json.loads(launch_path.read_text(encoding="utf-8"))
        dev_launch = next(config for config in launch["configurations"]
                          if config["name"] == "RunCyberCity2085")
        for name, value in dev_launch.get("env", {}).items():
            monkeypatch.setenv(name, value)
        assert _map_payload(_mission())["model_3d"] == model.as_posix()
        monkeypatch.setenv("CYBERCITY_DEV_3D_CATALOGUE", "")
        assert "model_3d" not in _map_payload(_mission())
        monkeypatch.delenv("CYBERCITY_DEV_3D_CATALOGUE")
        monkeypatch.setattr("game.combat.godot_bridge.sys.frozen", True, raising=False)
        assert "model_3d" not in _map_payload(_mission())


def _mission() -> MissionTemplate:
    return MissionTemplate(
        id="godot_test",
        title="Neon Breach",
        objective_text="Extract the witness before Corp 37 locks the block.",
        target_faction="Corp 37",
        district="Chrome Warrens",
        district_pressure={},
        starting_enemy_count=2,
        risk_level=3,
        objective_type="extract",
    )


class GodotCombatBridgeTest(unittest.TestCase):
    def test_equipment_visuals_follow_slots_after_reassignment(self):
        from game.management.equipment import default_equipment_catalog

        catalog = default_equipment_catalog()
        agent = Character("Oracle", role="psi")
        for slot in ("primary_weapon", "sidearm"):
            for item in catalog[slot]:
                setattr(agent.loadout, slot, item)
                payload = _agent_payload(agent)
                self.assertEqual(payload["primary_visual"], getattr(agent.loadout.primary_weapon, "id", ""))
                self.assertEqual(payload["sidearm_visual"], getattr(agent.loadout.sidearm, "id", ""))
                self.assertEqual(payload["sidearm_action"], getattr(agent.loadout.sidearm, "action_name", ""))
            setattr(agent.loadout, slot, None)
        empty = _agent_payload(agent)
        self.assertEqual((empty["primary_visual"], empty["sidearm_visual"]), ("", ""))


    def test_payload_preserves_authored_encounter_size(self) -> None:
        mission = _mission()
        mission.starting_enemy_count = 8
        self.assertEqual(build_godot_combat_payload(GameState(), mission)["mission"]["starting_enemy_count"], 8)

    def test_rescue_and_recon_share_arcade_marker_offsets(self) -> None:
        state = GameState(characters=[Character("Vera")], selected_agent_names=["Vera"])
        mission = _mission()
        for kind, offsets in (("civilian_rescue", [[2, -1], [-2, -2]]),
                              ("recon_scan", [[3, 0], [1, -3]])):
            with self.subTest(kind=kind):
                mission.objective_type = kind
                geometry = build_godot_combat_payload(state, mission)["mission"]["objective_geometry"]
                self.assertEqual(geometry["required_interactions"], 3)
                self.assertEqual(geometry["phase_offsets"], offsets)
                self.assertEqual(len(geometry["phase_labels"]), 3)

    def test_payload_normalizes_unknown_objectives_and_preserves_authored_variants(self) -> None:
        mission = _mission()
        for original, expected in (
            ("extract_vip", "eliminate"),
            ("safe_extraction", "safe_extraction"),
            ("data_with_detour", "data_with_detour"),
            ("sabotage_window", "sabotage_window"),
        ):
            with self.subTest(original=original):
                mission.objective_type = original
                payload = build_godot_combat_payload(GameState(), mission)["mission"]
                self.assertEqual(payload["objective_type"], expected)
                self.assertEqual("objective_geometry" in payload, expected != "eliminate")

    def test_data_detour_uses_two_interaction_turns(self) -> None:
        mission = _mission()
        mission.objective_type = "data_with_detour"
        state = GameState(characters=[Character("Vera")], selected_agent_names=["Vera"])
        payload = build_godot_combat_payload(state, mission)
        self.assertEqual(payload["mission"]["objective_geometry"], {
            "required_interactions": 2,
            "once_per_turn": True,
        })

    def test_payload_carries_the_canonical_faction_tactics(self) -> None:
        from game.combat.tactical_identity import profile_for_theme

        mission = _mission()
        mission.enemy_theme = "novatek_hybrid"
        state = GameState(characters=[Character("Vera")], selected_agent_names=["Vera"])
        profile = profile_for_theme(mission.enemy_theme)
        payload = build_godot_combat_payload(state, mission)
        self.assertEqual(payload["mission"]["tactical_profile"], {
            "wounded_weight": profile.wounded_weight,
            "specialist_weight": profile.specialist_weight,
            "distance_weight": profile.distance_weight,
            "cover_bias": profile.cover_bias,
            "objective_bias": profile.objective_bias,
        })
        mission.enemy_theme = "corp_37"
        corporate = build_godot_combat_payload(state, mission)
        self.assertEqual(corporate["mission"]["tactical_profile"]["command_radius_cells"], 4)

    def test_godot_receives_canonical_enemy_theme_for_old_aliases(self) -> None:
        state = GameState(characters=[Character("Vera")], selected_agent_names=["Vera"])
        for alias, canonical in [
            ("Three Sevens", "corp_37"),
            ("Cyber Ninja", "corp_samurai"),
            ("Starvers", "starver"),
            ("Cyborg Starver", "novatek_hybrid"),
            ("Corp-37-Robot", "corp_37_robot"),
        ]:
            with self.subTest(alias=alias):
                mission = _mission()
                mission.enemy_theme = alias
                payload = build_godot_combat_payload(state, mission)["mission"]
                self.assertEqual(payload["enemy_theme"], canonical)
                self.assertEqual("starver_bite_chance" in payload, canonical == "starver")

    def test_containment_payload_carries_shared_breach_geometry(self) -> None:
        game_state = GameState(
            characters=[Character("Vera")], selected_agent_names=["Vera"]
        )
        mission = _mission()
        mission.objective_type = "containment"

        payload = build_godot_combat_payload(game_state, mission)

        self.assertEqual(payload["mission"]["objective_geometry"], {
            "breach_half_width_cells": 3,
            "active_breachers": 1,
            "breach_steps_per_phase": 1,
        })

    def test_payload_transmits_reduced_motion_preference(self) -> None:
        game_state = GameState(
            characters=[Character("Vera")], selected_agent_names=["Vera"]
        )
        for enabled in (False, True):
            with self.subTest(enabled=enabled):
                settings = settings_screen.SettingsState(reduced_motion=enabled)
                with patch.object(settings_screen, "load_settings", return_value=settings):
                    payload = build_godot_combat_payload(game_state, _mission())
                self.assertEqual(payload["accessibility"], {"reduced_motion": enabled})

    def test_payload_satisfies_versioned_handoff_contract(self) -> None:
        game_state = GameState(
            characters=[Character("Vera", role="sniper")],
            selected_agent_names=["Vera"],
        )

        payload = build_godot_combat_payload(game_state, _mission())

        self.assertEqual(validate_godot_combat_payload(payload), [])
        self.assertEqual(payload["schema_version"], 1)
        self.assertTrue({"campaign", "mission", "map", "squad", "support_assets", "combat_ui"} <= payload.keys())

    def test_contract_reports_schema_and_tactical_action_regressions(self) -> None:
        game_state = GameState(
            characters=[Character("Vera")], selected_agent_names=["Vera"]
        )
        payload = build_godot_combat_payload(game_state, _mission())
        payload["schema_version"] = 99
        payload["combat_ui"]["primary_actions"] = ["move"]

        errors = validate_godot_combat_payload(payload)

        self.assertTrue(any("schema_version" in error for error in errors))
        self.assertTrue(any("overwatch" in error for error in errors))

    def test_payload_contains_mission_map_and_selected_squad(self) -> None:
        agent = Character("Vera", role="sniper")
        game_state = GameState(characters=[agent], selected_agent_names=["Vera"])

        payload = build_godot_combat_payload(game_state, _mission())

        self.assertEqual(payload["ui_engine"], "godot")
        self.assertEqual(payload["mission"]["title"], "Neon Breach")
        self.assertEqual(payload["mission"]["objective_type"], "extract")
        self.assertEqual(payload["squad"][0]["name"], "Vera")
        self.assertEqual(payload["squad"][0]["role"], "sniper")
        self.assertIn("path", payload["map"])
        self.assertEqual(payload["combat_ui"]["movement_mode"], "tactical_grid")

    def test_payload_contains_selected_support_asset_for_godot_units(self) -> None:
        agent = Character("Vera", role="sniper")
        robot = CombatRobot(
            id="drone",
            name="Drone",
            armor=ArmorRating(plating=3, sealed_systems=1),
            hardpoints=[
                WeaponHardpoint(
                    "Rail Stubber",
                    damage_bonus=2,
                    range_cells=5,
                    action_name="Rail Burst",
                )
            ],
            missile_capacity=1,
        )
        game_state = GameState(
            characters=[agent],
            selected_agent_names=["Vera"],
            spec_ops_assets=[robot],
            selected_asset_ids=["drone"],
        )

        payload = build_godot_combat_payload(game_state, _mission())

        self.assertEqual(payload["support_assets"][0]["id"], "drone")
        self.assertEqual(payload["support_assets"][0]["asset_type"], "combat_robot")
        self.assertEqual(payload["support_assets"][0]["role"], "robot")
        self.assertEqual(payload["support_assets"][0]["visual_asset"], "robot_combat")
        self.assertEqual(payload["support_assets"][0]["aim"], robot.combat_stats().agi)
        self.assertGreater(payload["support_assets"][0]["hp"], 0)
        self.assertGreaterEqual(
            payload["support_assets"][0]["max_hp"],
            payload["support_assets"][0]["hp"],
        )
        self.assertIn("Rail Burst", payload["support_assets"][0]["actions"])
        self.assertIn("Missile Salvo", payload["support_assets"][0]["actions"])

        game_state.vehicle_upgrade_ids = ["vector_engines", "armored_cradle"]
        upgraded = build_godot_combat_payload(game_state, _mission())["support_assets"][0]
        self.assertEqual(upgraded["defense"], payload["support_assets"][0]["defense"] + 2)
        self.assertEqual(upgraded["initiative"], payload["support_assets"][0]["initiative"] + 1)
        self.assertEqual(payload["support_assets"][0]["action_points"], 2)
        self.assertGreater(payload["support_assets"][0]["size_scale"], 1.0)

    def test_write_handoff_creates_godot_readable_json(self) -> None:
        agent = Character("Mako", role="samurai")
        game_state = GameState(characters=[agent], selected_agent_names=["Mako"])
        with tempfile.TemporaryDirectory() as tmp:
            handoff_path = Path(tmp) / "mission_handoff.json"

            written = write_godot_combat_handoff(
                game_state, _mission(), handoff_path=handoff_path
            )

            self.assertEqual(written, handoff_path)
            data = json.loads(handoff_path.read_text(encoding="utf-8"))
            self.assertEqual(data["source"], "CyberCity2085")
            self.assertEqual(data["squad"][0]["name"], "Mako")

    def test_command_points_godot_to_project_and_handoff(self) -> None:
        handoff = Path("runtime/godot_combat/mission_handoff.json").resolve()
        command = build_godot_combat_command(
            "runtime/godot_combat/mission_handoff.json",
            executable="godot4",
        )

        self.assertEqual(command[0], "godot4")
        self.assertIn(str(GODOT_COMBAT_PROJECT_DIR.resolve()), command)
        self.assertIn("--handoff", command)
        self.assertIn(str(handoff), command)

    def test_find_godot_prefers_saved_settings_path(self) -> None:
        previous_path = settings_screen._SETTINGS_PATH
        try:
            with tempfile.TemporaryDirectory() as tmp:
                settings_screen._SETTINGS_PATH = str(Path(tmp) / "settings.json")
                settings_screen.save_settings(
                    settings_screen.SettingsState(godot_bin_path=r"C:\Games\Godot\Godot.exe")
                )
                with patch.dict(os.environ, {"CYBERCITY_GODOT_BIN": r"C:\Ignored\godot.exe"}, clear=False):
                    self.assertEqual(
                        find_godot_executable(),
                        os.path.expandvars(os.path.expanduser(r"C:\Games\Godot\Godot.exe")),
                    )
        finally:
            settings_screen._SETTINGS_PATH = previous_path

    def test_launch_without_executable_still_writes_handoff(self) -> None:
        game_state = GameState(
            characters=[Character("Iris")], selected_agent_names=["Iris"]
        )
        with tempfile.TemporaryDirectory() as tmp:
            handoff_path = Path(tmp) / "mission_handoff.json"

            result = launch_godot_combat_ui(
                game_state,
                _mission(),
                handoff_path=handoff_path,
                executable="",
            )

            self.assertFalse(result.launched)
            self.assertFalse(result.ready_for_godot)
            self.assertTrue(handoff_path.exists())
            self.assertIn("Godot handoff created", result.message)

    def test_headless_godot_loads_the_combat_ui_script(self) -> None:
        discovered = find_godot_executable()
        if not discovered or not Path(discovered).is_file():
            self.skipTest("Godot executable not available for headless load check")
        godot_executable = Path(discovered)

        game_state = GameState(
            characters=[Character("Vera", role="sniper")],
            selected_agent_names=["Vera"],
        )
        with tempfile.TemporaryDirectory() as tmp:
            handoff_path = Path(tmp) / "mission_handoff.json"
            write_godot_combat_handoff(game_state, _mission(), handoff_path=handoff_path)

            result = subprocess.run(
                [
                    str(godot_executable),
                    "--headless",
                    "--quit-after",
                    "1",
                    "--path",
                    str(GODOT_COMBAT_PROJECT_DIR),
                    "--",
                    "--handoff",
                    str(handoff_path),
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )

            output = f"{result.stdout}\n{result.stderr}"
            self.assertEqual(result.returncode, 0, output)
            self.assertNotIn("Parse Error", output)
            self.assertNotIn("Failed to load script", output)
            self.assertIn("TACTICAL COMBAT UI READY", output)
            self.assertIn("grid / timeline / action bar / unit panel / log", output)

    def test_portable_install_is_discovered_without_settings_or_path(self) -> None:
        from game.combat.godot_bridge import _find_portable_godot

        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            version = root / "Godot_v4.6.3"
            version.mkdir()
            executable = version / "Godot_v4.6.3-stable_win64.exe"
            executable.touch()
            (version / "Godot_v4.6.3-stable_win64_console.exe").touch()
            with patch("game.combat.godot_bridge._godot_installation_roots", return_value=[root]):
                self.assertEqual(_find_portable_godot(), str(executable.resolve()))

    def test_launch_os_error_is_reported_as_not_launched(self) -> None:
        state = GameState(characters=[Character("Iris")], selected_agent_names=["Iris"])
        with tempfile.TemporaryDirectory() as tmp:
            with patch("game.combat.godot_bridge.subprocess.Popen", side_effect=OSError("not executable")):
                result = launch_godot_combat_ui(
                    state, _mission(), handoff_path=Path(tmp) / "handoff.json", executable="invalid.exe"
                )
        self.assertTrue(result.ready_for_godot)
        self.assertFalse(result.launched)
        self.assertIn("not executable", result.message)


if __name__ == "__main__":
    unittest.main()

def test_agent_handoff_carries_training_and_equipped_psi_bonus():
    from game.combat.godot_bridge import _agent_payload
    from game.management.equipment import default_equipment_catalog

    agent = Character("Oracle", role="psi")
    agent.loadout.psi_focus = None
    bare = _agent_payload(agent)
    assert "Mind Spike" in bare["available_actions"]
    assert "Psi Focus" not in bare["available_actions"]
    focus = default_equipment_catalog()["psi_focus"][0]
    agent.loadout.equip("psi_focus", focus)
    equipped = _agent_payload(agent)
    assert equipped["available_actions"].count("Mind Spike") == 1
    assert "Psi Focus" in equipped["available_actions"]
    assert equipped["psi"] == bare["psi"] + focus.stat_bonuses["psi"]
