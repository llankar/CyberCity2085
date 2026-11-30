"""Window-free packaged-runtime checks. Never reads or changes a player save."""

from pathlib import Path
import json
import subprocess
import sys
from tempfile import TemporaryDirectory

from game.battle_maps import build_battle_map_catalog
from game.character import Character
from game.combat.encounter_qa import simulate_encounter
from game.gamestate import GameState
from game.map_geometry import load_map_geometry
from game.persistence import SaveSystem


def check_bundled_tactical_startup(executable: str, project: Path) -> None:
    """Boot the bundled main scene and check its readiness marker."""
    with TemporaryDirectory(prefix="cybercity-godot-smoke-") as temporary:
        root = Path(temporary)
        handoff = root / "handoff.json"
        handoff.write_text(
            json.dumps({"asset_base_dir": str(project.resolve().parents[1]), "audio": {"enabled": False}}),
            encoding="utf-8",
        )
        log = root / "godot.log"
        process = subprocess.run(
            [executable, "--headless", "--audio-driver", "Dummy", "--path",
             str(project.resolve()), "--quit-after", "30", "--log-file",
             str(log), "--", "--handoff", str(handoff)],
            timeout=30,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
        )
        output = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
        output = "\n".join(part for part in (output, process.stdout, process.stderr) if part)
        if process.returncode or "SCRIPT ERROR" in output or "TACTICAL COMBAT UI READY" not in output:
            details = output.strip()[-1500:] or "No log or process output captured."
            raise RuntimeError(
                f"Bundled Godot tactical startup failed (exit code {process.returncode}): {details}"
            )


def check_bundled_deployment_art(root: Path) -> None:
    from PIL import Image
    from game.ui.deployment_art import DEBRIEF_SAFEHOUSE, DEPLOYMENT_ART, TITLE_SKYLINE

    for asset in (*DEPLOYMENT_ART.values(), TITLE_SKYLINE, DEBRIEF_SAFEHOUSE):
        try:
            with Image.open(root / asset) as image:
                if image.format != "JPEG":
                    raise ValueError("Expected JPEG")
                image.load()
        except (OSError, ValueError) as error:
            raise RuntimeError(f"Missing or unreadable UI background: {asset}") from error


