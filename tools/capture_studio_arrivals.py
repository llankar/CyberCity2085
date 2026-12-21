"""Render three GPU samples per map from the technical arrival matrix."""
import argparse
import csv
import hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import tempfile

from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, find_godot_executable


def capture(engine, source, output, row):
    key = row["map_key"]
    target = output / (key + ".png")
    handoff = source / (key + ".json")
    with tempfile.TemporaryDirectory(dir=output) as temp:
        shot = Path(temp) / "strip.png"
        ok, log = render(engine, handoff, shot, row["lead"])
        if ok:
            shot.replace(target)
    target.with_suffix(".log").write_text(log, encoding="utf-8")
    return key, row["lead"], "CAPTURED" if ok else "FAIL", "NOT VERIFIED"


def render(engine, handoff, target, lead):
    command = [engine, "--path", str(GODOT_COMBAT_PROJECT_DIR.resolve()),
               "--audio-driver", "Dummy", "--quit-after", "200", "--resolution", "1920x1080",
               "--script", "res://tests/studio_arrival_review.gd", "--",
               str(handoff), str(target), "--strip"]
    try:
        proc = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=150)
        log = proc.stdout + proc.stderr
        ok = (proc.returncode == 0 and "ARRIVAL_RETURN" in log.splitlines()
              and "ARRIVAL_LEAD " + lead in log.splitlines()
              and "SCRIPT ERROR" not in log and "SHADER ERROR" not in log
              and target.is_file() and target.stat().st_size > 0)
    except subprocess.TimeoutExpired as exc:
        log, ok = str(exc), False
    return ok, log


REVIEWS = Path(__file__).resolve().parents[1] / "tools/studio_data/cinematic_arrival_review.csv"


def frame_notes(path):
    """A still review never grants motion approval."""
    notes = {}
    with path.open(encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            key = row["map_key"]
            if key in notes or row["review"] not in {"REWORK", "MOTION_PENDING"}:
                raise ValueError(f"Invalid frame review for {key}")
            notes[key] = row
    return notes


def gallery(output, reviews=REVIEWS):
    """Keep the contact sheets browsable offline, including failed entries."""
    from html import escape
    from urllib.parse import quote

    with (output / "captures.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    notes = frame_notes(reviews)
    cards = []
    for number, row in enumerate(rows, 1):
        key = row["map_key"]
        title = escape(key.replace("-", " ").title())
        link = quote(key + ".png", safe="")
        shot = (f'<a href="{link}"><img loading="lazy" alt="{title}" src="{link}" '
                'width="1344" height="252"></a>' if row["capture"] == "CAPTURED"
                else "<p>Capture manquante</p>")
        note = notes.get(key)
        caption = "Images à examiner"
        if note and row["capture"] == "CAPTURED" and note["lead"] == row["lead"]:
            path = output / (key + ".png")
            if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == note["strip_sha256"]:
                label = "À reprendre" if note["review"] == "REWORK" else "Mouvement à examiner"
                caption = label + " · " + escape(note["note"])
        cards.append(f'<article><h2><i>{number:03}</i> {title} <b>{escape(row["lead"].title())}</b></h2>'
                     f'{shot}<p>{caption}</p></article>')
    page = """<!doctype html><html lang="fr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CyberCity 2085 · Arrivées</title>
<style>
body{background:#0b0f18;color:#eee;font:16px system-ui;margin:auto;max-width:1344px;padding:2vw}
header{background:#0b0f18f5;padding:12px 0;position:sticky;top:0;border-bottom:1px solid #42506a}
h1{font-size:clamp(20px,3vw,34px);margin:0 0 10px}p,small,i{color:#a1b4cb}
input{font:inherit;background:#18243a;color:white;border:1px solid #547195;padding:8px;width:55%}
h2{font-size:16px;margin:32px 0 10px}i,b{font:14px monospace}b{color:#70edda;float:right}
img{width:100%;height:auto;display:block}small{margin-left:12px}
</style><header><h1>CyberCity 2085 · Arrivées</h1>
<input type="search" aria-label="Filtrer" placeholder="Carte, agent ou observation"><small></small></header>
<p>Étude de cadrage à 0,54 s, 2,10 s et 3,70 s. Validation artistique en cours.</p>
""" + "\n".join(cards) + """
<script>
const input=document.querySelector('input'), cards=document.querySelectorAll('article')
function filter(){
  let count=0
  for (const card of cards){
    card.hidden=!card.textContent.toLowerCase().includes(input.value.toLowerCase().trim())
    if (!card.hidden) count++
  }
  document.querySelector('small').textContent=count+' / '+cards.length
}
input.oninput=filter
filter()
</script></html>"""
    (output / "index.html").write_text(page, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory produced by verify_studio_arrivals")
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--only", nargs="+")
    args = parser.parse_args()
    engine = find_godot_executable()
    if not engine:
        parser.error("Godot is required")
    source, output = args.source.resolve(), args.output.resolve()
    with (source / "results.csv").open(encoding="utf-8-sig") as file:
        rows = [r for r in csv.DictReader(file) if not args.only or r["map_key"] in args.only]
    if not rows or (args.only and len(rows) != len(set(args.only))):
        parser.error("Unknown map key")
    if any(not r["map_key"] or Path(r["map_key"]).name != r["map_key"] for r in rows):
        parser.error("Expected a map key without path separators")
    output.mkdir(parents=True, exist_ok=True)
    with (output / "captures.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("map_key", "lead", "capture", "art"))
        failed = 0
        with ThreadPoolExecutor(max_workers=args.workers) as pool:
            for index, result in enumerate(pool.map(lambda row: capture(engine, source, output, row), rows), 1):
                writer.writerow(result)
                file.flush()
                failed += result[2] == "FAIL"
                print(index, *result[:3], flush=True)
    gallery(output)
    return int(failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())
