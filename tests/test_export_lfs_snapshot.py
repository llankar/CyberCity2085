import hashlib
import json

import pytest

from tools import export_lfs_snapshot as snapshots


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
