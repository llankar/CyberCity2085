import hashlib
import json

import pytest

from tools import export_lfs_snapshot as snapshots
from tools import restore_lfs_snapshot


@pytest.mark.parametrize("valid", [True, False])
def test_snapshot_is_published_only_after_verification(tmp_path, monkeypatch, valid):
    root = tmp_path / "repo"
    root.mkdir()
    payload = b"example asset"
    (root / "asset with spaces.bin").write_bytes(payload if valid else b"wrong content")
    entry = {
        "name": "asset with spaces.bin",
        "oid": hashlib.sha256(payload).hexdigest(),
        "size": len(payload),
    }

    def fake_git(root, command, *args):
        return "example-revision\n" if command == "rev-parse" else json.dumps({"files": [entry]})

    monkeypatch.setattr(snapshots, "git", fake_git)
    destination = tmp_path / "archive"
    snapshot = destination / "example-revision"
    if valid:
        snapshots.export(root, destination)
        assert (snapshot / "files" / entry["name"]).read_bytes() == payload
        assert json.loads((snapshot / "manifest.json").read_text())["files"] == [entry]
    else:
        with pytest.raises(ValueError, match="empreinte"):
            snapshots.export(root, destination)
        assert not snapshot.exists()


@pytest.mark.parametrize("local_edit", [False, True])
def test_restore_preserves_local_edits(tmp_path, monkeypatch, local_edit):
    root = tmp_path / "repo"
    root.mkdir()
    snapshot = tmp_path / "archive"
    (snapshot / "files").mkdir(parents=True)
    payload = b"example asset"
    oid = hashlib.sha256(payload).hexdigest()
    entry = {"name": "a.bin", "oid": oid, "size": len(payload)}
    manifest = json.dumps({"files": [entry]})
    (snapshot / "manifest.json").write_text(manifest, encoding="utf-8")
    (snapshot / "files" / "a.bin").write_bytes(payload)
    monkeypatch.setattr(restore_lfs_snapshot, "git", lambda *args: manifest)
    target = root / "a.bin"
    pointer = f"version https://git-lfs.github.com/spec/v1\noid sha256:{oid}\nsize {len(payload)}\n"
    target.write_text("local edit" if local_edit else pointer, encoding="ascii")

    assert restore_lfs_snapshot.restore(root, snapshot, check_only=True) == (1, 0)
    if local_edit:
        with pytest.raises(ValueError, match="empreinte"):
            restore_lfs_snapshot.restore(root, snapshot)
        assert target.read_text() == "local edit"
    else:
        assert restore_lfs_snapshot.restore(root, snapshot) == (1, 1)
        assert target.read_bytes() == payload
