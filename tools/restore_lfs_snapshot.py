"""Verify or restore this checkout's media from a Synology snapshot."""

import argparse
import json
import shutil
from pathlib import Path

from tools.export_lfs_snapshot import git, verify


def checked_path(root, name):
    relative = Path(name)
    path = (root / relative).resolve()
    if relative.is_absolute() or ".." in relative.parts or not path.is_relative_to(root):
        raise ValueError(f"Chemin hors dossier : {name}")
    return path


def restore(root, snapshot, check_only=False):
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
    entries = json.loads(git(root, "lfs", "ls-files", "--json", "HEAD"))["files"]
    expected = [{key: entry[key] for key in ("name", "size", "oid")} for entry in entries]
    if sorted(manifest["files"], key=lambda entry: entry["name"]) != sorted(
        expected, key=lambda entry: entry["name"]
    ):
        raise ValueError("Le contenu du miroir ne correspond pas au checkout.")

    pending = []
    for entry in expected:
        name = entry["name"]
        source = checked_path((snapshot / "files").resolve(), name)
        verify(source, entry)
        if check_only:
            continue
        target = checked_path(root, name)
        if target.is_file() and target.stat().st_size <= 1024:
            pointer = (
                "version https://git-lfs.github.com/spec/v1\n"
                f"oid sha256:{entry['oid']}\n"
                f"size {entry['size']}\n"
            ).encode("ascii")
            if target.read_bytes().replace(b"\r\n", b"\n") == pointer:
                pending.append((source, target, entry))
                continue
        verify(target, entry)
    for source, target, entry in pending:
        temporary = target.with_name(target.name + ".restore-partial")
        with temporary.open("xb") as stream, source.open("rb") as media:
            shutil.copyfileobj(media, stream)
        verify(temporary, entry)
        temporary.replace(target)
    return len(expected), len(pending)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    checked, restored = restore(Path.cwd().resolve(), args.snapshot.resolve(), args.check)
    print(f"{checked} fichiers verifies, {restored} pointeurs remplaces.")
