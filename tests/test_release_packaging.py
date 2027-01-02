from pathlib import Path
import json
import subprocess
import sys
import pytest

from game import runtime


ROOT = Path(__file__).resolve().parents[1]


def test_catalogue_source_can_be_relocated(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "experiments" / "2d_to_3d"))
    from catalogue_test_assets import LEGACY_LAB, catalogue_environment

    original = catalogue_environment("city_interior_server_room")
    relocated = catalogue_environment("city_interior_server_room", lab_root=tmp_path)
    assert relocated == tmp_path / original.relative_to(LEGACY_LAB)


def test_tactical_scene_starts_without_godot_editor_cache(tmp_path):
    from shutil import copy2

    from game.combat.godot_bridge import find_godot_executable
    from game.release_smoke import check_bundled_tactical_startup
    from tools.packaging_helpers import godot_runtime_data

    executable = find_godot_executable()
    if not executable:
        pytest.skip("Godot executable unavailable")
    source = ROOT / "godot" / "combat_missions_ui"
    for path, destination in godot_runtime_data(source):
        folder = tmp_path / "godot" / destination
        folder.mkdir(parents=True, exist_ok=True)
        copy2(path, folder)
    project = tmp_path / "godot" / source.name
    assert not (project / ".godot").exists()
    check_bundled_tactical_startup(executable, project)


