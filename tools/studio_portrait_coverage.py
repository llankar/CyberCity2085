"""List every recruit portrait once, including generated callsigns after pool exhaustion."""
import argparse
import csv
from html import escape
from itertools import chain
from pathlib import Path
from types import SimpleNamespace

from game.combat.godot_bridge import STUDIO_PORTRAITS
from game.recruitment import ROLE_NAME_POOLS
from game.ui.portraits import (
    AGENT_PORTRAIT_COUNT, PORTRAIT_DIR, ROBOT_PORTRAIT_IDS, portrait_path_for_character,
)


def portrait_groups():
    groups = {}
    for role, names in ROLE_NAME_POOLS.items():
        for sex in (("",) if role == "robot" else ("male", "female")):
            family = "robot" if not sex else f"agent_{sex}"
            indices = ROBOT_PORTRAIT_IDS if not sex else range(1, AGENT_PORTRAIT_COUNT + 1)
            expected = {f"{family}_{n:02}" for n in indices}
            missing = expected.copy()
            # Retain all named combinations and one reproducible generated
            # example per remaining portrait for this role.
            generated = (f"{role.title()}-{n}" for n in range(len(names)+1, 10001))
            for name in chain(names, generated):
                if name not in names and not missing:
                    break
                member = SimpleNamespace(name=name, role=role, sex=sex)
                key = Path(portrait_path_for_character(member)).stem
                if key not in expected or not (Path(PORTRAIT_DIR) / f"{key}.png").is_file():
                    raise ValueError(f"Unexpected or missing Arcade portrait for {member}: {key}")
                if name in names or key in missing:
                    groups.setdefault(key, []).append(member)
                missing.discard(key)
            if missing:
                raise ValueError(f"No {role} example for {sorted(missing)}")
    return groups


def write_review(folder):
    groups = portrait_groups()
    folder.mkdir(parents=True, exist_ok=True)
    cards = []
    with (folder / "profiles.csv").open("w", newline="", encoding="utf-8-sig") as file:
        rows = csv.writer(file)
        rows.writerow(["portrait", "role", "example", "sex", "studio_profile"])
        for key, members in sorted(groups.items()):
            profile = STUDIO_PORTRAITS.get(key, ("", ""))[0]
            for m in members:
                rows.writerow([key, m.role, m.name, m.sex, profile])
            names = [m.name for m in members if m.name in ROLE_NAME_POOLS[m.role]]
            label = ", ".join(names) or "Recrutement généré"
            url = (Path(PORTRAIT_DIR) / f"{key}.png").resolve().as_uri()
            cards.append(f'<article><img loading="lazy" src="{url}" alt="{key}">'
                         f'<b>{key}</b>{escape(label)}<small>{profile or "Modèle à créer"}</small></article>')
    (folder / "portraits.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>CyberCity 2085 — Casting</title>'
        '<style>body{background:#101622;color:#eee;font:16px system-ui;margin:3%}'
        'main{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:26px}'
        'img{width:100%;aspect-ratio:1;object-fit:contain}b,small{display:block;color:#71dad6;margin:6px 0}</style>'
        f'<h1>CyberCity 2085 · {len(groups)} portraits de recrutement</h1>'
        '<p>Les noms correspondent aux variantes de recrutement possibles.</p><main>'
        + "".join(cards) + "</main>", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    write_review(parser.parse_args().folder)
