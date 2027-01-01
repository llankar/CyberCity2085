"""Godot combat-mission UI handoff helpers.

Arcade remains the campaign shell while Godot owns the mission-combat UI.
This module builds a compact JSON payload that the Godot project can read
without importing Python game code.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import re
import string
import sys
from dataclasses import dataclass, field
from hashlib import blake2s
from pathlib import Path
from typing import Any

from game.agents.sheet_calculations import compute_derived_stats
from game.arcade_3d import ARCADE_ARMOR_MODELS, ARCADE_RECRUIT_MODELS
from game.battle_maps import select_battle_map_entry
from game.deployment import selected_deployment_manifest
from game.enemy_themes import normalize_enemy_theme
from game.gamestate import GameState
from game.mission_templates import MissionTemplate
from game.ui.portraits import portrait_path_for_character, portrait_path_for_power_armor, portrait_path_for_robot

GODOT_COMBAT_PROJECT_DIR = Path("godot/combat_missions_ui")
DEFAULT_HANDOFF_PATH = Path("runtime/godot_combat/mission_handoff.json")
RESULT_JSON_PATH = Path("runtime/godot_combat/mission_result.json")
GODOT_AUDIO_DIR = Path("godot/combat_missions_ui/audio")
GODOT_SCHEMA_VERSION = 1


@dataclass(frozen=True)
class GodotCombatLaunchResult:
    """Outcome of preparing or starting the Godot combat UI."""

    handoff_path: Path
    command: list[str]
    launched: bool
    message: str
    combat_result: dict[str, Any] | None = None
    session_id: str = ""
    result_path: Path | None = None
    process_pid: int | None = None
    process: Any = field(default=None, repr=False, compare=False)
    runtime: Any = field(default=None, repr=False, compare=False)

    @property
    def ready_for_godot(self) -> bool:
        """Return whether the handoff payload and command are available."""
        return bool(self.command)

    @property
    def outcome(self) -> str:
        """Shortcut for the mission outcome string ('victory', 'defeat', 'retreat')."""
        if self.combat_result is None:
            return "unknown"
        return str(self.combat_result.get("outcome", "unknown"))


def _mission_payload(mission: MissionTemplate) -> dict[str, Any]:
    from game.mission_objectives import (
        GRID_SIZE,
        OBJECTIVE_TYPE_ALIASES,
        create_battle_objective,
        normalize_objective_type,
    )

    from .command_network import COMMAND_RADIUS, CORPORATE_DOCTRINES
    from .tactical_identity import profile_for_theme

    enemy_theme = normalize_enemy_theme(getattr(mission, "enemy_theme", ""))
    profile = profile_for_theme(enemy_theme)
    authored_objective = mission.objective_type
    objective_kind = normalize_objective_type(authored_objective)
    payload = {
        "id": mission.id,
        "title": mission.title,
        "objective_text": mission.objective_text,
        "objective_type": authored_objective if authored_objective in OBJECTIVE_TYPE_ALIASES else objective_kind,
        "target_faction": mission.target_faction,
        "district": str(mission.district),
        "risk_level": mission.risk_level,
        "starting_enemy_count": mission.starting_enemy_count,
        "duration_days": mission.duration_days,
        "fund_reward": mission.fund_reward,
        "enemy_theme": enemy_theme,
    }
    if profile.key == "starver":
        from game.starver_infection import TRANSMISSION_CHANCE

        payload["starver_bite_chance"] = TRANSMISSION_CHANCE
    if profile.key != "generic":
        payload["tactical_profile"] = {
            "wounded_weight": profile.wounded_weight,
            "specialist_weight": profile.specialist_weight,
            "distance_weight": profile.distance_weight,
            "cover_bias": profile.cover_bias,
            "objective_bias": profile.objective_bias,
        }
        if profile.key in CORPORATE_DOCTRINES:
            payload["tactical_profile"]["command_radius_cells"] = COMMAND_RADIUS / 32
    if objective_kind == "containment":
        payload["objective_geometry"] = {
            "breach_half_width_cells": 3,
            "active_breachers": 1,
            "breach_steps_per_phase": 1,
        }
    elif objective_kind == "defend":
        payload["objective_geometry"] = {
            "defend_turns_required": mission.defense_turns,
        }
    elif objective_kind in {"data_theft", "extract", "sabotage", "civilian_rescue", "recon_scan"}:
        objective = create_battle_objective(mission, (0, 0))
        payload["objective_geometry"] = {
            "required_interactions": objective.required_interactions,
            "once_per_turn": True,
        }
        if objective.kind == "extract":
            x, y = objective.marker_positions[1]
            # Arcade's world Y points up while Godot's grid rows point down.
            payload["objective_geometry"]["extraction_offset"] = [x // GRID_SIZE, -y // GRID_SIZE]
        if objective.kind in {"civilian_rescue", "recon_scan"}:
            payload["objective_geometry"]["phase_offsets"] = [
                [x // GRID_SIZE, -y // GRID_SIZE] for x, y in objective.marker_positions[1:]
            ]
            payload["objective_geometry"]["phase_labels"] = objective.phase_labels
        if objective.hold_turns_after_interaction:
            payload["objective_geometry"]["hold_turns_after_interaction"] = objective.hold_turns_after_interaction
    return payload


def _installed_3d_map(root: Path, map_path: str) -> str | None:
    try:
        catalogue = json.loads((root / "maps_3d.json").read_text(encoding="utf-8"))
        if not isinstance(catalogue, dict):
            return None
        model = catalogue.get(Path(map_path).stem)
        if not isinstance(model, str) or not re.fullmatch(r"maps_3d/[a-z0-9_]+\.glb", model):
            return None
        if (root / model).is_file():
            return model
    except (OSError, ValueError):
        pass
    return None


_DEFAULT_DEV_3D_CATALOGUE = "E:/CyberCity2085/3D/current-catalogue"


def resolve_3d_map(map_path: str) -> str | None:
    model = _installed_3d_map(Path.cwd(), map_path)
    if model is None and not getattr(sys, "frozen", False):
        override = os.environ.get("CYBERCITY_DEV_3D_CATALOGUE")
        default_root = Path(_DEFAULT_DEV_3D_CATALOGUE)
        if override or (override is None and default_root.is_absolute()):
            root = Path(override).resolve() if override else default_root
            development_model = _installed_3d_map(root, map_path)
            if development_model is not None:
                model = (root / development_model).as_posix()
    return model


def _map_payload(mission: MissionTemplate) -> dict[str, Any]:
    map_entry = select_battle_map_entry(mission)
    if map_entry is None:
        return {}
    from game.map_geometry import load_map_geometry
    payload = {
        "key": map_entry.key,
        "label": map_entry.label,
        "path": map_entry.path,
        "environment": map_entry.environment,
        "geometry": load_map_geometry(map_entry.path),
    }
    if (model := resolve_3d_map(map_entry.path)) is not None:
        payload["model_3d"] = model
    return payload


# The recruitment pool can reuse a callsign with another portrait, or
# assign a familiar portrait to a newly generated name. Keep the rig
# paired with the sculpt, independent of the agent's combat role.
STUDIO_PORTRAITS = {
    "agent_male_14": ("rook", "agent_samurai"),
    "agent_male_49": ("longshot", "agent_diverse_04_trench_sniper"),
    "agent_male_16": ("oracle", "agent_psi"),
    # Keep distinct role sprites for recruits who share this face.
    "agent_female_04": ("female04", None),
    "agent_female_14": ("female14", None),
    "agent_female_50": ("female50", None),
    "agent_female_49": ("female49", None),
    "agent_female_48": ("", "arcade_tripo_agent_diverse_21_twin_blade_adept"),
    "agent_female_47": ("female47", None),
    "agent_female_46": ("female46", None),
    "agent_female_45": ("female45", None),
    "agent_female_43": ("", "arcade_tripo_agent_diverse_05_psi_doctor"),
    "agent_female_42": ("female42", None),
    "agent_female_41": ("female41", None),
    "agent_female_40": ("female40", None),
    "agent_female_38": ("female38", None),
    "agent_female_37": ("female37", None),
    "agent_female_36": ("", "arcade_tripo_agent_diverse_11_rail_sniper"),
    "agent_female_35": ("female35", None),
    "agent_female_34": ("female34", None),
    "agent_female_33": ("", "arcade_tripo_agent_diverse_03_magenta_pistol"),
    "agent_female_32": ("", "arcade_tripo_agent_diverse_09_blue_mohawk_scout"),
    "agent_female_31": ("female31", None),
    "agent_female_30": ("", "arcade_tripo_agent_diverse_19_drone_handler"),
    "agent_female_28": ("", "arcade_tripo_agent_diverse_25_redline_runner"),
    "agent_female_27": ("female27", None),
    "agent_female_26": ("female26", None),
    "agent_female_25": ("", "arcade_tripo_agent_diverse_17_yellow_strike"),
    "agent_female_24": ("", "arcade_tripo_agent_diverse_23_dreadlock_rifle"),
    "agent_female_23": ("female23", None),
    "agent_female_22": ("female22", None),
    "agent_female_21": ("", "arcade_tripo_agent_diverse_06_street_medic"),
    "agent_female_20": ("", "arcade_tripo_agent_diverse_01_neon_blade"),
    "agent_female_19": ("female19", None),
    "agent_female_18": ("female18", None),
    "agent_female_17": ("female17", None),
    "agent_female_16": ("female16", None),
    "agent_female_15": ("female15", None),
    "agent_female_13": ("female13", None),
    "agent_female_12": ("", "arcade_tripo_agent_diverse_15_chrome_medic"),
    "agent_female_11": ("female11", None),
    "agent_female_09": ("female09", None),
    "agent_female_05": ("", "arcade_tripo_agent_diverse_13_silver_pistol"),
    "agent_female_03": ("female03", None),
    "agent_female_01": ("female01", None),
    "agent_female_10": ("female10", None),
    "agent_female_07": ("female07", None),
    "agent_female_02": ("female02", None),
    "agent_female_39": ("female39", None),
    "agent_female_44": ("female44", None),
    "agent_female_29": ("female29", None),
    "agent_female_08": ("female08", None),
    "agent_male_25": ("male25", None),
    "agent_male_20": ("male20", None),
    "agent_male_01": ("", "arcade_tripo_agent_diverse_20_cyber_doc"),
    "agent_male_02": ("male02", None),
    "agent_male_03": ("", "arcade_tripo_agent_diverse_22_veteran_inquisitor"),
    "agent_male_04": ("male04", None),
    "agent_male_05": ("male05", None),
    "agent_male_06": ("", "arcade_tripo_agent_diverse_16_heavy_breacher"),
    "agent_male_08": ("male08", None),
    "agent_male_09": ("male09", None),
    "agent_male_10": ("male10", None),
    "agent_male_11": ("male11", None),
    "agent_male_12": ("male12", None),
    "agent_male_13": ("", "arcade_tripo_agent_psi"),
    "agent_male_15": ("male15", None),
    "agent_male_17": ("", "arcade_tripo_agent_diverse_24_hooded_psion"),
    "agent_male_18": ("", "arcade_tripo_agent_samurai"),
    "agent_male_19": ("male19", None),
    "agent_male_21": ("", "arcade_tripo_agent_diverse_02_longcoat_gunner"),
    "agent_male_22": ("male22", None),
    "agent_male_23": ("male23", None),
    "agent_male_24": ("male24", None),
    "agent_male_26": ("male26", None),
    "agent_male_27": ("male27", None),
    "agent_male_28": ("male28", None),
    "agent_male_29": ("male29", None),
    "agent_male_30": ("", "arcade_tripo_agent_diverse_08_holo_hacker"),
    "agent_male_31": ("male31", None),
    "agent_male_32": ("", "arcade_tripo_agent_diverse_07_hooded_infiltrator"),
    "agent_male_33": ("", "arcade_tripo_agent_diverse_12_violet_fixer"),
    "agent_male_34": ("male34", None),
    "agent_male_35": ("male35", None),
    "agent_male_36": ("", "arcade_tripo_agent_diverse_04_trench_sniper"),
    "agent_male_37": ("male37", None),
    "agent_male_38": ("male38", None),
    "agent_male_39": ("male39", None),
    "agent_male_40": ("", "arcade_tripo_agent_diverse_10_ronin_duelist"),
    "agent_male_41": ("male41", None),
    "agent_male_42": ("", "arcade_tripo_agent_diverse_14_armored_vanguard"),
    "agent_male_43": ("male43", None),
    "agent_male_44": ("male44", None),
    "agent_male_45": ("", "arcade_tripo_agent_diverse_18_red_enforcer"),
    "agent_male_46": ("male46", None),
    "agent_male_48": ("male48", None),
    "agent_male_50": ("male50", None),
    "agent_male_07": ("male07", None),
    "agent_male_47": ("male47", None),
    "agent_female_06": ("null", "agent_diverse_24_hooded_psion"),
    "robot_01": ("robot01", "robot_combat"),
    "robot_02": ("robot02", "robot_combat"),
    "robot_03": ("robot03", "robot_combat"),
    "robot_04": ("robot04", "robot_combat"),
    "robot_05": ("robot05", "robot_combat"),
    "robot_06": ("robot06", "robot_combat"),
    "robot_07": ("robot07", "robot_combat"),
    "robot_08": ("robot08", "robot_combat"),
    "robot_09": ("robot09", "robot_combat"),
    "robot_10": ("robot10", "robot_combat"),
    "robot_11": ("robot11", "robot_combat"),
    "robot_12": ("robot12", "robot_combat"),
    "robot_13": ("robot13", "robot_combat"),
    "robot_14": ("robot14", "robot_combat"),
    "robot_15": ("robot15", "robot_combat"),
    "robot_16": ("robot16", "robot_combat"),
    "robot_17": ("robot17", "robot_combat"),
    "robot_18": ("robot18", "robot_combat"),
    "robot_19": ("robot19", "robot_combat"),
    "robot_66": ("wraith-7", "robot_combat"),
}
_ROLE_TACTICAL_APPEARANCES = {
    "samurai": (
        "arcade_tripo_agent_diverse_01_neon_blade", "arcade_tripo_agent_diverse_10_ronin_duelist",
        "arcade_tripo_agent_diverse_14_armored_vanguard", "arcade_tripo_agent_diverse_21_twin_blade_adept",
        "arcade_tripo_agent_diverse_25_redline_runner",
    ),
    "sniper": (
        "agent_diverse_04_trench_sniper", "arcade_tripo_agent_diverse_11_rail_sniper",
        "arcade_tripo_agent_diverse_02_longcoat_gunner", "arcade_tripo_agent_diverse_23_dreadlock_rifle",
    ),
    "psi": (
        "arcade_tripo_agent_diverse_05_psi_doctor", "arcade_tripo_agent_diverse_08_holo_hacker",
        "arcade_tripo_agent_diverse_12_violet_fixer", "agent_diverse_24_hooded_psion",
    ),
    "medic": ("arcade_tripo_agent_diverse_06_street_medic", "arcade_tripo_agent_diverse_15_chrome_medic", "agent_diverse_20_cyber_doc"),
    "robot": ("robot_recruit_assault", "robot_recruit_sentinel", "robot_combat"),
}


def _agent_payload(character, deployment_bonuses: dict[str, int] | None = None) -> dict[str, Any]:
    from .agent_moments import last_stand_dialogue
    from game.combat_actions import character_can_first_aid, character_can_use_psi
    from game.agents.cyberware import combat_bonuses, humanity_remaining

    deployment_bonuses = deployment_bonuses or {}
    stats = character.stats
    portrait_path = portrait_path_for_character(character)
    sheet_attrs = {
        "level": int(stats.level),
        "str": int(stats.str),
        "agi": int(stats.agi),
        "con": int(stats.con),
        "cha": int(stats.cha),
        "psi": int(stats.psi),
        "defense": int(stats.defense),
    }
    stress_state = (
        "steady" if character.stress < 35
        else "rattled" if character.stress < 65
        else "frayed" if character.stress < 85
        else "breaking"
    )
    cyberware_bonuses = combat_bonuses(getattr(character, "installed_cyberware", []))
    loadout_bonuses = character.loadout.total_stat_bonuses()
    for key, value in cyberware_bonuses.items():
        loadout_bonuses[key] = loadout_bonuses.get(key, 0) + value
    for attribute in ("str", "agi"):
        sheet_attrs[attribute] = max(0, sheet_attrs[attribute] + loadout_bonuses.get(attribute, 0))
    derived = compute_derived_stats(sheet_attrs, character.skills, loadout_bonuses, stress_state)
    is_robot = str(getattr(character, "role", "")).lower() == "robot"
    actions = character.loadout.combat_actions()
    if character_can_use_psi(character) and "Mind Spike" not in actions:
        actions.append("Mind Spike")
    if character_can_first_aid(character):
        actions.append("First Aid")
    # Specialist medical rigs and support units have dedicated animations.
    profile, appearance = "", ""
    portrait_id = Path(portrait_path).stem
    portrait_profile, portrait_model = STUDIO_PORTRAITS.get(portrait_id, ("", ""))
    portrait_model = portrait_model or ARCADE_RECRUIT_MODELS.get(portrait_id)
    if (portrait_model or "").startswith("arcade_tripo_") or character.role.strip().casefold() in {
        "samurai", "sniper", "psi", "robot"
    }:
        profile, appearance = portrait_profile, portrait_model
    return {
        "name": character.name,
        "role": character.role,
        "primary_visual": getattr(character.loadout.primary_weapon, "id", ""),
        "sidearm_visual": getattr(character.loadout.sidearm, "id", ""),
        "sidearm_action": getattr(character.loadout.sidearm, "action_name", ""),
        "studio_profile": profile,
        **({"visual_asset": appearance} if appearance else {}),
        "level": stats.level,
        "hp": stats.hp,
        "max_hp": stats.max_hp,
        "stress": character.stress,
        "portrait_path": portrait_path,
        "emotional_hook": getattr(character, "background", "")
        or getattr(character, "personality_primary_trait", ""),
        "available_actions": actions,
        "psi": max(0, int(stats.psi) + loadout_bonuses.get("psi", 0)),
        "last_stand_dialogue": last_stand_dialogue(character),
        "aim":         derived["aim"],
        "defense":     derived["defense"] + int(deployment_bonuses.get("defense", 0)),
        "initiative":  derived["initiative"] + int(deployment_bonuses.get("initiative", 0)),
        "melee_power": derived["melee_power"],
        "action_points": 4 + cyberware_bonuses.get("action_points", 0),
        "vision_range": 15 + cyberware_bonuses.get("vision_range", 0),
        "humanity": humanity_remaining(getattr(character, "installed_cyberware", [])),
        "cyberware": list(getattr(character, "installed_cyberware", [])),
        "size_scale":  3.5 if is_robot else (1.15 if str(character.role).lower() in {"power_armor", "heavy_armor"} else 1.0),
    }


def _squad_payload(characters, deployment_bonuses: dict[str, int]) -> list[dict[str, Any]]:
    squad = [_agent_payload(character, deployment_bonuses) for character in characters]
    reserved = {unit["visual_asset"] for unit in squad if "visual_asset" in unit}
    for unit in sorted(squad, key=lambda member: member["name"].casefold()):
        role = unit["role"].strip().casefold()
        appearances = _ROLE_TACTICAL_APPEARANCES.get(role)
        if "visual_asset" in unit or not appearances:
            continue
        name = unit["name"].strip().casefold()
        offset = int.from_bytes(blake2s(name.encode("utf-8"), digest_size=4).digest(), "big") % len(appearances)
        candidates = appearances[offset:] + appearances[:offset]
        appearance = next((candidate for candidate in candidates if candidate not in reserved), candidates[0])
        unit["visual_asset"] = appearance
        reserved.add(appearance)
    return squad


def _asset_payload(asset, deployment_bonuses: dict[str, int]) -> dict[str, Any]:
    stats = asset.combat_stats()
    asset_type = str(asset.asset_type)
    is_robot = asset_type in {"combat_robot", "support_robot"} or asset_type.endswith("_robot")
    appearance = {
        "combat_robot": "robot_combat",
        "support_robot": "robot_support",
        "power_armor": "power_armor",
        "heavy_armor": "power_armor_heavy",
    }.get(asset_type.lower())
    asset_id = str(asset.id)
    catalog_id, _, instance_suffix = asset_id.rpartition("_")
    if asset_type == "combat_robot" and (
        asset_id in {"robot_k9_01", "cat_robot_k9"}
        or (catalog_id == "cat_robot_k9" and instance_suffix.isdigit())
    ):
        appearance = "robot_k9_breacher"
    if asset_type == "combat_robot" and (
        asset_id == "cat_robot_titan_bot"
        or (catalog_id == "cat_robot_titan_bot" and instance_suffix.isdigit())
    ):
        appearance = "robot_titan_combat"
    if asset_type == "power_armor" and (
        asset_id == "cat_armor_aegis"
        or (catalog_id == "cat_armor_aegis" and instance_suffix.isdigit())
    ):
        appearance = "power_armor_aegis"
    portrait = (portrait_path_for_robot(asset.id, asset_type) if is_robot
                else portrait_path_for_power_armor(asset.id, asset_type))
    if appearance == "power_armor":
        appearance = ARCADE_ARMOR_MODELS.get(Path(portrait).stem, appearance)
    return {
        "id": asset.id,
        "name": asset.name,
        "asset_type": asset_type,
        **({"visual_asset": appearance} if appearance else {}),
        "role": "robot" if is_robot else "power_armor",
        "hp": stats.hp,
        "max_hp": stats.max_hp,
        "defense": stats.defense + deployment_bonuses.get("defense", 0),
        "aim": stats.agi,
        "initiative": 14 + stats.agi + deployment_bonuses.get("initiative", 0),
        "action_points": int(getattr(asset, "action_points", 2)),
        "actions": list(asset.combat_actions),
        "missile_capacity": asset.missile_capacity,
        "size_scale": 3.5 if is_robot else 1.15,
        "portrait_path": portrait,
        "pilot_agent_name": (asset.pilot_agent_name or "") if asset.pilot_required else "",
    }


def copy_audio_assets() -> None:
    """Mirror production WAV/MP3 files into the Godot project audio directory.

    Godot loads audio as ``res://audio/*.wav``.  This copies both sfx and music
    sub-folders.  Missing source directories are silently skipped.
    """
    src_root = Path("assets/audio")
    if not src_root.is_dir():
        return
    GODOT_AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    current = {path.name for pattern in ("*.wav", "*.mp3") for path in src_root.rglob(pattern)}
    for old in GODOT_AUDIO_DIR.iterdir():
        if old.is_file() and old.suffix.lower() in {".wav", ".mp3"} and old.name not in current:
            old.unlink()
    for pattern in ("*.wav", "*.mp3"):
        for source in src_root.rglob(pattern):
            dest = GODOT_AUDIO_DIR / source.name
            if not dest.exists() or dest.stat().st_mtime < source.stat().st_mtime:
                shutil.copy2(source, dest)


def read_godot_combat_result(
    result_path: Path | str = RESULT_JSON_PATH,
    *, advance_bookmark: bool=True, raise_io_errors: bool=False,
) -> dict[str, Any] | None:
    """Read a Godot result and retain its external music playback bookmark.

    Returns ``None`` if the file does not exist or is malformed.
    """
    path = Path(result_path)
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None
        bookmark = data.get("music_playback")
        if isinstance(bookmark, dict) and isinstance(bookmark.get("path"), str):
            try:
                from game.audio import SoundManager
                position = float(bookmark["position"])
                if advance_bookmark and "captured_at" in bookmark:
                    import math
                    import time
                    captured = float(bookmark["captured_at"])
                    if math.isfinite(captured):
                        position += max(0.0, time.time() - captured)
                SoundManager.get().remember_music_position(bookmark["path"], position)
            except (KeyError, TypeError, ValueError):
                pass
        return data
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None
    except OSError:
        if raise_io_errors:
            raise
        return None


def build_godot_combat_payload(
    game_state: GameState,
    mission: MissionTemplate,
    *,
    ipc_pipe_path: str = "",  # Optional IPC pipe path for two-way signaling
) -> dict[str, Any]:
    """Build a render-engine-neutral JSON payload for the Godot combat UI."""
    deployment = selected_deployment_manifest(
        game_state.characters,
        game_state.selected_agent_names,
        game_state.spec_ops_assets,
        game_state.selected_asset_ids,
    )
    deployment_bonuses = game_state.deployment_combat_bonuses()
    from game.audio.music_catalog import battle_music_key, music_path
    from game.ui.screens.settings_screen import load_settings
    audio_settings = load_settings()
    track = music_path(battle_music_key(mission))
    map_payload = _map_payload(mission)
    environment = str(map_payload.get("environment", "")).lower()
    if any(marker in environment for marker in ("laboratory", "research", "lab", "science")):
        ambience_profile = "laboratory"
    elif any(marker in environment for marker in ("rain", "storm", "wet_city")):
        ambience_profile = "city_rain"
    elif any(marker in environment for marker in ("city", "urban", "street", "downtown", "neon")):
        ambience_profile = "city"
    else:
        ambience_profile = ""
    from game.audio import SoundManager
    return {
        "schema_version": GODOT_SCHEMA_VERSION,
        "source": "CyberCity2085",
        "ui_engine": "godot",
        "accessibility": {"reduced_motion": audio_settings.reduced_motion},
        "audio": {
            "battle_music_path": str(track.resolve()) if track else "",
            "start_position": SoundManager.get().music_position_for(track) if track else 0.0,
            "enabled": audio_settings.audio_enabled,
            "music_volume": audio_settings.music_volume / 100.0,
            "sfx_volume": audio_settings.sfx_volume / 100.0,
            "ambience_profile": ambience_profile,
        },
        # Absolute path to the CyberCity2085 project root so Godot can locate
        # assets/units/, assets/maps/, etc. regardless of its working directory.
        "asset_base_dir": str(Path.cwd().resolve()),
        # IPC pipe path for two-way signaling with Python (Unix FIFO)
        "ipc_pipe_path": ipc_pipe_path,
        "campaign": {
            "corp_name": game_state.corp_name,
            "city_name": game_state.city_name,
            "base_name": game_state.base_name,
            "calendar_day": game_state.calendar.current_day,
        },
        "mission": _mission_payload(mission),
        "map": map_payload,
        "squad": _squad_payload(deployment.agents, deployment_bonuses),
        "support_assets": [_asset_payload(asset, deployment_bonuses) for asset in deployment.assets],
        "combat_ui": {
            "grid_size": 32,
            "movement_mode": "tactical_grid",
            "primary_actions": [
                "move",
                "melee",
                "fire",
                "psi",
                "defend",
                "overwatch",
            ],
            "fallback": "arcade_battle_view",
            "deployment_upgrades": list(game_state.vehicle_upgrade_ids),
        },
        "narrative_priorities": [
            "emergent_storytelling",
            "agent_attachment",
            "small_memorable_systems",
        ],
    }


def validate_godot_combat_payload(payload: dict[str, Any]) -> list[str]:
    """Return contract violations for the versioned Arcade-to-Godot handoff."""
    errors: list[str] = []
    if payload.get("schema_version") != GODOT_SCHEMA_VERSION:
        errors.append(f"schema_version must be {GODOT_SCHEMA_VERSION}")
    required_objects = {
        "campaign": ("corp_name", "city_name", "base_name", "calendar_day"),
        "mission": ("id", "title", "objective_text", "objective_type", "district"),
        "map": ("key", "label", "path", "environment"),
        "combat_ui": ("grid_size", "movement_mode", "primary_actions", "fallback"),
    }
    for section, keys in required_objects.items():
        value = payload.get(section)
        if not isinstance(value, dict):
            errors.append(f"{section} must be an object")
            continue
        for key in keys:
            if key not in value:
                errors.append(f"{section}.{key} is required")
    for section in ("squad", "support_assets", "narrative_priorities"):
        if not isinstance(payload.get(section), list):
            errors.append(f"{section} must be a list")
    for index, agent in enumerate(payload.get("squad", [])):
        if not isinstance(agent, dict):
            errors.append(f"squad[{index}] must be an object")
            continue
        for key in ("name", "role", "hp", "max_hp", "available_actions"):
            if key not in agent:
                errors.append(f"squad[{index}].{key} is required")
    for index, asset in enumerate(payload.get("support_assets", [])):
        if not isinstance(asset, dict):
            errors.append(f"support_assets[{index}] must be an object")
            continue
        for key in ("id", "name", "asset_type", "hp", "max_hp", "actions"):
            if key not in asset:
                errors.append(f"support_assets[{index}].{key} is required")
    combat_ui = payload.get("combat_ui", {})
    primary_actions = combat_ui.get("primary_actions", []) if isinstance(combat_ui, dict) else []
    if not isinstance(primary_actions, list):
        errors.append("combat_ui.primary_actions must be a list")
    else:
        for action in ("move", "fire", "defend", "overwatch"):
            if action not in primary_actions:
                errors.append(f"combat_ui.primary_actions must include {action}")
    return errors


def write_godot_combat_handoff(
    game_state: GameState,
    mission: MissionTemplate,
    *,
    handoff_path: Path | str = DEFAULT_HANDOFF_PATH,
    ipc_pipe_path: str = "",
) -> Path:
    """Write the current mission handoff JSON and return its path."""
    path = Path(handoff_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = build_godot_combat_payload(game_state, mission, ipc_pipe_path=ipc_pipe_path)
    errors = validate_godot_combat_payload(payload)
    if errors:
        raise ValueError("Invalid Godot combat handoff: " + "; ".join(errors))
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def _godot_installation_roots() -> list[Path]:
    """Bounded portable-install locations; never recursively scan user disks."""
    roots = [Path("tools/godot"), Path("bin/godot")]
    if os.name == "nt":
        local = Path("E:/CyberCity2085/Outils/Godot_v4.6.3")
        if (local / "Godot_v4.6.3-stable_win64.exe").is_file():
            return [local]
        roots.extend(Path(f"{drive}:/Godot") for drive in string.ascii_uppercase)
        for key in ("PROGRAMFILES", "LOCALAPPDATA"):
            if os.environ.get(key):
                roots.append(Path(os.environ[key]) / "Godot")
    return roots


def _find_portable_godot() -> str | None:
    candidates: list[Path] = []
    for root in _godot_installation_roots():
        if not root.is_dir():
            continue
        for pattern in ("Godot*.exe", "godot.exe", "*/Godot*.exe"):
            candidates.extend(path for path in root.glob(pattern) if path.is_file())
    if not candidates:
        return None

    def priority(path: Path):
        version = re.search(r"(?:v)?(\d+)\.(\d+)(?:\.(\d+))?", path.name)
        numbers = tuple(int(part or 0) for part in version.groups()) if version else (0, 0, 0)
        return numbers, "console" not in path.stem.lower(), str(path)

    return str(max(candidates, key=priority).resolve())


def bundled_godot_executable() -> str | None:
    if getattr(sys, "frozen", False):
        bundled = Path(sys.executable).resolve().parent / "bin" / "godot"
        candidates = sorted(path for path in bundled.glob("*.exe") if path.is_file())
        if candidates:
            return str(candidates[0])
    return None


def find_godot_executable() -> str | None:
    """Return the configured Godot executable, if available on this machine."""
    bundled = bundled_godot_executable()
    if bundled:
        return bundled
    try:
        from game.ui.screens.settings_screen import load_settings

        configured = str(getattr(load_settings(), "godot_bin_path", "")).strip()
        if configured:
            return os.path.expandvars(os.path.expanduser(configured))
    except Exception:
        pass
    for env_key in ("CYBERCITY_GODOT_BIN", "GODOT4_BIN", "GODOT_BIN"):
        value = os.environ.get(env_key)
        if value:
            return os.path.expandvars(os.path.expanduser(value))
    return shutil.which("godot4") or shutil.which("godot") or _find_portable_godot()


def build_godot_combat_command(
    handoff_path: Path | str,
    *,
    executable: str | None = None,
    project_dir: Path | str = GODOT_COMBAT_PROJECT_DIR,
    window_rect: tuple[int, int, int, int] | None = None,
) -> list[str]:
    """Build the Godot command that opens the combat-mission UI project."""
    exe = executable if executable is not None else find_godot_executable()
    if not exe:
        return []
    project_path = Path(project_dir).resolve()
    handoff_file = Path(handoff_path).resolve()
    window_options = []
    if window_rect is not None:
        x, y, width, height = window_rect
        if width <= 0 or height <= 0:
            raise ValueError("Invalid combat viewport size")
        window_options = ["--borderless", "--position", f"{x},{y}", "--resolution", f"{width}x{height}"]
    return [
        exe,
        *window_options,
        "--path",
        str(project_path),
        "--",
        "--handoff",
        str(handoff_file),
    ]


def launch_godot_combat_ui(
    game_state: GameState,
    mission: MissionTemplate,
    *,
    handoff_path: Path | str = DEFAULT_HANDOFF_PATH,
    start_process: bool = True,
    wait: bool = False,
    executable: str | None = None,
    window_rect: tuple[int, int, int, int] | None = None,
    resume_session_id: str | None = None,
    runtime=None,
    viewport: tuple[int,int] | None = None,
    position: tuple[int,int] | None = None,
) -> GodotCombatLaunchResult:
    """Prepare the Godot handoff and optionally start Godot in a separate process.

    Args:
        wait: When True, block until Godot exits and read the result JSON.
              Arcade's event loop will be frozen for the duration — this is
              intentional since the player is inside the Godot combat window.
    """
    if resume_session_id and wait:
        raise ValueError("Tactical recovery requires the nonblocking campaign route")
    if wait and start_process:
        return launch_godot_combat_ui_blocking(
            game_state, mission, handoff_path=handoff_path, executable=executable
        )
    # Remove stale results so a new battle cannot apply the previous reward twice.
    RESULT_JSON_PATH.unlink(missing_ok=True)
    # Remove stale IPC files so we don't accidentally read previous mission data
    ipc_result_path = Path("runtime/godot_combat/ipc_result.json")
    if ipc_result_path.exists():
        ipc_result_path.unlink(missing_ok=True)

    try:
        copy_audio_assets()
        if resume_session_id:
            from .tactical_recovery import prepare_resume_payload
            from .session_protocol import atomic_json
            payload = prepare_resume_payload(game_state, mission, resume_session_id)
            path = Path(handoff_path)
            atomic_json(path, payload)
        else:
            path = write_godot_combat_handoff(game_state, mission, handoff_path=handoff_path)
        from .session_protocol import create_session
        path, session = create_session(game_state, mission, path)
    except (OSError,ValueError,TypeError) as exc:
        return GodotCombatLaunchResult(Path(handoff_path),[],False,f"Godot session preparation failed: {exc}")
    if runtime is not None:
        try:
            dimensions=viewport or ((window_rect[2],window_rect[3]) if window_rect else (1280,720))
            location=position or ((window_rect[0],window_rect[1]) if window_rect else None)
            runtime.submit(path, session['session_id'], dimensions, location)
        except (OSError,ValueError) as exc:
            from .tactical_recovery import resume_launch_failed
            resume_launch_failed(game_state,session['session_id'])
            return GodotCombatLaunchResult(path,[],False,str(exc),session_id=session['session_id'],
                result_path=Path(session['result_path']),runtime=runtime)
        from .tactical_recovery import cancel_superseded_processes
        cancel_superseded_processes(game_state,session['session_id'])
        return GodotCombatLaunchResult(path,list(runtime.process.args),True,'Mission sent to the application Godot runtime.',
            session_id=session['session_id'],result_path=Path(session['result_path']),
            process_pid=runtime.process.pid,process=runtime.process,runtime=runtime)
    command = build_godot_combat_command(path, executable=executable, window_rect=window_rect)
    if not command:
        from .tactical_recovery import resume_launch_failed
        resume_launch_failed(game_state, session["session_id"])
        return GodotCombatLaunchResult(
            path,
            [],
            False,
            "Godot handoff created; install Godot or set CYBERCITY_GODOT_BIN to launch the combat UI.",
            session_id=session["session_id"], result_path=Path(session["result_path"]),
        )
    if not start_process:
        from .tactical_recovery import resume_launch_failed
        resume_launch_failed(game_state, session["session_id"])
        return GodotCombatLaunchResult(
            path, command, False, "Godot combat UI command prepared.", session_id=session["session_id"], result_path=Path(session["result_path"])
        )
    try:
        proc = subprocess.Popen(command)
    except OSError as exc:
        from .tactical_recovery import resume_launch_failed
        resume_launch_failed(game_state, session["session_id"])
        return GodotCombatLaunchResult(
            path, command, False, f"Godot launch failed: {exc}", session_id=session["session_id"], result_path=Path(session["result_path"])
        )
    from .tactical_recovery import cancel_superseded_processes
    cancel_superseded_processes(game_state, session['session_id'])
    # The campaign retains music until Godot confirms readiness.
    return GodotCombatLaunchResult(
        path, command, True, "Godot combat UI launched.", session_id=session["session_id"], result_path=Path(session["result_path"]), process_pid=proc.pid, process=proc
    )


def launch_godot_combat_ui_blocking(
    game_state: GameState,
    mission: MissionTemplate,
    *,
    handoff_path: Path | str = DEFAULT_HANDOFF_PATH,
    executable: str | None = None,
    timeout: float | None = None,
) -> GodotCombatLaunchResult:
    """Compatibility API: wait for a result or child exit, without an OS pipe.

    The campaign UI uses the nonblocking handoff view. This API has no arbitrary
    battle time limit by default; callers may supply an explicit timeout.
    """
    import time
    from .godot_ipc import start_ipc_server, read_ipc_result, cleanup_ipc_files

    path = Path(handoff_path)
    directory = path.parent
    command = []
    proc = None
    try:
        _, signal_path = start_ipc_server(directory)
        copy_audio_assets()
        path = write_godot_combat_handoff(
            game_state, mission, handoff_path=path, ipc_pipe_path=signal_path
        )
        command = build_godot_combat_command(path, executable=executable)
        if not command:
            return GodotCombatLaunchResult(path, [], False, "Godot unavailable; use Arcade fallback.")
        proc = subprocess.Popen(command)
        from game.audio import SoundManager
        SoundManager.get().pause_music(external=True)
        deadline = time.monotonic() + max(0, timeout) if timeout is not None else None
        while True:
            result = read_ipc_result(directory)
            if result is not None:
                return GodotCombatLaunchResult(path, command, True, "Godot combat UI completed.", combat_result=result)
            code = proc.poll()
            if code is not None:
                # One final read in case the child published just before exiting.
                result = read_ipc_result(directory)
                if result is not None:
                    return GodotCombatLaunchResult(path, command, True, "Godot combat UI completed.", combat_result=result)
                return GodotCombatLaunchResult(path, command, False, f"Godot exited ({code}) without a combat result; use Arcade fallback.")
            if deadline is not None and time.monotonic() >= deadline:
                return GodotCombatLaunchResult(path, command, False, "Godot combat timed out; use Arcade fallback.")
            time.sleep(0.05)
    except (OSError, ValueError) as exc:
        return GodotCombatLaunchResult(path, command, False, f"Godot launch error: {exc}")
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        try:
            cleanup_ipc_files(directory)
        except OSError:
            pass
