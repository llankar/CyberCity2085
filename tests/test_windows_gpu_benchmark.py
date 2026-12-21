import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_benchmark_fixture_forces_rendered_frames_without_tactical_mutation():
    source = (ROOT / "godot/combat_missions_ui/tests/capture_combat_21.gd").read_text()
    assert '"--gpu-benchmark"' in source
    assert "await RenderingServer.frame_post_draw" in source
    assert "DisplayServer.VSYNC_DISABLED" in source
    benchmark = source[source.index("func benchmark_rendered_frames"):].split("\nfunc ", 1)[0]
    assert "player_units" not in benchmark and "enemy_units" not in benchmark


def test_active_effects_benchmark_reports_a_separate_sample():
    fixture = (ROOT / "godot/combat_missions_ui/tests/capture_combat_21.gd").read_text()
    runner = (ROOT / "tools/run_windows_gpu_benchmark.ps1").read_text()
    assert 'benchmark["active_effects"] = await benchmark_rendered_frames(benchmark_frames, true)' in fixture
    assert '"effect_bursts":bursts' in fixture
    assert "$b.active_effects.frames -eq $Frames" in runner
    assert "$b.active_effects.effect_bursts -gt 0" in runner


def test_archived_windows_gpu_benchmark_is_native_and_complete():
    report = json.loads((ROOT / "tests/fixtures/windows_gpu_benchmark_system.json").read_text(encoding="utf-8-sig"))
    native = report["native"]
    system = report["system"]
    assert report["status"] == "PASS" and report["completion_marker"] is True
    assert "NVIDIA GeForce RTX 5070 Ti" == native["adapter"]
    assert native["renderer"] == "gl_compatibility" and native["frames"] == 2400
    assert native["average_fps"] > 60 and native["minimum_fps"] > 60
    assert native["peak_static_memory_bytes"] > native["static_memory_bytes"] > 0
    assert system["gpu_samples"] >= 10
    assert 0 < system["average_total_cpu_percent"] <= 100
    assert 0 < system["average_gpu_percent"] <= system["peak_gpu_percent"] <= 100
    assert 0 < system["average_gpu_memory_mib"] <= system["peak_gpu_memory_mib"]