@pytest.mark.parametrize("interactive", [False, True], ids=["headless", "production-gpu"])
def test_staged_studio_handoff(monkeypatch, tmp_path, interactive):
    """Exercise a portable scene, installed map and cast without the editor cache."""
    import os
    from shutil import copy2
    from tempfile import TemporaryDirectory

    from game.battle_maps import build_battle_map_catalog
    from game.combat.godot_bridge import build_godot_combat_command, resolve_3d_map
    from tools.packaging_helpers import godot_executable_data, godot_runtime_data
    from game.ui.portraits import _portrait_exists, portrait_path_for_character
    from tools.verify_studio_arrivals import assess, prepare, studio_deployment

    if not os.environ.get("CYBERCITY_PACKAGE_GODOT"):
        pytest.skip("Set CYBERCITY_PACKAGE_GODOT to test the standalone Windows runtime")
    if interactive and os.environ.get("CYBERCITY_TEST_STUDIO_GPU") != "1":
        pytest.skip("requires GPU display")
    monkeypatch.syspath_prepend(str(ROOT / "experiments" / "2d_to_3d"))
    import portable_catalogue as catalogue

    if not catalogue.LAB.is_dir():
        pytest.skip("Portable catalogue sources unavailable")
    entry = next(e for e in build_battle_map_catalog() if e.filename == "cybercity_inner_08_police_records.png")
    stem = Path(entry.filename).stem
    maps, assets = catalogue.portable_catalogue()
    model = maps[stem]
    source = ROOT / "godot" / "combat_missions_ui"
    with TemporaryDirectory(dir=catalogue.LAB, prefix="cast-smoke-") as directory:
        stage = Path(directory) / "game"
        catalogue.stage_portable_catalogue(stage, {stem: model}, {model: assets[model]})
        (binary, folder), = godot_executable_data()
        (stage / folder).mkdir(parents=True)
        engine = copy2(binary, stage / folder)
        for path, dest in godot_runtime_data(source):
            target = stage / "godot" / dest
            target.mkdir(parents=True, exist_ok=True)
            copy2(path, target)
        project = stage / "godot" / source.name
        assert not (project / ".godot").exists() and not (project / "tests").exists()
        for asset in (Path(entry.path), Path(entry.path).with_suffix(".walls.json")):
            (stage / asset.parent).mkdir(parents=True, exist_ok=True)
            copy2(ROOT / asset, stage / asset)
        with monkeypatch.context() as source_environment:
            source_environment.chdir(ROOT)
            _portrait_exists.cache_clear()
            state, _ = studio_deployment()
            portraits = [Path(portrait_path_for_character(member)) for member in state.characters]
        # Portrait availability determines studio identity during the handoff.
        # Stage the portraits before resolving the roster, as in the actual bundle.
        for portrait in portraits:
            assert not portrait.is_absolute() and ".." not in portrait.parts
            (stage / portrait.parent).mkdir(parents=True, exist_ok=True)
            copy2(ROOT / portrait, stage / portrait)
        try:
            with monkeypatch.context() as installed:
                installed.chdir(stage)
                installed.setattr(sys, "frozen", True, raising=False)
                _portrait_exists.cache_clear()
                assert resolve_3d_map(entry.path) == model
                handoff = prepare(stage / "mission.json", entry)
        finally:
            _portrait_exists.cache_clear()
        data = json.loads(handoff.read_text(encoding="utf-8"))
        assert data["map"]["model_3d"] == model and data["map"]["geometry"]
        assert Path(data["asset_base_dir"]) == stage
        assert [Path(agent["portrait_path"]) for agent in data["squad"]] == portraits
        assert [agent["studio_profile"] for agent in data["squad"]] == [
            "rook", "longshot", "oracle", "null", "wraith-7",
        ]
        if not interactive:
            # The headless verifier inspects the StudioCarry driver.
            # The GPU run retains the campaign handoff and Tripo routing.
            for agent in data["squad"]:
                agent["visual_asset"] = "robot_combat" if agent["studio_profile"] == "wraith-7" else ""
        data["audio"] = {"enabled": False}
        handoff.write_text(json.dumps(data), encoding="utf-8")
        log_file = stage / "godot.log"
        if interactive:
            from PIL import Image, ImageChops

            # Run the shipped main scene through the campaign command line.
            # Only the clock, recorder, log and exit are controlled by the test.
            command = build_godot_combat_command(handoff, executable=str(engine), project_dir=project)
            command[1:1] = ["--fixed-fps", "24", "--quit-after", "116",
                            "--write-movie", str(stage / "film.png"), "--log-file", str(log_file)]
            result = subprocess.run(command, cwd=stage, capture_output=True, timeout=240)
            log = log_file.read_text(encoding="utf-8", errors="replace")
            copy2(log_file, tmp_path / "production.log")
            assert result.returncode == 0 and "SCRIPT ERROR" not in log and "SHADER ERROR" not in log, log
            assert f"Combat renderer: native 3D | map: {entry.key} | GLB: {model}" in log.splitlines(), log
            assert log.count("ARRIVAL_FINISHED ") == 1 and "TACTICAL COMBAT UI READY" in log, log
            frames = sorted(stage.glob("film*.png"))
            assert len(frames) == 116
            samples = []
            for number in (16, 82, 112):
                copy2(frames[number], tmp_path / f"production-{number}.png")
                with Image.open(frames[number]) as frame:
                    assert frame.size == (1280, 720)
                    samples.append(frame.convert("RGB"))
            for first, last in zip(samples, samples[1:]):
                delta = ImageChops.difference(first, last).convert("L")
                assert sum(delta.histogram()[20:]) > 120000
            return
        (project / "tests").mkdir()
        for probe in ("studio_arrival_playback.gd", "studio_native_cast.gd"):
            copy2(source / "tests" / probe, project / "tests")
        result = subprocess.run(
            [engine, "--headless", "--audio-driver", "Dummy", "--fixed-fps", "24",
             "--path", str(project), "--quit-after", "200", "--log-file", str(log_file),
             "--script", "res://tests/studio_arrival_playback.gd", "--", str(handoff),
             "--review-arrival", "--check-cast", "--check-border", "--verify-tactical"],
            cwd=stage, capture_output=True, timeout=150,
        )
        log = log_file.read_text(encoding="utf-8", errors="replace")
        assert f"Combat renderer: native 3D | map: {entry.key} | GLB: {model}" in log.splitlines(), log
        assert assess(entry.key, Path(model).name, log, result.returncode)[6] == "PASS", log


def test_frozen_game_resolves_its_bundled_godot(tmp_path, monkeypatch):
    from game.combat import godot_bridge
    from tools.packaging_helpers import godot_executable_data

    executable = tmp_path / "bin" / "godot" / "Godot.exe"
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setenv("CYBERCITY_PACKAGE_GODOT", str(executable))
    assert godot_executable_data() == [(str(executable), "bin/godot")]
    monkeypatch.setattr(godot_bridge.sys, "frozen", True, raising=False)
    monkeypatch.setattr(godot_bridge.sys, "executable", str(tmp_path / "CyberCity2085.exe"))
    assert godot_bridge.find_godot_executable() == str(executable)


