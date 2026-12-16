"""Exercise fresh Godot mission handoffs for each Arcade map, including aliases."""
import argparse
import csv
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from unittest.mock import patch

from game.battle_maps import build_battle_map_catalog
from game.character import Character
from game.combat.godot_bridge import (
    GODOT_COMBAT_PROJECT_DIR, find_godot_executable, resolve_3d_map,
    write_godot_combat_handoff,
)
from game.gamestate import GameState
from game.mission_templates import MissionTemplate


def studio_deployment():
    squad = [Character(name, role=role) for name, role in (
        ("Rook", "samurai"), ("Longshot", "sniper"), ("Oracle", "psi"),
        ("Null", "psi"), ("Wraith-7", "robot"),
    )]
    state = GameState(characters=squad, selected_agent_names=[c.name for c in squad])
    mission = MissionTemplate(
        id="studio_native", title="Neon Breach", objective_text="Extract the witness.",
        target_faction="Corp 37", district="Chrome Warrens", district_pressure={},
        starting_enemy_count=2, risk_level=3, objective_type="extract",
    )
    return state, mission


def prepare(path, entry):
    state, mission = studio_deployment()
    with patch("game.combat.godot_bridge.select_battle_map_entry", return_value=entry):
        return write_godot_combat_handoff(state, mission, handoff_path=path)


def playback_complete(lines, key, lead):
    """Match the real scene lifecycle to the probe's actor and return."""
    events = [line for line in lines if line.startswith(
        ("ARRIVAL_STARTED ", "ARRIVAL_LEAD ", "ARRIVAL_FINISHED ", "PLAYBACK_RETURN ", "BOARD_REVEALED"))]
    if len(events) != 5 or events[-1] != "BOARD_REVEALED":
        return False
    start, actor, finish, end = events[:4]
    if start != f"ARRIVAL_STARTED {key} {lead}" or actor != f"ARRIVAL_LEAD {lead}":
        return False
    if not finish.startswith("ARRIVAL_FINISHED ") or not end.startswith("PLAYBACK_RETURN 101 "):
        return False
    try:
        # 4.2 seconds with one 24 Hz tick of slack at the transition.
        distance = float(end.removeprefix("PLAYBACK_RETURN 101 "))
        return (math.isfinite(distance) and distance > 0
                and 4.2 <= float(finish.split(" ", 1)[1]) <= 4.2 + 1/24 + 1e-6)
    except ValueError:
        return False


def motion_complete(actor):
    """Check the six stops and both impact recoveries emitted by studio_native_cast.gd."""
    planted = [e[2:] for e in actor if e[0] == "PLANTED"]
    stops = [e[2:] for e in actor if e[0] == "ROUTE_STOP"]
    impacts = [e[2:] for e in actor if e[0] == "IMPACT"]
    try:
        if len(planted) != 1 or len(planted[0]) != 1 or not 0 <= float(planted[0][0]) <= .002:
            return False
        if [s[:2] for s in stops] != [[turn, fps] for turn in ("1", "-1") for fps in ("0", "30", "60")]:
            return False
        for _, _, drift, peak, slip, heading, state in stops:
            if state != "Idle" or not all(0 <= float(v) <= .002 for v in (drift, slip)):
                return False
            if not all(math.isfinite(float(v)) for v in (peak, heading)):
                return False
        if [e[:2] for e in impacts] != [["true", "CoverStudy"], ["false", "Idle"]]:
            return False
        for _, _, excursion, residual in impacts:
            if not .025 <= float(excursion) < math.inf or not 0 <= float(residual) <= .04:
                return False
    except ValueError:
        return False
    return True


def tactical_complete(lines):
    """Keep the per-actor evidence tied to the actual return to play."""
    if any(lines.count(event) != 1 for event in ("BOARD_REVEALED", "MAP true 5", "NATIVE_CAST_PASS")):
        return False
    start, end = lines.index("MAP true 5"), lines.index("NATIVE_CAST_PASS")
    if not lines.index("BOARD_REVEALED") < start < end:
        return False
    events = [line.split() for line in lines[start+1:end]]
    for i, name in enumerate(("rook", "longshot", "oracle", "null", "wraith-7")):
        actor = [e for e in events if len(e) >= 2 and e[1] == f"p{i}"]
        picks = [e for e in actor if e[0] == "CAST"]
        if len(picks) != 1 or picks[0][2:3] != [name] or "pick=true" not in picks[0]:
            return False
        if not motion_complete(actor):
            return False
        if any(actor.count([event, f"p{i}"]) != 1 for event in ("MOVE_RETURN", "COVER_RETURN")):
            return False
        if actor.count(["COAT_RETURN", f"p{i}"]) != int(name != "wraith-7"):
            return False
    return True


def assess(key, model, log, code):
    lines = log.splitlines()
    native = any(f"Combat renderer: native 3D | map: {key} | GLB: " in line
                 and line.rstrip().endswith("/" + model) for line in lines)
    clean = code == 0 and "SCRIPT ERROR" not in log and "SHADER ERROR" not in log
    leads = [line.removeprefix("ARRIVAL_LEAD ") for line in lines
             if line.startswith("ARRIVAL_LEAD ")]
    lead = leads[0] if len(leads) == 1 else ""
    returned = (clean and native and "CAST_PRESENT 5" in lines
                and lines.count("ARRIVAL_FLOOR_RAYS 404") == 1
                and lead in {"rook", "longshot", "oracle", "null", "wraith-7"}
                and playback_complete(lines, key, lead))
    tactical = returned and tactical_complete(lines)
    return (key, model, "PASS" if native else "FAIL",
            "PASS" if returned else "FAIL", "NOT VERIFIED", lead, "PASS" if tactical else "FAIL")


def run(engine, directory, entry):
    path = directory / (entry.key + ".json")
    model = Path(resolve_3d_map(entry.path) or "").name
    command = [engine, "--headless", "--audio-driver", "Dummy", "--fixed-fps", "24",
               "--quit-after", "200", "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
               "--script", "res://tests/studio_arrival_playback.gd", "--",
               str(path.resolve()), "--review-arrival", "--check-cast", "--check-border", "--verify-tactical"]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=150)
        log, code = proc.stdout + proc.stderr, proc.returncode
    except subprocess.TimeoutExpired as exc:
        log, code = str(exc), 1
    path.with_suffix(".log").write_text(log, encoding="utf-8")
    return assess(entry.key, model, log, code)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--only", nargs="+")
    args = parser.parse_args()
    engine = find_godot_executable()
    if not engine:
        parser.error("Godot is required")
    entries = [e for e in build_battle_map_catalog() if not args.only or e.key in args.only]
    if not entries or (args.only and len(entries) != len(set(args.only))):
        parser.error("Unknown map key")
    directory = args.directory
    directory.mkdir(exist_ok=True, parents=True)
    # The resolver patch is process-global. Prepare sequentially before launching workers.
    for entry in entries:
        prepare(directory / (entry.key + ".json"), entry)
    failed = 0
    with (directory / "results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("map_key", "model", "native", "cast_playback_return", "art", "lead",
                         "cast_pick_move_return"))
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            rows = pool.map(lambda e: run(engine, directory, e), entries)
            for i, row in enumerate(rows, 1):
                writer.writerow(row)
                file.flush()
                if row[6] != "PASS":
                    failed += 1
                print(i, row[0], row[2:4], row[6], flush=True)
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