def run_smoke():
    from game.campaign.story_missions import STORY_MISSIONS
    from game.mission_generation import story_mission_to_template
    from game.mission_templates import MissionTemplate
    story_state = GameState()
    for story in STORY_MISSIONS:
        mission = story_mission_to_template(story, story_state)
        if MissionTemplate.from_dict(mission.to_dict()).objective_type != story.objective_type:
            raise RuntimeError(f"Story objective lost during cloning: {story.id}")
    entries = build_battle_map_catalog()
    if not entries:
        raise RuntimeError("No bundled playable maps")
    for entry in entries:
        geometry = load_map_geometry(entry.path)
        if not geometry or geometry.get("method") != "manual_wall_traces_v1" or not geometry.get("reviewed"):
            raise RuntimeError(f"Missing/stale bundled manual survey: {entry.filename}")
    music = sorted(path.name for path in Path("assets/audio/music").glob("*.mp3") if path.stat().st_size)
    expected = {"Intro 1.mp3", "Intro 2.mp3", "Neon Street Warfare.mp3", "Subnet Breach.mp3",
                "Neon Highway Chase.mp3", "Cybernetic Final Battle.mp3", "Cybernetic Final Battle 2.mp3"}
    if not expected <= set(music):
        raise RuntimeError("Incomplete bundled MP3 soundtrack")
    check_bundled_deployment_art(Path.cwd())
    godot_project = Path("godot/combat_missions_ui")
    if not (godot_project / "project.godot").is_file():
        raise RuntimeError("Missing optional Godot project")
    from game.combat.godot_bridge import bundled_godot_executable
    bundled_godot = bundled_godot_executable()
    if sys.platform == "win32" and getattr(sys, "frozen", False) and not bundled_godot:
        raise RuntimeError("Missing bundled Windows Godot executable")
    if bundled_godot:
        check_bundled_tactical_startup(bundled_godot, godot_project)
    cyberware_atlas = Path("assets/ui/cyberware/cyberware_atlas_v2.png")
    if not cyberware_atlas.is_file() or cyberware_atlas.stat().st_size == 0:
        raise RuntimeError("Missing bundled cyberware atlas")
    from game.agents.cyberware import CATALOGUE
    expected_zones = {"HEAD", "EYES", "ARMS", "TORSO", "CIRCULATORY", "NERVOUS SYSTEM", "LEGS"}
    if {item.zone for item in CATALOGUE} != expected_zones:
        raise RuntimeError("Incomplete bundled cyberware body-zone catalogue")
    choices_per_zone = min(sum(item.zone == zone for item in CATALOGUE) for zone in expected_zones)
    if choices_per_zone < 10:
        raise RuntimeError("A bundled cyberware body slot has no implant choice")
    power_tiers: dict[int, list[object]] = {}
    for item in CATALOGUE:
        if item.power_tier not in {1, 2, 3} or item.humanity_cost < 1 or item.credit_cost <= 0:
            raise RuntimeError(f"Invalid bundled cyberware economy: {item.id}")
        power_tiers.setdefault(item.power_tier, []).append(item)
    ordered_tiers = sorted(power_tiers)
    if ordered_tiers != [1, 2, 3]:
        raise RuntimeError("Incomplete bundled cyberware power tiers")
    if any(
        max(item.credit_cost for item in power_tiers[lower])
        >= min(item.credit_cost for item in power_tiers[upper])
        or max(item.humanity_cost for item in power_tiers[lower])
        >= min(item.humanity_cost for item in power_tiers[upper])
        for lower, upper in zip(ordered_tiers, ordered_tiers[1:])
    ):
        raise RuntimeError("Cyberware prices and Humanity do not scale with power tier")
    character = Character(
        "Smoke Agent",
        starver_infection_days=2,
        installed_cyberware=["smart_eye", "tactical_coprocessor"],
    )
    state = GameState(characters=[character], selected_agent_names=[character.name])
    with TemporaryDirectory(prefix="cybercity-smoke-") as temporary:
        path = Path(temporary) / "campaign.json"
        saved = SaveSystem.save_game(state, path)
        if not saved.ok:
            raise RuntimeError(saved.message)
        restored, loaded = SaveSystem.load_game(path)
        if (
            not loaded.ok
            or restored is None
            or restored.characters[0].starver_infection_days != 2
            or restored.characters[0].installed_cyberware != ["smart_eye", "tactical_coprocessor"]
            or restored.characters[0].humanity != 1
        ):
            raise RuntimeError("Packaged campaign save/load roundtrip failed")
        restored.characters[0].starver_infection_days = 1
        replaced = SaveSystem.save_game(restored, path)
        overwritten, reloaded = SaveSystem.load_game(path)
        if (
            not replaced.ok or not reloaded.ok or overwritten is None
            or overwritten.characters[0].starver_infection_days != 1
        ):
            raise RuntimeError("Packaged campaign could not replace an existing save")
        invalid = path.with_name("invalid.json")
        invalid.write_text("{", encoding="utf-8")
        unreadable, failure = SaveSystem.load_game(invalid)
        if unreadable is not None or failure.ok or invalid.read_text(encoding="utf-8") != "{":
            raise RuntimeError("Packaged campaign did not safely reject a malformed save")
    entry = next(entry for entry in entries if entry.filename == "city_industrial_dockside_terminal.png")
    battle = simulate_encounter(theme="corp_37_robot", level=2, risk=2, count=2, seed=0,
                                policy="objective_counterplay", map_path=entry.path, max_turns=60)
    if battle["outcome"] not in {"victory", "defeat"} or not battle["geometry_checked"]:
        raise RuntimeError("Packaged reference battle did not reach a legal terminal outcome")
    return {"status": "ok", "manual_maps": len(entries), "mp3_tracks": len(music),
            "story_objectives_preserved": len(STORY_MISSIONS),
            "save_roundtrip": True, "cyberware_roundtrip": True,
            "save_replacement": True, "malformed_save_rejected": True,
            "cyberware_atlas": cyberware_atlas.name,
            "cyberware_zones": sorted(expected_zones),
            "cyberware_choices_per_zone": choices_per_zone,
            "cyberware_power_tiers": ordered_tiers,
            "cyberware_economy": True,
            "battle": battle, "game_window_opened": False,
            "bundled_godot": Path(bundled_godot).name if bundled_godot else None,
            "bundled_tactical_headless_startup": bool(bundled_godot)}