@pytest.mark.parametrize("stderr, expected", [
    ("Graphics driver initialization failed", "Graphics driver initialization failed"),
    ("", "No log or process output captured."),
])
def test_startup_smoke_preserves_exit_details_without_godot_log(tmp_path, monkeypatch, stderr, expected):
    from game import release_smoke

    def launch(command, **options):
        assert options["capture_output"]
        return subprocess.CompletedProcess(command, 7, "", stderr)

    monkeypatch.setattr(release_smoke.subprocess, "run", launch)
    project = tmp_path / "godot" / "combat"
    with pytest.raises(RuntimeError, match="exit code 7") as exc:
        release_smoke.check_bundled_tactical_startup("Godot.exe", project)
    assert expected in str(exc.value)


def test_frozen_windows_smoke_rejects_missing_bundled_godot(tmp_path, monkeypatch):
    from game import release_smoke

    monkeypatch.chdir(ROOT)
    monkeypatch.setattr(sys, "platform", "win32")
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", str(tmp_path / "CyberCity2085.exe"))
    with pytest.raises(RuntimeError, match="Missing bundled Windows Godot executable"):
        release_smoke.run_smoke()


def test_release_spec_bundles_required_runtime_directories():
    spec = (ROOT / "CyberCity2085.spec").read_text(encoding="utf-8")
    for required in ('root / "assets"', 'root / "scenes"', 'root / "godot"'):
        assert required in spec
    assert 'name="CyberCity2085"' in spec
    assert 'contents_directory="."' in spec


def test_bundled_deployment_art_smoke_detects_missing_and_invalid_images(tmp_path):
    from shutil import copy2

    from game.release_smoke import check_bundled_deployment_art
    from game.ui.deployment_art import DEBRIEF_SAFEHOUSE, DEPLOYMENT_ART, TITLE_SKYLINE

    with pytest.raises(RuntimeError, match="deployment_badlands.jpg"):
        check_bundled_deployment_art(tmp_path)
    for asset in (*DEPLOYMENT_ART.values(), TITLE_SKYLINE, DEBRIEF_SAFEHOUSE):
        destination = tmp_path / asset
        destination.parent.mkdir(parents=True, exist_ok=True)
        copy2(ROOT / asset, destination)
    check_bundled_deployment_art(tmp_path)
    (tmp_path / DEPLOYMENT_ART["city"]).write_bytes(b"not a JPEG")
    with pytest.raises(RuntimeError, match="deployment_city.jpg"):
        check_bundled_deployment_art(tmp_path)
    copy2(ROOT / DEPLOYMENT_ART["city"], tmp_path / DEPLOYMENT_ART["city"])
    (tmp_path / DEBRIEF_SAFEHOUSE).unlink()
    with pytest.raises(RuntimeError, match="debrief_safehouse.jpg"):
        check_bundled_deployment_art(tmp_path)


def test_windows_build_creates_a_single_autonomous_installer_by_default():
    script = (ROOT / "tools/build_windows.ps1").read_text(encoding="utf-8")
    installer = (ROOT / "installer/CyberCity2085.iss").read_text(encoding="utf-8")
    assert "[switch]$Skip3DMaps" in script
    assert script.count("git rev-parse --short=8 HEAD") == 1
    assert script.index("git rev-parse --short=8 HEAD") < script.index("python -m PyInstaller")
    assert script.index('portable_catalogue.py') < script.index('$SmokeProcess =')
    assert script.index("--check") < script.index("python -m PyInstaller")
    assert 'Join-Path $MapStage "maps_3d.json") -Destination $Distribution' in script
    assert "CyberCity2085-Setup.exe" in script
    assert "Inno Setup 6 is required" in script
    assert script.index("Inno Setup 6 is required") < script.index("python -m PyInstaller")
    assert "recursesubdirs createallsubdirs" in installer
    assert r'Excludes: "\saves,\runtime,\savegame.json,.godot,__pycache__,*.tmp,*.log"' in installer
    assert "CyberCity2085.exe" in installer
    assert "PrivilegesRequired=lowest" in installer
    assert "DiskSpanning=yes" in installer
    assert "DiskSliceSize=2100000000" in installer
    assert "{localappdata}\\Programs\\CyberCity2085" in installer
    fixture = installer.split("#ifdef FixtureInstall", 1)[1].split("#else", 1)[0]
    assert "AppId=CyberCity2085InstallerFixture" in fixture
    assert "Uninstallable=no" in fixture and "CreateUninstallRegKey=no" in fixture
    assert "#ifndef FixtureInstall\n[Icons]" in installer
    production = installer.split("#ifdef FixtureInstall", 1)[1].split("#else", 1)[1].split("#endif", 1)[0]
    assert "AppId={{B56C89A4-8247-4E95-86E0-D6929AA2848B}" in production
    assert "Uninstallable=no" not in production
    assert "CreateUninstallRegKey=no" not in production
    assert 'UninstallDisplayIcon={app}\\CyberCity2085.exe' in installer
    assert 'Name: "{group}\\CyberCity 2085"; Filename: "{app}\\CyberCity2085.exe"; WorkingDir: "{app}"' in installer


