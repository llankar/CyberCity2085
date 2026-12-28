"""Export the checked-out LFS files as ordinary files, verified against Git LFS."""

import argparse
import hashlib
import json
import shutil
import subprocess
from pathlib import Path


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], encoding="utf-8")


def verify(path, entry):
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if path.stat().st_size != entry["size"] or digest != entry["oid"]:
        raise ValueError(f"Taille ou empreinte incorrecte : {path}")


def export(root, destination):
    revision = git(root, "rev-parse", "HEAD").strip()
    entries = json.loads(git(root, "lfs", "ls-files", "--json", revision))["files"]
    snapshot = destination / revision
    staging = destination / f"{revision}.partial"
    if snapshot.exists():
        raise FileExistsError(snapshot)
    staging.mkdir(parents=True, exist_ok=False)
    for entry in entries:
        relative = Path(entry["name"])
        source = (root / relative).resolve()
        if relative.is_absolute() or ".." in relative.parts or not source.is_relative_to(root):
            raise ValueError(f"Chemin hors dépôt : {relative}")
        target = staging / "files" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        verify(target, entry)
    manifest = {
        "revision": revision,
        "files": [
            {key: entry[key] for key in ("name", "size", "oid")} for entry in entries
        ],
    }
    (staging / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    staging.rename(snapshot)
    print(f"{len(entries)} fichiers vérifiés, {sum(e['size'] for e in entries)} octets. {snapshot}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    repository = Path(__file__).resolve().parents[1]
    destination = args.destination.resolve()
    if destination.is_relative_to(repository):
        parser.error("Choisir un dossier distinct du dépôt Git.")
    export(repository, destination)
