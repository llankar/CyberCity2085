"""Audit the real Arcade -> handoff mapping separately from artistic acceptance."""
import argparse
import csv
from pathlib import Path

from game.character import Character
from game.combat.godot_bridge import GODOT_COMBAT_PROJECT_DIR, _agent_payload
from game.management.equipment import equip_starter_loadout
from tools.studio_portrait_coverage import portrait_groups


def blender_master(studio_root, profile):
    if profile in {"male48","male50"}:
        folder = studio_root / "studio-tools" / "pilot431"
    elif profile == "male46":
        folder = studio_root / "studio-tools" / "pilot430"
    elif profile == "male45":
        folder = studio_root / "studio-tools" / "pilot429"
    elif profile in {"male43", "male44", "female29"}:
        folder = studio_root / "studio-tools" / "pilot428"
    else:
        folder = studio_root / ("studio-cast" if profile == "wraith-7" else "longshot-studio")
    return folder / (profile.capitalize() + ".blend")


def inventory(studio_root):
    for portrait, members in sorted(portrait_groups().items()):
        for member in members:
            character = Character(member.name, role=member.role, sex=member.sex)
            equip_starter_loadout(character.loadout, character.role)
            handoff = _agent_payload(character)
            if Path(handoff['portrait_path']).stem != portrait:
                raise ValueError(f'Arcade and handoff disagree for {member}')
            profile = handoff['studio_profile']
            slug = 'wraith' if profile == 'wraith-7' else profile
            assets = []
            if profile:
                assets = [blender_master(studio_root, profile),
                          GODOT_COMBAT_PROJECT_DIR / 'cinematics' / (slug+'_studio.glb'),
                          GODOT_COMBAT_PROJECT_DIR / 'scenes' / (slug+'_studio.tscn')]
            present = bool(assets) and all(f.is_file() and f.stat().st_size for f in assets)
            yield dict(portrait=portrait, role=member.role, example=member.name,
                       primary=handoff['primary_visual'], sidearm=handoff['sidearm_visual'],
                       profile=profile or 'fallback', inventoried='DONE',
                       model='DONE' if present else 'TODO', dialogue='TODO', tactical='TODO')


def write_inventory(path, studio_root):
    rows = list(inventory(studio_root))
    # Do not silently erase manual verdicts when refreshing the inventory.
    if path.exists():
        with path.open(encoding='utf8') as stream:
            previous = {(r['portrait'],r['role'],r['example'],r['primary'],r['sidearm'],r['profile']):r
                        for r in csv.DictReader(stream)}
        for row in rows:
            key = tuple(row[k] for k in ('portrait','role','example','primary','sidearm','profile'))
            if key in previous and row['model'] == 'DONE':
                for field in ('dialogue','tactical'):
                    row[field] = previous[key][field]
    with path.open('w', newline='', encoding='utf8') as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--studio-root', type=Path, default=Path('E:/CyberCity2085-3d-runtime'))
    args = parser.parse_args()
    write_inventory(args.path, args.studio_root)