def test_package_includes_atlases_and_map_art_without_authoring_sheets(tmp_path):
    from tools.packaging_helpers import runtime_asset_data

    assets = tmp_path / "assets"
    for name in ("combat_visual/animations", "combat_visual/source_sheets", "maps/presentation", "units"):
        (assets / name).mkdir(parents=True)
    (assets / "combat_visual/catalog.json").touch()
    (assets / "README.md").touch()
    (assets / "maps/verify_batch.ps1").touch()
    (assets / "maps/example.walls.json").touch()
    for name in ("missions/backgrounds", "missions/tests", "missions/tools", "missions/docs", "missions/pytest-cache-files-test"):
        (assets / name).mkdir(parents=True)
    (assets / "missions/background_manifest.json").touch()

    assert dict(runtime_asset_data(assets)) == {
        str(assets / "README.md"): "assets",
        str(assets / "combat_visual/animations"): "assets/combat_visual/animations",
        str(assets / "combat_visual/catalog.json"): "assets/combat_visual",
        str(assets / "maps/presentation"): "assets/maps/presentation",
        str(assets / "maps/example.walls.json"): "assets/maps",
        str(assets / "missions/backgrounds"): "assets/missions/backgrounds",
        str(assets / "missions/background_manifest.json"): "assets/missions",
        str(assets / "units"): "assets/units",
    }


def test_release_assets_include_cyberware_atlas_directory():
    from tools.packaging_helpers import runtime_asset_data

    assets = ROOT / "assets"
    packaged = dict(runtime_asset_data(assets))
    assert packaged[str(assets / "ui/cyberware")] == "assets/ui/cyberware"
    assert (assets / "ui/cyberware/cyberware_atlas_v2.png").stat().st_size > 0
    assert packaged[str(assets / "ui/inventory/armor.png")] == "assets/ui/inventory"
    assert all("source_sheets" not in Path(source).parts for source in packaged)


def test_arcade_version_data_is_a_file_in_the_package():
    from tools.packaging_helpers import normalize_arcade_data

    shader = ("arcade/resources/system/shader.glsl", "source/shader.glsl", "DATA")
    for destination in ("arcade/VERSION/VERSION", r"arcade\VERSION\VERSION", "arcade/VERSION"):
        assert normalize_arcade_data([(destination, "source/VERSION", "DATA"), shader]) == [
            ("arcade/VERSION", "source/VERSION", "DATA"), shader,
        ]


def test_campaign_qa_is_dispatched_only_when_driver_is_present(monkeypatch):
    import importlib
    from types import SimpleNamespace
    from unittest.mock import Mock
    import main

    loader = Mock(side_effect=ModuleNotFoundError(name="tools.check_campaign_return"))
    monkeypatch.setattr(importlib, "import_module", loader)
    assert main.main(["--qa-campaign", "--campaign-play"]) == 2
    loader.assert_called_once_with("tools.check_campaign_return")
    driver = Mock()
    loader.side_effect = None
    loader.return_value = SimpleNamespace(main=driver)
    assert main.main(["--qa-campaign", "--campaign-play"]) == 0
    driver.assert_called_once_with(["--campaign-play"])


def test_source_runtime_keeps_current_working_directory(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runtime.sys, "frozen", False, raising=False)

    assert runtime.configure_runtime_directory() == tmp_path
    assert Path.cwd() == tmp_path


def test_actual_smoke_entry_point_runs_without_arcade_or_a_player_save(tmp_path):
    report_path = tmp_path / "smoke.json"
    script = "import sys; sys.modules['arcade'] = None; import main; raise SystemExit(main.main(sys.argv[1:]))"
    result = subprocess.run([sys.executable, "-c", script, "--smoke-test", "--smoke-report", str(report_path)],
                            cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["status"] == "ok" and report["manual_maps"] == 122
    assert report["mp3_tracks"] >= 7 and report["save_roundtrip"]
    assert report["save_replacement"] and report["malformed_save_rejected"]
    assert report["story_objectives_preserved"] == 15
    assert report["cyberware_economy"] is True
    assert report["cyberware_power_tiers"] == [1, 2, 3]
    assert report["cyberware_choices_per_zone"] >= 10
    assert report["cyberware_zones"] == [
            "ARMS", "CIRCULATORY", "EYES", "HEAD", "LEGS", "NERVOUS SYSTEM", "TORSO"
    ]
    assert not report["game_window_opened"]
    assert report["battle"]["outcome"] == "victory" and report["battle"]["geometry_checked"]


def test_smoke_failure_writes_a_machine_readable_report(monkeypatch, tmp_path):
    import main
    import game.release_smoke as smoke
    monkeypatch.setattr(smoke, "build_battle_map_catalog", lambda: [])
    report_path = tmp_path / "failure.json"
    assert main.main(["--smoke-test", "--smoke-report", str(report_path)]) == 1
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["status"] == "error" and "No bundled playable maps" in report["error"]


def test_godot_bundle_keeps_project_scripts_and_excludes_live_handoffs(tmp_path):
    from tools.packaging_helpers import godot_runtime_data
    directory = tmp_path / "godot"
    project = directory / "combat_missions_ui"
    for name in ("project.godot", "scripts/ui.gd", "runtime/godot_combat/mission_handoff.json", ".godot/editor/cache", "debug.log"):
        path = project / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("test", encoding="utf-8")
    files = godot_runtime_data(directory)
    assert {Path(source).name for source, destination in files} == {"project.godot", "ui.gd"}
    assert all(Path(destination).parts[0] == "godot" for source, destination in files)


def test_frozen_build_footer_retains_actual_packaged_identity(tmp_path, monkeypatch):
    from tools.packaging_helpers import build_identity_data
    from game import version
    metadata_directory = tmp_path / "scratch" / "metadata"
    data=build_identity_data(tmp_path,label="BUILD abc1234", metadata_directory=metadata_directory)
    stamp=Path(data[0][0])
    assert stamp.parent == metadata_directory and not (tmp_path / "build").exists()
    assert data[0][1]=="." and json.loads(stamp.read_text())["label"]=="BUILD abc1234"
    monkeypatch.setattr(version.sys,"frozen",True,raising=False)
    monkeypatch.setattr(version.sys,"_MEIPASS",str(stamp.parent),raising=False)
    monkeypatch.delenv("CYBERCITY_BUILD_REVISION",raising=False)
    monkeypatch.setattr(version,"version",lambda name: (_ for _ in ()).throw(version.PackageNotFoundError(name)))
    version.build_label.cache_clear()
    assert version.build_label()=="BUILD abc1234"
    version.build_label.cache_clear()


def test_portable_catalogue_includes_arcade_starter_equipment(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(ROOT / "experiments" / "2d_to_3d"))
    import portable_catalogue as catalogue

    monkeypatch.setattr(catalogue, "LAB", tmp_path)
    monkeypatch.setattr(catalogue, "ACTOR_EXPORTS", {})
    monkeypatch.setattr(catalogue, "RELEASE_ACTOR_IDS", ())
    equipment = tmp_path / "current-catalogue" / "actors_3d" / "equipment"
    equipment.mkdir(parents=True)
    ids = ("katana", "sniper_rifle", "arc_caster", "heavy_pistol", "shock_pistol")
    for item in ids:
        (equipment / f"{item}.glb").touch()

    assert catalogue.portable_actor_exports() == {
        f"equipment/{item}.glb": equipment / f"{item}.glb" for item in ids
    }
